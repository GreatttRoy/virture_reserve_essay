"""Read-only ASI source scan and reproducible busy/low-occupancy sensitivity analysis.

Input units: physical GPU counts and recorded GPU-hours per hourly partition.
Output: hourly cluster/model aggregates, empirical frequencies and data-quality logs.
No geographic datacenter identity, overload, free allocatable capacity or migration
feasibility is inferred from these anonymized cluster observations.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import argparse
import json
import time

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq


def index_files(folder):
    return {(int(p.parent.parent.name.split('=')[1]),
             int(p.parent.name.split('=')[1])): p
            for p in folder.rglob('*.parquet')}


def hourly(key, server_path, pod_path):
    """Aggregate one hour by cluster/GPU model; no zero filling absent Pod coverage."""
    server = pq.ParquetFile(server_path).read(columns=[
        'cluster_id', 'gpu_spec_public', 'gpu_count', 'cpu_capacity_cores'])
    s = server.group_by(['cluster_id', 'gpu_spec_public']).aggregate([
        ('gpu_count', 'sum'), ('gpu_count', 'count'), ('cpu_capacity_cores', 'sum')]).to_pandas()
    s = s.rename(columns={'gpu_count_sum': 'capacity_gpu',
                          'gpu_count_count': 'servers', 'cpu_capacity_cores_sum': 'cpu_cores'})
    pod = pq.ParquetFile(pod_path).read(columns=[
        'cluster_id', 'gpu_spec_public', 'gpu_request', 'used_gpu_hours', 'state_public'])
    all_counts = pod.group_by(['cluster_id', 'gpu_spec_public']).aggregate([
        ('gpu_request', 'count')]).to_pandas().rename(columns={'gpu_request_count': 'all_pods'})
    gpu = pod.filter(pc.greater(pod['gpu_request'], 0))
    g = gpu.group_by(['cluster_id', 'gpu_spec_public']).aggregate([
        ('gpu_request', 'count'), ('gpu_request', 'sum'), ('used_gpu_hours', 'sum')]).to_pandas()
    g = g.rename(columns={'gpu_request_count': 'gpu_pods', 'gpu_request_sum': 'request_sum',
                          'used_gpu_hours_sum': 'gpu_hours'})
    out = s.merge(all_counts, on=['cluster_id', 'gpu_spec_public'], how='left').merge(
        g, on=['cluster_id', 'gpu_spec_public'], how='left')
    # Counts may be zero; occupancy is only defined when positive-GPU Pod records exist.
    out[['all_pods', 'gpu_pods']] = out[['all_pods', 'gpu_pods']].fillna(0)
    out['occupancy'] = out.gpu_hours / out.capacity_gpu
    out['day'], out['hour'] = key
    out['time_index'] = key[0]*24+key[1]
    return out, {'day': key[0], 'hour': key[1], 'pod_rows': pod.num_rows,
                 'gpu_pod_rows': gpu.num_rows,
                 'unknown_gpu_pods': int(pc.sum(pc.cast(pc.equal(gpu['state_public'], 'Unknown'), pa.int64())).as_py() or 0)}


def windows(mask, length):
    return np.lib.stride_tricks.sliding_window_view(mask, length, axis=0).all(axis=-1)


def analyze(frame, mode, min_capacity, total_hours=4440):
    """Use fixed ordered pairs throughout each duration; denominator requires full coverage.

    any_pair_time_pct: share of eligible window starts with at least one busy/idle pair.
    pair_window_pct: share of eligible ordered-pair/window observations meeting criteria.
    Both are empirical frequencies, not national or operator-wide probabilities.
    """
    if mode == 'all_gpu':
        groups = [('all_gpu', frame.groupby(['time_index', 'cluster_id'], as_index=False).agg(
            capacity_gpu=('capacity_gpu', 'sum'), gpu_hours=('gpu_hours', lambda x: x.sum(min_count=1)),
            gpu_pods=('gpu_pods', 'sum')))]
    else:
        groups = list(frame.groupby('gpu_spec_public'))
    tables = {}
    for model, f in groups:
        cs = sorted(f.cluster_id.unique())
        cols = pd.Index(cs)
        cap = f.pivot(index='time_index', columns='cluster_id', values='capacity_gpu').reindex(
            index=range(total_hours), columns=cols).to_numpy(float)
        use = f.pivot(index='time_index', columns='cluster_id', values='gpu_hours').reindex(
            index=range(total_hours), columns=cols).to_numpy(float)
        count = f.pivot(index='time_index', columns='cluster_id', values='gpu_pods').reindex(
            index=range(total_hours), columns=cols).to_numpy(float)
        occ = use/cap
        valid = (cap >= min_capacity) & (count > 0) & np.isfinite(occ) & (occ >= 0) & (occ <= 1+1e-6)
        tables[model] = (cs, occ, valid)
    results, pairs = [], []
    for dur in (1, 2, 4):
        n = total_hours-dur+1
        eligible_any = np.zeros(n, bool)
        valid_pair_count = 0
        cache = {}
        for model, (cs, occ, valid) in tables.items():
            v = windows(valid, dur)
            eligible_any |= v.sum(axis=1) >= 2
            valid_pair_count += int(np.sum(v.sum(axis=1)*(v.sum(axis=1)-1)))
            cache[model] = (cs, occ, v)
        for high in (.8, .9, .95):
            for low in (.2, .4, .6):
                event_any = np.zeros(n, bool)
                hits = 0
                for model, (cs, occ, v) in cache.items():
                    busy = windows(occ >= high, dur) & v
                    idle = windows(occ <= low, dur) & v
                    event_any |= busy.any(axis=1) & idle.any(axis=1)
                    hits += int(np.sum(busy.sum(axis=1)*idle.sum(axis=1)))
                    for i, src in enumerate(cs):
                        for j, dst in enumerate(cs):
                            if i == j: continue
                            denom = int(np.sum(v[:,i] & v[:,j]))
                            if not denom: continue
                            hit = int(np.sum(busy[:,i] & idle[:,j]))
                            high_denom = int(np.sum(busy[:,i] & v[:,j]))
                            pairs.append(dict(mode=mode, min_capacity_gpu=min_capacity,
                                duration_hours=dur, high_threshold=high, low_threshold=low,
                                gpu_model=model, source_cluster=src, destination_cluster=dst,
                                eligible_windows=denom, hit_windows=hit,
                                pair_time_pct=100*hit/denom,
                                busy_source_windows=high_denom,
                                conditional_idle_pct=100*hit/high_denom if high_denom else np.nan))
                denom = int(eligible_any.sum())
                results.append(dict(mode=mode, min_capacity_gpu=min_capacity, duration_hours=dur,
                    high_threshold=high, low_threshold=low, eligible_time_windows=denom,
                    hit_time_windows=int(event_any.sum()),
                    any_pair_time_pct=100*event_any.sum()/denom if denom else np.nan,
                    eligible_pair_windows=valid_pair_count, hit_pair_windows=hits,
                    pair_window_pct=100*hits/valid_pair_count if valid_pair_count else np.nan))
    return pd.DataFrame(results), pd.DataFrame(pairs)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=Path('/Volumes/卢嘉铭的三星/数据中心调节容量_阿里Trace数据'))
    parser.add_argument('--output', type=Path, default=Path('outputs/results/alibaba_busy_idle'))
    parser.add_argument('--workers', type=int, default=3)
    args = parser.parse_args()
    out = args.output; (out/'daily_cache').mkdir(parents=True, exist_ok=True)
    roots = [args.root/'v2026/asi_opensource_pod_hourly',
             args.root/'v2026_pod_staging_20260915/asi_opensource_pod_hourly']
    sources = [index_files(p) for p in roots]
    servers = index_files(args.root/'v2026/asi_opensource_server_hourly')
    chosen, issues = {}, []
    for key in sorted(servers):
        for source in sources:
            if key not in source: continue
            p = source[key]
            try:
                pq.ParquetFile(p)
            except Exception as e:
                issues.append(dict(day=key[0], hour=key[1], issue='unreadable_parquet', path=str(p), detail=str(e)))
                continue
            chosen[key] = p
            break
        if key not in chosen:
            issues.append(dict(day=key[0], hour=key[1], issue='missing_valid_pod_hour', path='', detail='Do not fill with zero or schema-drift data'))
    pd.DataFrame(issues).to_csv(out/'source_issues.csv', index=False)
    print(f'INDEX: server_hours={len(servers)} valid_pod_hours={len(chosen)} issues={len(issues)}', flush=True)
    t0 = time.monotonic()
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        for day in range(185):
            target = out/'daily_cache'/f'day_{day:03d}.parquet'
            if target.exists(): continue
            keys = [k for k in sorted(chosen) if k[0] == day]
            values = list(executor.map(lambda k: hourly(k, servers[k], chosen[k]), keys))
            pd.concat([v[0] for v in values], ignore_index=True).to_parquet(target, index=False)
            pd.DataFrame([v[1] for v in values]).to_csv(out/'daily_cache'/f'day_{day:03d}_quality.csv', index=False)
            if day % 5 == 0 or day == 184:
                print(f'AGGREGATED day={day}/184 elapsed={time.monotonic()-t0:.1f}s', flush=True)
    frame = pd.concat([pd.read_parquet(p) for p in sorted((out/'daily_cache').glob('*.parquet'))], ignore_index=True)
    frame.to_parquet(out/'cluster_gpu_hourly.parquet', index=False)
    quality = pd.concat([pd.read_csv(p) for p in sorted((out/'daily_cache').glob('*_quality.csv'))], ignore_index=True)
    quality.to_csv(out/'hourly_quality.csv', index=False)
    combined, paired = [], []
    for mode in ('all_gpu', 'same_gpu'):
        for floor in (1, 100, 500):
            a, b = analyze(frame, mode, floor)
            combined.append(a); paired.append(b)
    result = pd.concat(combined, ignore_index=True)
    pair = pd.concat(paired, ignore_index=True)
    result.to_csv(out/'sensitivity.csv', index=False)
    pair.to_csv(out/'pair_sensitivity.csv', index=False)
    primary = result[(result['mode']=='all_gpu') & (result.min_capacity_gpu==100)]
    primary.to_csv(out/'primary_27_conditions.csv', index=False)
    pooled = frame.groupby(['time_index', 'cluster_id'], as_index=False).agg(
        capacity_gpu=('capacity_gpu', 'sum'), gpu_hours=('gpu_hours', lambda x:x.sum(min_count=1)),
        gpu_pods=('gpu_pods','sum'))
    pooled['occupancy'] = pooled.gpu_hours/pooled.capacity_gpu
    pooled.to_csv(out/'cluster_hourly.csv', index=False)
    summary = dict(valid_pod_hours=len(chosen), total_hours=4440, source_issues=issues,
        cluster_count=int(frame.cluster_id.nunique()), gpu_models=sorted(frame.gpu_spec_public.dropna().unique().tolist()),
        pod_rows=int(quality.pod_rows.sum()), gpu_pod_rows=int(quality.gpu_pod_rows.sum()),
        unknown_gpu_pods=int(quality.unknown_gpu_pods.sum()),
        total_cluster_model_hours=len(frame),
        cluster_model_hours_without_gpu_pods=int((frame.gpu_pods==0).sum()),
        cluster_model_hours_ratio_gt_1=int((frame.occupancy>1+1e-6).sum()),
        interpretation='Recorded GPU-hour occupancy; not SM utilization, measured overload, geographic datacenter identity, freely allocatable capacity, or migration feasibility.',
        window_definition='Fixed ordered cluster pair must satisfy both thresholds in EVERY hour of the forward 1/2/4-hour window. Overlapping starts; missing or invalid hours exclude that pair-window.',
        primary_min_capacity_gpu=100,
        capacity_floor_note='Analysis choice, not an industry standard. Sensitivity floors 1/100/500 GPUs.',
        sources=['https://github.com/alibaba/clusterdata/blob/master/cluster-trace-gpu-v2026/README.md',
                 'https://raw.githubusercontent.com/alibaba/clusterdata/master/cluster-trace-gpu-v2026/docs/schema.md'])
    (out/'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2))
    print('PRIMARY\n'+primary.to_string(index=False), flush=True)
    print('COMPLETE '+str(out.resolve()), flush=True)


if __name__ == '__main__':
    main()
