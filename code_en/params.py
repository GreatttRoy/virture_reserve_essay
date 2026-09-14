"""
仿真参数集中管理
所有参数严格对应 model_reference.md §七
"""
import os

# ============ 全局配置 ============
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "MDPI_template_ACS_en", "Figures")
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
