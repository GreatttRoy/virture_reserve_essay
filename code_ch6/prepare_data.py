"""Read raw curves, preserve energy, and construct auditable model inputs.

Run: /opt/anaconda3/envs/env_gurobi/bin/python -m code_ch6.prepare_data
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd

from .common import ROOT, RESULTS, Progress, config, sha256, write_csv, write_json


def legacy_params():
    spec = importlib.util.spec_from_file_location("ch6_legacy_params", ROOT / "code/params.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def reconstruct_hourly(energy):
    """Interpolate hourly midpoint averages, then conserve each hour's MWh.

    Boundary values are held constant. Per-hour correction preserves positivity
    and all 24 hourly energies; continuity at hour boundaries is not claimed.
    """
    energy = np.asarray(energy, dtype=float)
    if energy.shape != (24,) or not np.isfinite(energy).all() or (energy < 0).any():
        raise ValueError("Expected 24 finite nonnegative hourly MWh values")
    fine = np.interp(np.arange(96) * .25 + .125, np.arange(24) + .5, energy)
    fine = fine.reshape(24, 4)
    means = fine.mean(axis=1)
    fine *= np.divide(energy, means, out=np.zeros_like(energy), where=means > 0)[:, None]
    if not np.allclose(fine.sum(axis=1) * .25, energy, atol=1e-10):
        raise AssertionError("Hourly energy was not conserved")
    return fine.ravel()


def datacenter_inputs(cfg):
    paths = sorted((ROOT / "data/数据中心 24 点电功率曲线").glob("*.csv"))
    progress = Progress(len(paths) + 3, "数据中心输入")
    curves, source_rows, reconstruction = [], [], []
    for path in paths:
        raw = pd.read_csv(path)
        if raw.columns.tolist() != ["小时", "电量(MWh)"] or raw["小时"].tolist() != list(range(24)):
            raise ValueError(f"Unexpected curve schema: {path}")
        energy = raw.iloc[:, 1].to_numpy(float)
        p96 = reconstruct_hourly(energy)
        curves.append((path, p96))
        source_rows.append(dict(file=str(path.relative_to(ROOT)), sha256=sha256(path),
                                rows=len(raw), source_unit="MWh/hour", interpretation="hourly average MW",
                                energy_MWh=float(energy.sum()), reconstructed_energy_MWh=float(p96.sum() * .25)))
        reconstruction.extend(dict(source_file=path.name, t=t, hour=t * .25,
                                   power_MW=float(value), source_hour_energy_MWh=float(energy[t//4]))
                              for t, value in enumerate(p96))
        progress.step(path.name)
    if len(curves) != 4:
        raise ValueError("This frozen mapping expects the four supplied hourly curves")
    old = legacy_params()
    # Twelve physically distinct synthetic centers, preserving old consortium membership.
    # Reused shapes are declared explicitly rather than passed off as twelve measurements.
    center_rows, profile_rows, sample_rows = [], [], []
    rng = np.random.default_rng(cfg["seed"])
    L = cfg["task_samples"]
    rho = cfg["task_common_correlation"]
    common = rng.standard_normal(L)
    for m_idx, (consortium, data) in enumerate(old.SCENARIO3["consortia"].items()):
        for local_idx, (name, par) in enumerate(data["dco"]["datacenters"].items()):
            path, raw96 = curves[(m_idx + local_idx) % len(curves)]
            is_source = name.startswith("u")
            old_alpha = float(par["alpha"])
            reference_rate = float(par["base_load"])
            target_mean = old_alpha * reference_rate
            # Same global dataset scaling preserves variation in mean levels and gives
            # center-specific recalibrated alpha, with the old task rate as anchor.
            global_mean = np.mean([values.mean() for _, values in curves])
            base = raw96 * (target_mean / global_mean)
            fixed = float(cfg["fixed_power_fraction_of_minimum"] * base.min())
            alpha = float((base.mean() - fixed) / reference_rate)
            rate = (base - fixed) / alpha
            upper = float(par["max_capacity"])
            if max(rate) > upper + 1e-8:
                raise ValueError(f"Center {name}: calibrated processing exceeds reference capacity")
            quantity = float(rate.sum() * cfg["dt_h"])
            # Lognormal positive batch sizes; e=0 is exactly the nominal profile.
            noise = np.sqrt(rho) * common + np.sqrt(1-rho) * rng.standard_normal(L)
            sigma = np.sqrt(np.log1p(cfg["task_sample_cv"] ** 2))
            multipliers = np.exp(sigma * noise - .5 * sigma*sigma)
            bus = ([9, 10, 12, 13, 14, 11][m_idx*2 + local_idx] if is_source
                   else [1, 2, 5][m_idx])
            center_rows.append(dict(center=name, consortium=consortium, role="source" if is_source else "destination",
                                    bus=bus, region=3 if is_source else 1, source_curve=path.name,
                                    curve_reuse="synthetic scaled template", alpha_MWh_per_task=alpha,
                                    old_alpha_MWh_per_task=old_alpha, fixed_power_MW=fixed,
                                    reference_mean_rate_tasks_per_h=reference_rate,
                                    max_rate_tasks_per_h=upper, nominal_batch_tasks=quantity,
                                    reconstruction_max_abs_MW=float(np.max(abs(fixed + alpha*rate-base)))))
            profile_rows.extend(dict(center=name, consortium=consortium,t=t,hour=t*.25,
                                     baseline_power_MW=float(base[t]),fixed_power_MW=fixed,
                                     baseline_rate_tasks_per_h=float(rate[t]),alpha_MWh_per_task=alpha)
                                for t in range(96))
            for e, factor in enumerate(np.r_[1., multipliers]):
                remaining = quantity * factor
                # Policy: scale nominal planned rate by observed batch factor, cap at
                # physical throughput, then use spare later slots only if needed.
                desired = rate * factor
                done = np.minimum(desired, upper)
                backlog = 0.0
                for t in range(96):
                    service = min(upper, desired[t] + backlog / cfg["dt_h"])
                    service = min(service, remaining / cfg["dt_h"])
                    done[t] = max(0., service)
                    backlog = max(0., backlog + (desired[t]-service)*cfg["dt_h"])
                    remaining -= done[t]*cfg["dt_h"]
                for t in range(96):
                    arrival = quantity*factor/cfg["dt_h"] if t == cfg["task_release_period"] else 0.
                    sample_rows.append(dict(center=name,sample=e,t=t,probability=0. if e==0 else 1./L,
                                            arrival_rate_tasks_per_h=float(arrival),
                                            batch_tasks=float(quantity*factor),
                                            baseline_rate_tasks_per_h=float(done[t]),
                                            baseline_deadline_loss_tasks=float(max(0.,remaining)),
                                            sample_kind="nominal" if e==0 else "synthetic_batch_error"))
        progress.step(f"{consortium}: 4个中心，{L}+1个样本")
    write_csv(RESULTS / "input_sources.csv", source_rows)
    write_csv(RESULTS / "dc_curve_reconstruction.csv", reconstruction)
    write_csv(RESULTS / "centers.csv", center_rows)
    write_csv(RESULTS / "dc_profiles.csv", profile_rows)
    write_csv(RESULTS / "task_samples.csv", sample_rows)
    return dict(centers=len(center_rows), samples=L, rows=len(sample_rows),
                max_reconstruction_error_MW=max(x["reconstruction_max_abs_MW"] for x in center_rows))


def wind_inputs(cfg):
    progress = Progress(4, "风电盒式集合")
    path = ROOT / "data/风电 96 点电功率数据/wind_cleaned_matrix.csv"
    raw = pd.read_csv(path).sort_values("date")
    expected = [f"t{i:02d}" for i in range(96)]
    if raw.columns.tolist() != ["date"]+expected or raw.date.duplicated().any():
        raise ValueError("Unexpected wind schema or duplicate dates")
    values = raw[expected].to_numpy(float)
    valid = np.isfinite(values).all(axis=1) & (values>=0).all(axis=1)
    removed = int((~valid).sum())
    dates = raw.loc[valid,"date"].to_numpy()
    cf = values[valid] / cfg["wind_history_capacity_kw"]
    if (cf>1+1e-6).any():
        raise ValueError("Wind exceeds assumed 48.5 MW nameplate; verify units rather than clipping")
    progress.step(f"读取{len(cf)}个完整日，剔除{removed}日")
    N = len(cf)
    n_train = int(N*cfg["wind_training_fraction"])
    n_cal = int(N*cfg["wind_calibration_fraction"])
    window = cfg["wind_rolling_days"]
    if n_train < window or n_cal < 30:
        raise ValueError("Insufficient history for chronological calibration")
    forecasts = np.full_like(cf,np.nan)
    for d in range(window,N):
        # Only days known before the day being forecast are used.
        forecasts[d] = cf[d-window:d].mean(axis=0)
    errors = cf - forecasts
    cal = errors[n_train:n_train+n_cal]
    tail = (1-cfg["wind_interval_coverage"])/2
    lo, hi = np.quantile(cal,[tail,1-tail],axis=0)
    lo,hi = np.minimum(lo,0),np.maximum(hi,0)
    progress.step(f"按日期训练/校准/留出={n_train}/{n_cal}/{N-n_train-n_cal}")
    # Freeze one base forecast using all past days; validation uses only held-out
    # per-day forecasts with the frozen residual interval.
    prediction = cf[-window:].mean(axis=0)
    cap = cfg["wind_capacity_MW"]
    low_error = np.maximum(lo,-prediction)*cap
    high_error = np.minimum(hi,1-prediction)*cap
    rows=[dict(bus=cfg["wind_bus"],t=t,forecast_MW=float(prediction[t]*cap),
               error_lower_MW=float(low_error[t]),error_upper_MW=float(high_error[t]),
               actual_lower_MW=float(prediction[t]*cap+low_error[t]),
               actual_upper_MW=float(prediction[t]*cap+high_error[t]),
               marginal_target_coverage=cfg["wind_interval_coverage"],
               forecast_method=f"prior_{window}_valid_days_same_slot_mean") for t in range(96)]
    inside=(errors[n_train+n_cal:]>=lo)&(errors[n_train+n_cal:]<=hi)
    coverage=float(inside.mean());joint=float(inside.all(axis=1).mean())
    progress.step(f"留出边际覆盖={coverage:.3f}，整日联合覆盖={joint:.3f}")
    write_csv(RESULTS / "wind_box.csv",rows)
    write_csv(RESULTS / "wind_validation.csv",[
        dict(date=dates[d],split="calibration" if d<n_train+n_cal else "holdout",
             covered_slots=int(((errors[d]>=lo)&(errors[d]<=hi)).sum()),total_slots=96,
             absolute_error_mean_cf=float(abs(errors[d]).mean())) for d in range(n_train,N)])
    result=dict(source_file=str(path.relative_to(ROOT)),sha256=sha256(path),
                valid_days=N,removed_days=removed,training_days=n_train,calibration_days=n_cal,
                holdout_days=N-n_train-n_cal,marginal_holdout_coverage=coverage,
                daily_joint_holdout_coverage=joint,history_capacity_kw=cfg["wind_history_capacity_kw"],
                note="Actual-only history. Research rolling forecast; no operational forecast accuracy claim. Box is not five scenarios.")
    write_json(RESULTS / "wind_calibration.json",result)
    progress.step("写出96时段预测值和误差上下界")
    return result


def main():
    cfg=config()
    result={"config":cfg,"datacenter":datacenter_inputs(cfg),"wind":wind_inputs(cfg)}
    write_json(RESULTS / "data_preparation.json",result)
    print("数据处理完成：",RESULTS,flush=True)


if __name__=="__main__":
    main()
