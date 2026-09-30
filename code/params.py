"""
仿真参数集中管理
所有参数严格对应 model_reference.md §七
"""
import os

# ============ 全局配置 ============
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "pic_new")
FIGURE_DPI = 300
FIGURE_FORMATS = ["png", "pdf"]
LAMBDA_PROFIT = 0.5  # 元/MWh，联合体利润项

# ============ 场景1：基准场景 ============
SCENARIO1 = {
    "reserve_demand": 100,  # MW
    "suppliers": {
        "S1": {
            "G1-1": [
                {"capacity": 15, "cost": 48},
                {"capacity": 15, "cost": 52},
                {"capacity": 10, "cost": 58},
            ],
            "G1-2": [
                {"capacity": 20, "cost": 54},
                {"capacity": 15, "cost": 60},
            ],
        },
        "S2": {
            "G2-1": [
                {"capacity": 20, "cost": 62},
                {"capacity": 20, "cost": 68},
                {"capacity": 15, "cost": 75},
            ],
            "G2-2": [
                {"capacity": 15, "cost": 72},
                {"capacity": 20, "cost": 80},
            ],
        },
    },
}

# ============ 场景2：单个联合体 ============
SCENARIO2 = {
    "reserve_demand": 100,  # MW
    "consortia": {
        "CRVRC-1": {
            "dco": {
                "datacenters": {
                    "u1": {"region": "i", "max_capacity": 200000, "alpha": 0.00050, "base_load": 50000},
                    "u2": {"region": "i", "max_capacity": 150000, "alpha": 0.00048, "base_load": 40000},
                    "v1": {"region": "j", "max_capacity": 180000, "alpha": 0.00040, "base_load": 60000},
                    "v2": {"region": "j", "max_capacity": 200000, "alpha": 0.00045, "base_load": 50000},
                },
                "paths": [
                    {"from": "u1", "to": "v1", "bandwidth": 80000, "cost_mig": 0.0015, "cost_opp": 0.0050, "cost_risk": 0.00005},
                    {"from": "u1", "to": "v2", "bandwidth": 60000, "cost_mig": 0.0018, "cost_opp": 0.0050, "cost_risk": 0.00005},
                    {"from": "u2", "to": "v1", "bandwidth": 70000, "cost_mig": 0.0016, "cost_opp": 0.0048, "cost_risk": 0.00005},
                    {"from": "u2", "to": "v2", "bandwidth": 50000, "cost_mig": 0.0020, "cost_opp": 0.0048, "cost_risk": 0.00005},
                ],
            },
            "go": {
                "g1": [
                    {"capacity": 15, "cost": 24},
                    {"capacity": 15, "cost": 28},
                    {"capacity": 10, "cost": 32},
                ],
                "g2": [
                    {"capacity": 20, "cost": 26},
                    {"capacity": 15, "cost": 30},
                ],
            },
        },
    },
    "traditional": {
        "S1": {
            "G1-1": [
                {"capacity": 15, "cost": 48},
                {"capacity": 15, "cost": 52},
                {"capacity": 10, "cost": 58},
            ],
            "G1-2": [
                {"capacity": 20, "cost": 54},
                {"capacity": 15, "cost": 60},
            ],
        },
    },
}

# ============ 场景3：多联合体 ============
SCENARIO3 = {
    "reserve_demand": 100,  # MW
    "consortia": {
        "CRVRC-1": {
            "dco": {
                "datacenters": {
                    "u1": {"region": "i", "max_capacity": 200000, "alpha": 0.00050, "base_load": 50000},
                    "u2": {"region": "i", "max_capacity": 150000, "alpha": 0.00048, "base_load": 40000},
                    "v1": {"region": "j", "max_capacity": 180000, "alpha": 0.00040, "base_load": 60000},
                    "v2": {"region": "j", "max_capacity": 200000, "alpha": 0.00045, "base_load": 50000},
                },
                "paths": [
                    {"from": "u1", "to": "v1", "bandwidth": 80000, "cost_mig": 0.0015, "cost_opp": 0.0050, "cost_risk": 0.00005},
                    {"from": "u1", "to": "v2", "bandwidth": 60000, "cost_mig": 0.0018, "cost_opp": 0.0050, "cost_risk": 0.00005},
                    {"from": "u2", "to": "v1", "bandwidth": 70000, "cost_mig": 0.0016, "cost_opp": 0.0048, "cost_risk": 0.00005},
                    {"from": "u2", "to": "v2", "bandwidth": 50000, "cost_mig": 0.0020, "cost_opp": 0.0048, "cost_risk": 0.00005},
                ],
            },
            "go": {
                "g1": [
                    {"capacity": 15, "cost": 24},
                    {"capacity": 15, "cost": 28},
                    {"capacity": 10, "cost": 32},
                ],
                "g2": [
                    {"capacity": 20, "cost": 26},
                    {"capacity": 15, "cost": 30},
                ],
            },
        },
        "CRVRC-2": {
            "dco": {
                "datacenters": {
                    "u3": {"region": "i", "max_capacity": 180000, "alpha": 0.00047, "base_load": 45000},
                    "u4": {"region": "i", "max_capacity": 160000, "alpha": 0.00050, "base_load": 50000},
                    "v3": {"region": "j", "max_capacity": 200000, "alpha": 0.00042, "base_load": 55000},
                    "v4": {"region": "j", "max_capacity": 190000, "alpha": 0.00048, "base_load": 60000},
                },
                "paths": [
                    {"from": "u3", "to": "v3", "bandwidth": 75000, "cost_mig": 0.0016, "cost_opp": 0.0047, "cost_risk": 0.00005},
                    {"from": "u3", "to": "v4", "bandwidth": 65000, "cost_mig": 0.0019, "cost_opp": 0.0047, "cost_risk": 0.00005},
                    {"from": "u4", "to": "v3", "bandwidth": 70000, "cost_mig": 0.0017, "cost_opp": 0.0050, "cost_risk": 0.00005},
                    {"from": "u4", "to": "v4", "bandwidth": 60000, "cost_mig": 0.0021, "cost_opp": 0.0050, "cost_risk": 0.00005},
                ],
            },
            "go": {
                "g3": [
                    {"capacity": 18, "cost": 27},
                    {"capacity": 18, "cost": 31},
                    {"capacity": 14, "cost": 36},
                ],
                "g4": [
                    {"capacity": 22, "cost": 29},
                    {"capacity": 18, "cost": 34},
                ],
            },
        },
        "CRVRC-3": {
            "dco": {
                "datacenters": {
                    "u5": {"region": "i", "max_capacity": 190000, "alpha": 0.00046, "base_load": 48000},
                    "u6": {"region": "i", "max_capacity": 170000, "alpha": 0.00049, "base_load": 42000},
                    "v5": {"region": "j", "max_capacity": 185000, "alpha": 0.00046, "base_load": 58000},
                    "v6": {"region": "j", "max_capacity": 195000, "alpha": 0.00044, "base_load": 52000},
                },
                "paths": [
                    {"from": "u5", "to": "v5", "bandwidth": 78000, "cost_mig": 0.0017, "cost_opp": 0.0046, "cost_risk": 0.00005},
                    {"from": "u5", "to": "v6", "bandwidth": 68000, "cost_mig": 0.0020, "cost_opp": 0.0046, "cost_risk": 0.00005},
                    {"from": "u6", "to": "v5", "bandwidth": 72000, "cost_mig": 0.0018, "cost_opp": 0.0049, "cost_risk": 0.00005},
                    {"from": "u6", "to": "v6", "bandwidth": 62000, "cost_mig": 0.0022, "cost_opp": 0.0049, "cost_risk": 0.00005},
                ],
            },
            "go": {
                "g5": [
                    {"capacity": 20, "cost": 28},
                    {"capacity": 18, "cost": 33},
                ],
                "g6": [
                    {"capacity": 16, "cost": 30},
                    {"capacity": 16, "cost": 35},
                    {"capacity": 12, "cost": 40},
                ],
                "g7": [
                    {"capacity": 22, "cost": 32},
                    {"capacity": 20, "cost": 38},
                ],
            },
        },
    },
    "traditional": {
        "S1": {
            "G1-1": [
                {"capacity": 15, "cost": 48},
                {"capacity": 15, "cost": 52},
                {"capacity": 10, "cost": 58},
            ],
            "G1-2": [
                {"capacity": 20, "cost": 54},
                {"capacity": 15, "cost": 60},
            ],
            "G1-3": [
                {"capacity": 18, "cost": 62},
                {"capacity": 17, "cost": 68},
                {"capacity": 15, "cost": 75},
            ],
        },
    },
}


# ============ 基线验证核定配置（事后核定，不影响出清结果） ============
VERIFICATION_CFG = {
    "seed": 20260929,          # 固定随机种子，保证算例可复现
    "n_periods": 24,           # 时段数（逐小时）
    "delta_t": 1.0,            # 时段长度（h）
    "n_candidates": 12,        # 相似日候选天数
    "n_mc": 200,               # 蒙特卡洛重复次数
    # 日形状：约 10 时与 20 时两个峰，归一化到均值为 1
    "shape_base": 0.75,
    "shape_peaks": [(10.0, 3.5, 0.35), (20.0, 3.0, 0.45)],
    # 误差源
    "sigma_day": 0.03,         # 相似日型偏差（相似日之间的整体差异）
    "sigma_noise": 0.02,       # 历史时段随机波动
    "sigma_today": 0.03,       # 当日独立偏差（与参考日序列独立）
    "exec_mean": 0.98,         # 执行因子均值（略低于计划，即欠交付）
    "exec_sigma": 0.03,        # 执行因子标准差
    "exec_clip": (0.85, 1.05), # 执行因子截断区间
    "flex_share": 1.0,         # 当前算例中可中断负荷占当日基线功率的比例
    "sigma_meas": 0.002,       # 关口表计准确度（0.2S 级，按量程计）
    # 相似日筛选门槛
    "today_temp": 30.0,        # 当日气温（℃）
    "today_is_workday": True,
    "temp_tol": 3.0,           # 气温偏差容许值（℃）
    "arrival_tol": 0.06,       # 任务到达量偏差容许值
    # 市场事前发布的统一偏差考核门槛
    "market_epsilon": 0.10,    # 允许偏差比例，由市场规则预先设定
    "confidence": 0.95,        # 仅用于报告偏差分布的95%分位数
    "eps_grid": (0.005, 0.300, 0.005),  # 政策门槛敏感性曲线
}
