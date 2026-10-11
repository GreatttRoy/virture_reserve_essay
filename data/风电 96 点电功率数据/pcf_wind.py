"""
Principal Component Flow (PCF) 风电功率多时段联合概率建模

方法：PCA 降维 + RealNVP Normalizing Flow
数据：北山风电场 2023-2025 年 15 分钟功率数据
参考：Cramer et al., "Principal component density estimation for scenario generation
      using normalizing flows", 2022
"""

import os
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset
from sklearn.decomposition import PCA
from scipy.stats import ks_2samp, gaussian_kde
from scipy.signal import welch
import matplotlib.pyplot as plt

plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

SEED = 42
np.random.seed(SEED)
torch.manual_seed(SEED)


# ============================================================
# 1. 数据加载与清洗
# ============================================================

def load_and_clean_data(filepath, capacity_kw=48500):
    """
    加载风电功率数据并清洗，返回日容量因子矩阵。

    清洗步骤：
    - 负功率裁剪为 0
    - 仅保留有 96 个有效（非空）读数的完整天
    - 归一化为容量因子 [0, 1]

    Returns:
        daily_matrix: shape (N_days, 96)，容量因子
        valid_dates: 对应日期列表
    """
    df = pd.read_excel(filepath)
    # 统一列名
    df.columns = ['datetime', 'power_kw']
    df['datetime'] = pd.to_datetime(df['datetime'], errors='coerce')
    df['power_kw'] = pd.to_numeric(df['power_kw'], errors='coerce')

    # 删除时间戳缺失的行
    df = df.dropna(subset=['datetime'])

    # 负值裁剪为 0
    neg_count = (df['power_kw'] < 0).sum()
    df['power_kw'] = df['power_kw'].clip(lower=0)

    # 按日期分组
    df['date'] = df['datetime'].dt.date

    # 筛选完整天：恰好 96 个非空功率读数
    day_stats = df.groupby('date')['power_kw'].agg(['count', 'size'])
    # count = 非空数量, size = 总行数
    valid_days = day_stats[(day_stats['count'] == 96) & (day_stats['size'] == 96)].index.tolist()

    df_valid = df[df['date'].isin(valid_days)].copy()

    # 归一化为容量因子
    df_valid['cf'] = (df_valid['power_kw'] / capacity_kw).clip(0, 1)

    # 重塑为矩阵
    df_valid = df_valid.sort_values(['date', 'datetime'])
    df_valid['time_idx'] = df_valid.groupby('date').cumcount()

    daily_matrix = df_valid.pivot(index='date', columns='time_idx', values='cf').values
    valid_dates = sorted(valid_days)

    print("=" * 60)
    print("数据清洗完成")
    print(f"  原始行数: {len(df)}")
    print(f"  负值数量（已裁剪为0）: {neg_count}")
    print(f"  有效完整天数: {len(valid_dates)}")
    print(f"  日矩阵形状: {daily_matrix.shape}")
    print(f"  容量因子范围: [{daily_matrix.min():.4f}, {daily_matrix.max():.4f}]")
    print("=" * 60)

    return daily_matrix, valid_dates


# ============================================================
# 2. PCA 降维
# ============================================================

def fit_pca(daily_matrix, cev_threshold=0.99):
    """
    PCA 降维，选择 CEV >= cev_threshold 的主成分数。

    Returns:
        pca: 拟合好的 PCA 对象
        reduced_data: shape (N_days, M)
        M: 保留的主成分数
    """
    pca_full = PCA()
    pca_full.fit(daily_matrix)

    cumulative_var = np.cumsum(pca_full.explained_variance_ratio_)
    M = int(np.searchsorted(cumulative_var, cev_threshold) + 1)

    pca = PCA(n_components=M)
    reduced_data = pca.fit_transform(daily_matrix)

    print(f"\nPCA 降维: 96 维 -> {M} 维 (CEV = {cumulative_var[M-1]*100:.2f}%)")
    print(f"  前 10 个主成分 CEV: {cumulative_var[:10] * 100}")

    return pca, reduced_data, M, cumulative_var


# ============================================================
# 3. RealNVP Normalizing Flow
# ============================================================

class ConditionerNet(nn.Module):
    """Conditioner 网络 (s_theta 或 t_theta)：2 个隐藏层"""

    def __init__(self, input_dim, output_dim, hidden_dim):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.LeakyReLU(0.2),
            nn.Linear(hidden_dim, hidden_dim),
            nn.LeakyReLU(0.2),
            nn.Linear(hidden_dim, output_dim),
        )
        nn.init.zeros_(self.net[-1].weight)
        nn.init.zeros_(self.net[-1].bias)

    def forward(self, x):
        return self.net(x)


class AffineCouplingLayer(nn.Module):
    """RealNVP 仿射耦合层"""

    def __init__(self, dim, split_idx, hidden_dim):
        super().__init__()
        self.split_idx = split_idx
        self.s_net = ConditionerNet(split_idx, dim - split_idx, hidden_dim)
        self.t_net = ConditionerNet(split_idx, dim - split_idx, hidden_dim)

    def forward(self, x):
        """正向: x -> z（训练时用于计算 log-likelihood）"""
        x1, x2 = x[:, :self.split_idx], x[:, self.split_idx:]
        s = torch.clamp(self.s_net(x1), -5, 5)
        t = self.t_net(x1)
        z1 = x1
        z2 = (x2 - t) * torch.exp(-s)
        log_det = -s.sum(dim=1)
        return torch.cat([z1, z2], dim=1), log_det

    def inverse(self, z):
        """逆向: z -> x（采样时使用）"""
        z1, z2 = z[:, :self.split_idx], z[:, self.split_idx:]
        s = torch.clamp(self.s_net(z1), -5, 5)
        t = self.t_net(z1)
        x1 = z1
        x2 = z2 * torch.exp(s) + t
        return torch.cat([x1, x2], dim=1)


class RealNVP(nn.Module):
    """RealNVP 模型：K 个耦合层的组合"""

    def __init__(self, dim, n_layers=5, hidden_dim=None):
        super().__init__()
        if hidden_dim is None:
            hidden_dim = dim * 4

        self.dim = dim
        self.flow_layers = nn.ModuleList()

        for i in range(n_layers):
            # 交替分割
            if i % 2 == 0:
                split_idx = dim // 2
            else:
                split_idx = dim - dim // 2
            self.flow_layers.append(AffineCouplingLayer(dim, split_idx, hidden_dim))

    def forward(self, x):
        """x -> z，返回 z 和总 log_det"""
        log_det_total = torch.zeros(x.shape[0], device=x.device)
        z = x
        for layer in self.flow_layers:
            z, log_det = layer(z)
            log_det_total += log_det
        return z, log_det_total

    def inverse(self, z):
        """z -> x（采样）"""
        x = z
        for layer in reversed(list(self.flow_layers)):
            x = layer.inverse(x)
        return x

    def log_prob(self, x):
        """计算 log p(x) = log p_Z(z) + log|det J|"""
        z, log_det = self.forward(x)
        log_pz = -0.5 * (self.dim * np.log(2 * np.pi) + (z ** 2).sum(dim=1))
        return log_pz + log_det

    def sample(self, n_samples):
        """从学习到的分布中采样"""
        z = torch.randn(n_samples, self.dim)
        return self.inverse(z)


# ============================================================
# 4. 训练
# ============================================================

def train_flow(model, train_data, val_data, epochs=2000, batch_size=128, lr=2e-4):
    """训练 RealNVP 模型，返回训练好的模型和损失曲线"""
    optimizer = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=1e-5)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
        optimizer, T_max=epochs, eta_min=1e-6
    )

    train_tensor = torch.FloatTensor(train_data)
    val_tensor = torch.FloatTensor(val_data)
    train_loader = DataLoader(
        TensorDataset(train_tensor), batch_size=batch_size, shuffle=True
    )

    best_val_loss = float('inf')
    best_state = None
    patience_counter = 0
    train_losses, val_losses = [], []

    print(f"\n开始训练 RealNVP (dim={model.dim}, layers={len(model.flow_layers)}, epochs={epochs})")
    print("-" * 60)

    for epoch in range(epochs):
        # 训练
        model.train()
        epoch_loss = 0.0
        for (batch,) in train_loader:
            loss = -model.log_prob(batch).mean()
            optimizer.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            optimizer.step()
            epoch_loss += loss.item() * len(batch)
        train_loss = epoch_loss / len(train_data)

        # 验证
        model.eval()
        with torch.no_grad():
            val_loss = -model.log_prob(val_tensor).mean().item()

        scheduler.step()
        train_losses.append(train_loss)
        val_losses.append(val_loss)

        # 早停
        if val_loss < best_val_loss:
            best_val_loss = val_loss
            patience_counter = 0
            best_state = {k: v.clone() for k, v in model.state_dict().items()}
        else:
            patience_counter += 1

        if (epoch + 1) % 100 == 0 or epoch == 0:
            current_lr = optimizer.param_groups[0]['lr']
            print(f"  Epoch {epoch+1:4d} | Train: {train_loss:.4f} | Val: {val_loss:.4f} | LR: {current_lr:.2e}")

        if patience_counter >= 200:
            print(f"  早停于 Epoch {epoch+1} (patience=200)")
            break

    if best_state is not None:
        model.load_state_dict(best_state)
    print(f"  最佳验证损失: {best_val_loss:.4f}")
    print("-" * 60)

    return model, train_losses, val_losses


# ============================================================
# 5. 联合概率密度计算与场景生成
# ============================================================

class PCFDensityModel:
    """
    Principal Component Flow 联合概率密度模型。

    该模型封装了完整的 PCF 管道，提供：
    1. log_prob(x): 计算 96 维风电功率向量的联合对数概率密度
    2. prob(x): 计算联合概率密度
    3. sample(n): 从学习到的联合分布中采样生成场景
    4. conditional_prob(x, t_indices): 计算指定时段的条件概率

    数学原理（论文公式 18）：
        log p_X(x) = log p_Z(f^{-1}(x̃)) + log|det J_{f^{-1}}(x̃)|
    其中 x̃ = V_P^T (x - μ_X) 是 PCA 降维后的表示。
    由于 PCA 的等距性质，其 Jacobian 行列式恒为 1，不影响密度计算。
    """

    def __init__(self, flow_model, pca, scaler_mean, scaler_std, capacity_kw=48500):
        """
        Args:
            flow_model: 训练好的 RealNVP 模型
            pca: 拟合好的 sklearn PCA 对象
            scaler_mean: PCA 分数的标准化均值
            scaler_std: PCA 分数的标准化标准差
            capacity_kw: 装机容量 (kW)，用于功率↔容量因子转换
        """
        self.flow_model = flow_model
        self.pca = pca
        self.scaler_mean = scaler_mean
        self.scaler_std = scaler_std
        self.capacity_kw = capacity_kw
        self.dim = flow_model.dim  # PCA 低维空间维度 M
        self.full_dim = pca.n_features_in_  # 原始空间维度 D=96

    def _to_pca_scaled(self, x):
        """将 96 维容量因子向量转换为标准化后的 PCA 分数"""
        x = np.asarray(x)
        if x.ndim == 1:
            x = x.reshape(1, -1)
        # PCA 正向映射: x̃ = (x - μ_X) @ V_P
        pca_scores = self.pca.transform(x)
        # 标准化
        scaled = (pca_scores - self.scaler_mean) / self.scaler_std
        return scaled

    def log_prob(self, x):
        """
        计算 96 维风电容量因子向量的联合对数概率密度。

        Args:
            x: shape (N, 96) 或 (96,) 的容量因子向量，值域 [0, 1]

        Returns:
            log_density: shape (N,) 的对数概率密度值

        数学公式：
            log p_X(x) = log p_Z(f^{-1}(x̃_scaled)) + log|det J_{f^{-1}}(x̃_scaled)|
                         - sum(log(scaler_std))
        其中最后一项是标准化变换的 Jacobian 修正。
        """
        scaled = self._to_pca_scaled(x)
        scaled_tensor = torch.FloatTensor(scaled)

        self.flow_model.eval()
        with torch.no_grad():
            log_p = self.flow_model.log_prob(scaled_tensor)

        # 修正标准化变换的 Jacobian: 标准化 y = (x-μ)/σ 的 |det J| = 1/∏σ_i
        # log|det J| = -∑ log(σ_i)
        log_det_scaler = -np.sum(np.log(self.scaler_std))
        log_density = log_p.numpy() + log_det_scaler

        return log_density

    def prob(self, x):
        """
        计算联合概率密度 p_X(x)。

        Args:
            x: shape (N, 96) 或 (96,) 的容量因子向量

        Returns:
            density: shape (N,) 的概率密度值
        """
        return np.exp(self.log_prob(x))

    def sample(self, n_scenarios=1000):
        """
        从联合概率分布中采样生成场景。

        Args:
            n_scenarios: 生成场景数量

        Returns:
            scenarios: shape (n_scenarios, 96) 的容量因子矩阵
        """
        self.flow_model.eval()
        with torch.no_grad():
            z = torch.randn(n_scenarios, self.dim)
            generated_scaled = self.flow_model.inverse(z).numpy()

        # 逆标准化
        generated_pca = generated_scaled * self.scaler_std + self.scaler_mean
        # PCA 逆映射
        scenarios = self.pca.inverse_transform(generated_pca)
        # 物理约束
        scenarios = np.clip(scenarios, 0, 1)

        return scenarios

    def sample_power_kw(self, n_scenarios=1000):
        """采样并转换为功率 (kW)"""
        return self.sample(n_scenarios) * self.capacity_kw

    def log_prob_power_kw(self, power_kw):
        """
        计算功率向量 (kW) 的联合对数概率密度。

        Args:
            power_kw: shape (N, 96) 或 (96,) 的功率向量 (kW)

        Returns:
            log_density: 对数概率密度（在功率空间中）

        注：由于 cf = power / capacity 是线性变换，
            p_power(P) = p_cf(P/C) / C^96
            log p_power(P) = log p_cf(P/C) - 96 * log(C)
        """
        cf = np.asarray(power_kw) / self.capacity_kw
        log_p_cf = self.log_prob(cf)
        # 变量替换修正
        log_p_power = log_p_cf - self.full_dim * np.log(self.capacity_kw)
        return log_p_power


def generate_scenarios(model, pca, scaler_mean, scaler_std, n_scenarios=1000):
    """
    生成场景：z ~ N(0,I) -> NF逆映射 -> 逆标准化 -> PCA逆映射 -> 96维场景
    """
    model.eval()
    with torch.no_grad():
        z = torch.randn(n_scenarios, model.dim)
        generated_scaled = model.inverse(z).numpy()

    # 逆标准化
    generated_pca = generated_scaled * scaler_std + scaler_mean
    # PCA 逆映射
    scenarios = pca.inverse_transform(generated_pca)
    # 物理约束裁剪
    scenarios = np.clip(scenarios, 0, 1)

    return scenarios


# ============================================================
# 6. 评估与可视化
# ============================================================

def plot_cev_curve(cumulative_var, M, save_dir):
    """绘制累积解释方差曲线"""
    fig, ax = plt.subplots(figsize=(8, 5))
    n_show = min(30, len(cumulative_var))
    ax.bar(range(1, n_show + 1), cumulative_var[:n_show] * 100, alpha=0.6, label='CEV')
    ax.axhline(y=99, color='r', linestyle='--', label='99% 阈值')
    ax.axvline(x=M, color='g', linestyle='--', label=f'M={M}')
    ax.set_xlabel('主成分数量')
    ax.set_ylabel('累积解释方差 (%)')
    ax.set_title('PCA 累积解释方差 (CEV)')
    ax.legend()
    ax.set_xlim(0, n_show + 1)
    ax.set_ylim(90, 100.5)
    plt.tight_layout()
    plt.savefig(os.path.join(save_dir, 'cev_curve.png'), dpi=150, bbox_inches='tight')
    plt.close()


def plot_training_loss(train_losses, val_losses, save_dir):
    """绘制训练/验证损失曲线"""
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(train_losses, label='训练损失', linewidth=1.5)
    ax.plot(val_losses, label='验证损失', linewidth=1.5)
    ax.set_xlabel('Epoch')
    ax.set_ylabel('Negative Log-Likelihood')
    ax.set_title('RealNVP 训练曲线')
    ax.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(save_dir, 'training_loss.png'), dpi=150, bbox_inches='tight')
    plt.close()


def evaluate_pdf(historical, generated, save_dir):
    """PDF 对比：KDE 核密度估计"""
    hist_flat = historical.flatten()
    gen_flat = generated.flatten()

    # 去除零值以获得更好的 KDE（风电有大量零值）
    hist_nonzero = hist_flat[hist_flat > 0.001]
    gen_nonzero = gen_flat[gen_flat > 0.001]

    x_eval = np.linspace(0, 1, 500)

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    # 全范围 PDF
    kde_hist = gaussian_kde(hist_flat, bw_method='scott')
    kde_gen = gaussian_kde(gen_flat, bw_method='scott')
    axes[0].plot(x_eval, kde_hist(x_eval), label='历史数据', linewidth=2)
    axes[0].plot(x_eval, kde_gen(x_eval), '--', label='PCF 生成', linewidth=2)
    axes[0].set_xlabel('风电容量因子 [-]')
    axes[0].set_ylabel('概率密度')
    axes[0].set_title('PDF 对比（全范围）')
    axes[0].legend()

    # 非零部分 PDF
    if len(hist_nonzero) > 10 and len(gen_nonzero) > 10:
        x_eval2 = np.linspace(0.001, 1, 500)
        kde_hist2 = gaussian_kde(hist_nonzero, bw_method='scott')
        kde_gen2 = gaussian_kde(gen_nonzero, bw_method='scott')
        axes[1].plot(x_eval2, kde_hist2(x_eval2), label='历史数据', linewidth=2)
        axes[1].plot(x_eval2, kde_gen2(x_eval2), '--', label='PCF 生成', linewidth=2)
        axes[1].set_xlabel('风电容量因子 [-]')
        axes[1].set_ylabel('概率密度')
        axes[1].set_title('PDF 对比（非零部分）')
        axes[1].legend()

    plt.tight_layout()
    plt.savefig(os.path.join(save_dir, 'pdf_comparison.png'), dpi=150, bbox_inches='tight')
    plt.close()


def evaluate_ks_test(historical, generated):
    """
    KS 检验：
    1. 全局扁平化 KS 检验（论文方法）
    2. 逐时段边际 KS 检验（更细粒度）

    注：对于大样本量（>10000），KS 检验对微小差异也极为敏感，
    p-value 接近 0 不一定意味着生成质量差。应结合 KS 统计量大小
    和 PDF/PSD 图形判断。KS 统计量 < 0.1 通常表示良好匹配。
    """
    hist_flat = historical.flatten()
    gen_flat = generated.flatten()

    # 全局 KS 检验
    statistic, p_value = ks_2samp(hist_flat, gen_flat)

    print(f"\nKS 检验结果:")
    print(f"  [全局] 统计量: {statistic:.6f}, p-value: {p_value:.6e}")
    print(f"         (样本量: 历史{len(hist_flat)}, 生成{len(gen_flat)})")
    if statistic < 0.05:
        print("         判定: 分布匹配优秀 (D < 0.05)")
    elif statistic < 0.10:
        print("         判定: 分布匹配良好 (D < 0.10)")
    elif statistic < 0.15:
        print("         判定: 分布匹配可接受 (D < 0.15)")
    else:
        print("         判定: 分布匹配一般 (D >= 0.15)")

    # 逐时段边际 KS 检验（每个时段独立检验，样本量=天数）
    n_timesteps = historical.shape[1]
    marginal_stats = []
    marginal_pvalues = []
    for t in range(n_timesteps):
        stat_t, pv_t = ks_2samp(historical[:, t], generated[:, t])
        marginal_stats.append(stat_t)
        marginal_pvalues.append(pv_t)
    marginal_pvalues = np.array(marginal_pvalues)
    marginal_stats = np.array(marginal_stats)

    n_pass_01 = (marginal_pvalues >= 0.1).sum()
    n_pass_05 = (marginal_pvalues >= 0.05).sum()
    print(f"  [逐时段边际] p>=0.1 的时段: {n_pass_01}/{n_timesteps} ({n_pass_01/n_timesteps*100:.1f}%)")
    print(f"  [逐时段边际] p>=0.05 的时段: {n_pass_05}/{n_timesteps} ({n_pass_05/n_timesteps*100:.1f}%)")
    print(f"  [逐时段边际] 中位 p-value: {np.median(marginal_pvalues):.4f}")
    print(f"  [逐时段边际] 平均 KS 统计量: {marginal_stats.mean():.4f}")

    return statistic, p_value


def evaluate_psd(historical, generated, save_dir, fs=4.0):
    """PSD 分析：Welch 变换对比频谱"""
    hist_series = historical.flatten()
    gen_series = generated.flatten()

    f_hist, psd_hist = welch(hist_series, fs=fs, nperseg=96, noverlap=48)
    f_gen, psd_gen = welch(gen_series, fs=fs, nperseg=96, noverlap=48)

    fig, ax = plt.subplots(figsize=(8, 5))
    # 转换为周期（小时）
    with np.errstate(divide='ignore'):
        period_hist = 1.0 / f_hist[1:]
        period_gen = 1.0 / f_gen[1:]

    ax.semilogy(period_hist, psd_hist[1:], label='历史数据', linewidth=2)
    ax.semilogy(period_gen, psd_gen[1:], '--', label='PCF 生成', linewidth=2)
    ax.set_xlabel('周期 [小时]')
    ax.set_ylabel('功率谱密度 (PSD)')
    ax.set_title('功率谱密度对比 (Welch)')
    ax.legend()
    ax.invert_xaxis()
    ax.set_xlim(24, 0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(save_dir, 'psd_comparison.png'), dpi=150, bbox_inches='tight')
    plt.close()


def plot_sample_scenarios(historical, generated, save_dir, n_samples=5):
    """展示随机抽取的历史与生成场景"""
    time_axis = np.arange(96) * 0.25  # 小时

    fig, axes = plt.subplots(2, 1, figsize=(12, 8), sharex=True)

    # 历史场景
    idx_hist = np.random.choice(len(historical), n_samples, replace=False)
    for i in idx_hist:
        axes[0].plot(time_axis, historical[i], alpha=0.7)
    axes[0].set_ylabel('容量因子 [-]')
    axes[0].set_title(f'历史场景（随机 {n_samples} 条）')
    axes[0].set_ylim(-0.05, 1.05)

    # 生成场景
    idx_gen = np.random.choice(len(generated), n_samples, replace=False)
    for i in idx_gen:
        axes[1].plot(time_axis, generated[i], alpha=0.7)
    axes[1].set_xlabel('时间 [小时]')
    axes[1].set_ylabel('容量因子 [-]')
    axes[1].set_title(f'PCF 生成场景（随机 {n_samples} 条）')
    axes[1].set_ylim(-0.05, 1.05)

    plt.tight_layout()
    plt.savefig(os.path.join(save_dir, 'sample_scenarios.png'), dpi=150, bbox_inches='tight')
    plt.close()


def _draw_roundtrip_subplots(axes, originals, reconstructed, rmse_per_curve,
                              time_axis, ylabel, title, pca_m):
    """内部辅助：画往返重建的多行子图"""
    colors = plt.cm.tab10.colors
    n = len(originals)
    for i in range(n):
        ax = axes[i]
        ax.plot(time_axis, originals[i], color=colors[0], lw=1.5,
                label='原始' if i == 0 else '_')
        ax.plot(time_axis, reconstructed[i], color=colors[1], lw=1.5,
                linestyle='--', label='重建' if i == 0 else '_')
        ax.fill_between(time_axis, originals[i], reconstructed[i],
                        alpha=0.15, color='gray')
        ax.set_ylabel(ylabel, fontsize=7)
        ax.text(0.99, 0.82, f'RMSE={rmse_per_curve[i]:.2f}',
                transform=ax.transAxes, ha='right', fontsize=7, color='darkred')
        ax.tick_params(labelsize=7)
    axes[0].legend(loc='upper left', fontsize=8)
    axes[-1].set_xlabel('时间 [小时]')
    unit_note = f'（{ylabel}）'
    plt.suptitle(
        f'{title}{unit_note}  |  PCA={pca_m}维\n'
        f'平均 RMSE={rmse_per_curve.mean():.2f}，最大={rmse_per_curve.max():.2f}，最小={rmse_per_curve.min():.2f}',
        fontsize=10, y=1.002
    )


def plot_pca_roundtrip(historical, density_model, save_dir):
    """
    对全部历史样本执行 PCA降维 -> NF正向 -> NF逆向 -> PCA逆映射，
    计算每条曲线的 MSE/RMSE，并保存到本地 CSV。
    """
    pca = density_model.pca
    scaler_mean = density_model.scaler_mean
    scaler_std = density_model.scaler_std
    flow_model = density_model.flow_model
    capacity_kw = density_model.capacity_kw

    originals_cf = historical  # 全量历史样本

    # PCA 降维 + 标准化
    pca_scores = pca.transform(originals_cf)
    scaled = (pca_scores - scaler_mean) / scaler_std

    # NF 正向 -> 潜空间 z -> NF 逆向
    flow_model.eval()
    with torch.no_grad():
        z, _ = flow_model.forward(torch.FloatTensor(scaled))
        reconstructed_scaled = flow_model.inverse(z).numpy()

    # 逆标准化 + PCA 逆映射
    reconstructed_pca = reconstructed_scaled * scaler_std + scaler_mean
    reconstructed_cf = np.clip(pca.inverse_transform(reconstructed_pca), 0, 1)

    # 全样本误差（按天）
    mse_cf = np.mean((originals_cf - reconstructed_cf) ** 2, axis=1)
    rmse_cf = np.sqrt(mse_cf)

    originals_kw = originals_cf * capacity_kw
    reconstructed_kw = reconstructed_cf * capacity_kw
    mse_kw = np.mean((originals_kw - reconstructed_kw) ** 2, axis=1)
    rmse_kw = np.sqrt(mse_kw)

    # 保存逐样本误差
    df_err = pd.DataFrame({
        'sample_idx': np.arange(len(originals_cf)),
        'mse_cf': mse_cf,
        'rmse_cf': rmse_cf,
        'mse_kw': mse_kw,
        'rmse_kw': rmse_kw,
    })
    csv_path = os.path.join(save_dir, 'pca_roundtrip_all_samples_error.csv')
    df_err.to_csv(csv_path, index=False)

    # 保存汇总统计
    summary_path = os.path.join(save_dir, 'pca_roundtrip_error_summary.txt')
    with open(summary_path, 'w', encoding='utf-8') as f:
        f.write('PCA+PCF 全历史样本往返重建误差统计\n')
        f.write(f'样本数: {len(originals_cf)}\n')
        f.write(f'CF MSE 均值: {mse_cf.mean():.8f}\n')
        f.write(f'CF RMSE 均值: {rmse_cf.mean():.6f}\n')
        f.write(f'CF RMSE 中位数: {np.median(rmse_cf):.6f}\n')
        f.write(f'CF RMSE 最大值: {rmse_cf.max():.6f}\n')
        f.write(f'CF RMSE 最小值: {rmse_cf.min():.6f}\n')
        f.write(f'kW RMSE 均值: {rmse_kw.mean():.2f}\n')
        f.write(f'kW RMSE 中位数: {np.median(rmse_kw):.2f}\n')
        f.write(f'kW RMSE 最大值: {rmse_kw.max():.2f}\n')
        f.write(f'kW RMSE 最小值: {rmse_kw.min():.2f}\n')

    print(f"\n  [往返重建-全样本] 误差已保存: {csv_path}")
    print(f"  [往返重建-全样本] 汇总已保存: {summary_path}")
    print(f"  [往返重建-全样本] CF RMSE 均值 = {rmse_cf.mean():.6f}")
    print(f"  [往返重建-全样本] kW RMSE 均值 = {rmse_kw.mean():.2f} kW")


def evaluate_correlation_matrix(historical, generated, save_dir):
    """
    比较历史数据和生成数据的 96×96 时段间相关系数矩阵。
    输出：相关矩阵差异的统计量 + 热力图 + CSV。
    """
    corr_hist = np.corrcoef(historical.T)  # (96, 96)
    corr_gen = np.corrcoef(generated.T)    # (96, 96)
    corr_diff = corr_hist - corr_gen

    # 提取上三角（不含对角线）
    triu_idx = np.triu_indices(96, k=1)
    diff_upper = corr_diff[triu_idx]

    mae = np.mean(np.abs(diff_upper))
    rmse = np.sqrt(np.mean(diff_upper ** 2))
    max_abs_diff = np.max(np.abs(diff_upper))

    # 保存统计结果
    txt_path = os.path.join(save_dir, 'correlation_matrix_comparison.txt')
    with open(txt_path, 'w', encoding='utf-8') as f:
        f.write('96×96 时段间相关系数矩阵对比\n')
        f.write('=' * 50 + '\n')
        f.write(f'相关系数差异 MAE: {mae:.6f}\n')
        f.write(f'相关系数差异 RMSE: {rmse:.6f}\n')
        f.write(f'相关系数差异最大绝对值: {max_abs_diff:.6f}\n')
        f.write(f'历史相关系数均值: {corr_hist[triu_idx].mean():.6f}\n')
        f.write(f'生成相关系数均值: {corr_gen[triu_idx].mean():.6f}\n')
        f.write(f'\n差异分位数:\n')
        for p in [5, 25, 50, 75, 95]:
            f.write(f'  P{p}: {np.percentile(diff_upper, p):.6f}\n')

    # 保存相关矩阵为 CSV
    pd.DataFrame(corr_hist).to_csv(
        os.path.join(save_dir, 'correlation_matrix_historical.csv'), index=False)
    pd.DataFrame(corr_gen).to_csv(
        os.path.join(save_dir, 'correlation_matrix_generated.csv'), index=False)

    # 热力图
    fig, axes = plt.subplots(1, 3, figsize=(18, 5))
    im0 = axes[0].imshow(corr_hist, cmap='RdBu_r', vmin=-1, vmax=1, aspect='auto')
    axes[0].set_title('历史数据相关矩阵')
    axes[0].set_xlabel('时段')
    axes[0].set_ylabel('时段')
    plt.colorbar(im0, ax=axes[0], fraction=0.046)

    im1 = axes[1].imshow(corr_gen, cmap='RdBu_r', vmin=-1, vmax=1, aspect='auto')
    axes[1].set_title('生成数据相关矩阵')
    axes[1].set_xlabel('时段')
    plt.colorbar(im1, ax=axes[1], fraction=0.046)

    vmax_diff = max(0.1, np.percentile(np.abs(diff_upper), 95))
    im2 = axes[2].imshow(corr_diff, cmap='RdBu_r', vmin=-vmax_diff, vmax=vmax_diff, aspect='auto')
    axes[2].set_title(f'差异（历史-生成）\nMAE={mae:.4f}, RMSE={rmse:.4f}')
    axes[2].set_xlabel('时段')
    plt.colorbar(im2, ax=axes[2], fraction=0.046)

    plt.tight_layout()
    plt.savefig(os.path.join(save_dir, 'correlation_matrix_comparison.png'),
                dpi=150, bbox_inches='tight')
    plt.close()

    print(f"\n  [相关矩阵] MAE = {mae:.4f}, RMSE = {rmse:.4f}, 最大差异 = {max_abs_diff:.4f}")


def evaluate_conditional_distribution(historical, generated, save_dir):
    """
    条件分布检验：给定前 4 个时段（第 1 小时）的值区间，
    比较后续时段的条件均值和标准差是否一致。
    """
    n_cond = 4  # 条件时段数
    # 按前 n_cond 个时段的均值分为高/中/低三组
    hist_cond_mean = historical[:, :n_cond].mean(axis=1)
    gen_cond_mean = generated[:, :n_cond].mean(axis=1)

    # 分位数划分
    q33 = np.percentile(hist_cond_mean, 33)
    q67 = np.percentile(hist_cond_mean, 67)

    results = []
    time_axis = np.arange(96) * 0.25

    fig, axes = plt.subplots(3, 1, figsize=(14, 12), sharex=True)
    labels = ['低出力 (P0-P33)', '中出力 (P33-P67)', '高出力 (P67-P100)']
    conditions = [
        (hist_cond_mean <= q33, gen_cond_mean <= q33),
        ((hist_cond_mean > q33) & (hist_cond_mean <= q67),
         (gen_cond_mean > q33) & (gen_cond_mean <= q67)),
        (hist_cond_mean > q67, gen_cond_mean > q67),
    ]

    for i, (label, (mask_h, mask_g)) in enumerate(zip(labels, conditions)):
        hist_sub = historical[mask_h]
        gen_sub = generated[mask_g]

        if len(hist_sub) < 5 or len(gen_sub) < 5:
            continue

        h_mean = hist_sub.mean(axis=0)
        h_std = hist_sub.std(axis=0)
        g_mean = gen_sub.mean(axis=0)
        g_std = gen_sub.std(axis=0)

        # 条件均值的 MAE
        mean_mae = np.mean(np.abs(h_mean - g_mean))
        std_mae = np.mean(np.abs(h_std - g_std))

        results.append({
            '条件': label,
            '历史样本数': len(hist_sub),
            '生成样本数': len(gen_sub),
            '条件均值MAE': mean_mae,
            '条件标准差MAE': std_mae,
        })

        ax = axes[i]
        ax.plot(time_axis, h_mean, 'b-', lw=2, label='历史均值')
        ax.plot(time_axis, g_mean, 'r--', lw=2, label='生成均值')
        ax.fill_between(time_axis, h_mean - h_std, h_mean + h_std, alpha=0.15, color='blue')
        ax.fill_between(time_axis, g_mean - g_std, g_mean + g_std, alpha=0.15, color='red')
        ax.set_ylabel('容量因子')
        ax.set_title(f'{label}  (历史{len(hist_sub)}天, 生成{len(gen_sub)}条)  '
                     f'均值MAE={mean_mae:.4f}')
        ax.legend(loc='upper right')
        ax.set_ylim(-0.05, 1.05)

    axes[-1].set_xlabel('时间 [小时]')
    plt.suptitle('条件分布对比：按前1小时出力水平分组', fontsize=12)
    plt.tight_layout()
    plt.savefig(os.path.join(save_dir, 'conditional_distribution.png'),
                dpi=150, bbox_inches='tight')
    plt.close()

    # 保存结果
    df_results = pd.DataFrame(results)
    csv_path = os.path.join(save_dir, 'conditional_distribution_results.csv')
    df_results.to_csv(csv_path, index=False, encoding='utf-8-sig')

    print(f"  [条件分布] 结果已保存: {csv_path}")
    for r in results:
        print(f"    {r['条件']}: 均值MAE={r['条件均值MAE']:.4f}, 标准差MAE={r['条件标准差MAE']:.4f}")


def evaluate_extreme_coverage(historical, generated, save_dir):
    """
    极端场景覆盖率：检查历史中的极端天在生成集中是否有对应。
    极端定义：日均容量因子处于历史分布的 P5 以下（低出力极端）或 P95 以上（高出力极端）。
    """
    hist_daily_mean = historical.mean(axis=1)
    gen_daily_mean = generated.mean(axis=1)

    p5 = np.percentile(hist_daily_mean, 5)
    p95 = np.percentile(hist_daily_mean, 95)
    p1 = np.percentile(hist_daily_mean, 1)
    p99 = np.percentile(hist_daily_mean, 99)

    results = {}

    # 各阈值下生成数据的覆盖率
    for label, lo, hi in [
        ('P0-P5 (极低出力)', None, p5),
        ('P0-P1 (极端低出力)', None, p1),
        ('P95-P100 (极高出力)', p95, None),
        ('P99-P100 (极端高出力)', p99, None),
    ]:
        if lo is None:
            hist_count = np.sum(hist_daily_mean <= hi)
            gen_count = np.sum(gen_daily_mean <= hi)
            threshold_val = hi
        else:
            hist_count = np.sum(hist_daily_mean >= lo)
            gen_count = np.sum(gen_daily_mean >= lo)
            threshold_val = lo

        hist_ratio = hist_count / len(hist_daily_mean) * 100
        gen_ratio = gen_count / len(gen_daily_mean) * 100

        results[label] = {
            '阈值': threshold_val,
            '历史数量': hist_count,
            '历史占比(%)': hist_ratio,
            '生成数量': gen_count,
            '生成占比(%)': gen_ratio,
            '覆盖率比值(生成/历史)': gen_ratio / hist_ratio if hist_ratio > 0 else 0,
        }

    # 日最大容量因子的极端
    hist_daily_max = historical.max(axis=1)
    gen_daily_max = generated.max(axis=1)
    p95_max = np.percentile(hist_daily_max, 95)

    hist_high_peak = np.sum(hist_daily_max >= p95_max)
    gen_high_peak = np.sum(gen_daily_max >= p95_max)
    results['日峰值>=P95'] = {
        '阈值': p95_max,
        '历史数量': hist_high_peak,
        '历史占比(%)': hist_high_peak / len(hist_daily_max) * 100,
        '生成数量': gen_high_peak,
        '生成占比(%)': gen_high_peak / len(gen_daily_max) * 100,
        '覆盖率比值(生成/历史)': (gen_high_peak / len(gen_daily_mean)) / (hist_high_peak / len(hist_daily_mean)) if hist_high_peak > 0 else 0,
    }

    # 保存
    df = pd.DataFrame(results).T
    df.index.name = '极端类型'
    csv_path = os.path.join(save_dir, 'extreme_coverage_results.csv')
    df.to_csv(csv_path, encoding='utf-8-sig')

    # 画直方图对比
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    axes[0].hist(hist_daily_mean, bins=50, alpha=0.6, density=True, label='历史')
    axes[0].hist(gen_daily_mean, bins=50, alpha=0.6, density=True, label='生成')
    axes[0].axvline(p5, color='blue', ls='--', lw=1, label=f'P5={p5:.3f}')
    axes[0].axvline(p95, color='red', ls='--', lw=1, label=f'P95={p95:.3f}')
    axes[0].set_xlabel('日均容量因子')
    axes[0].set_ylabel('频率密度')
    axes[0].set_title('日均容量因子分布（含极端区域标注）')
    axes[0].legend()

    axes[1].hist(hist_daily_max, bins=50, alpha=0.6, density=True, label='历史')
    axes[1].hist(gen_daily_max, bins=50, alpha=0.6, density=True, label='生成')
    axes[1].axvline(p95_max, color='red', ls='--', lw=1, label=f'P95={p95_max:.3f}')
    axes[1].set_xlabel('日最大容量因子')
    axes[1].set_ylabel('频率密度')
    axes[1].set_title('日峰值容量因子分布')
    axes[1].legend()

    plt.tight_layout()
    plt.savefig(os.path.join(save_dir, 'extreme_coverage.png'),
                dpi=150, bbox_inches='tight')
    plt.close()

    print(f"  [极端覆盖] 结果已保存: {csv_path}")
    for k, v in results.items():
        print(f"    {k}: 历史{v['历史占比(%)']:.1f}% vs 生成{v['生成占比(%)']:.1f}%  "
              f"(比值={v['覆盖率比值(生成/历史)']:.2f})")


def plot_statistics_comparison(historical, generated, save_dir):
    """对比历史与生成数据的统计特征（均值、标准差随时间变化）"""
    time_axis = np.arange(96) * 0.25

    hist_mean = historical.mean(axis=0)
    hist_std = historical.std(axis=0)
    gen_mean = generated.mean(axis=0)
    gen_std = generated.std(axis=0)

    fig, axes = plt.subplots(2, 1, figsize=(12, 8), sharex=True)

    axes[0].plot(time_axis, hist_mean, label='历史均值', linewidth=2)
    axes[0].plot(time_axis, gen_mean, '--', label='生成均值', linewidth=2)
    axes[0].fill_between(time_axis, hist_mean - hist_std, hist_mean + hist_std, alpha=0.2)
    axes[0].fill_between(time_axis, gen_mean - gen_std, gen_mean + gen_std, alpha=0.2)
    axes[0].set_ylabel('容量因子 [-]')
    axes[0].set_title('均值 ± 标准差对比')
    axes[0].legend()

    axes[1].plot(time_axis, hist_std, label='历史标准差', linewidth=2)
    axes[1].plot(time_axis, gen_std, '--', label='生成标准差', linewidth=2)
    axes[1].set_xlabel('时间 [小时]')
    axes[1].set_ylabel('标准差')
    axes[1].set_title('各时段标准差对比')
    axes[1].legend()

    plt.tight_layout()
    plt.savefig(os.path.join(save_dir, 'statistics_comparison.png'), dpi=150, bbox_inches='tight')
    plt.close()


def plot_joint_density(log_probs_hist, log_probs_gen, save_dir):
    """绘制联合概率密度分布对比图"""
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    # 左图：log p(x) 的直方图对比
    axes[0].hist(log_probs_hist, bins=50, alpha=0.6, density=True, label='历史数据')
    axes[0].hist(log_probs_gen, bins=50, alpha=0.6, density=True, label='生成数据')
    axes[0].set_xlabel('log p(x)')
    axes[0].set_ylabel('频率密度')
    axes[0].set_title('联合对数概率密度分布')
    axes[0].legend()

    # 右图：按 log p(x) 排序的历史数据密度曲线
    sorted_lp = np.sort(log_probs_hist)
    percentiles = np.linspace(0, 100, len(sorted_lp))
    axes[1].plot(percentiles, sorted_lp, linewidth=2)
    axes[1].axhline(y=np.median(log_probs_hist), color='r', linestyle='--',
                    label=f'中位数: {np.median(log_probs_hist):.1f}')
    axes[1].set_xlabel('百分位数 (%)')
    axes[1].set_ylabel('log p(x)')
    axes[1].set_title('历史数据联合概率密度百分位')
    axes[1].legend()

    plt.tight_layout()
    plt.savefig(os.path.join(save_dir, 'joint_density.png'), dpi=150, bbox_inches='tight')
    plt.close()


# ============================================================
# 主程序
# ============================================================

def run_pcf_experiment(daily_matrix, M, pca, reduced_data, output_dir, label=""):
    """
    对给定 PCA 维度运行完整的 PCF 实验（训练 + 生成 + 评估）。
    返回联合概率密度模型 PCFDensityModel。
    """
    N_COUPLING_LAYERS = 5
    EPOCHS = 2000
    BATCH_SIZE = 128
    LR = 2e-4
    N_GENERATED = 1000
    HIDDEN_DIM = 32

    sub_dir = os.path.join(output_dir, label) if label else output_dir
    os.makedirs(sub_dir, exist_ok=True)

    # 训练/验证划分
    n_total = len(reduced_data)
    n_train = int(0.8 * n_total)
    indices = np.random.permutation(n_total)
    train_data = reduced_data[indices[:n_train]]
    val_data = reduced_data[indices[n_train:]]

    # 标准化
    scaler_mean = train_data.mean(axis=0)
    scaler_std = train_data.std(axis=0)
    scaler_std[scaler_std < 1e-8] = 1.0

    train_scaled = (train_data - scaler_mean) / scaler_std
    val_scaled = (val_data - scaler_mean) / scaler_std

    print(f"\n{'='*60}")
    print(f"实验: PCF{M} ({label})")
    print(f"  训练集: {len(train_data)}, 验证集: {len(val_data)}")
    print(f"  耦合层数: {N_COUPLING_LAYERS}, 隐藏层宽度: {HIDDEN_DIM}")
    print(f"{'='*60}")

    # 构建并训练
    model = RealNVP(dim=M, n_layers=N_COUPLING_LAYERS, hidden_dim=HIDDEN_DIM)
    model, train_losses, val_losses = train_flow(
        model, train_scaled, val_scaled,
        epochs=EPOCHS, batch_size=BATCH_SIZE, lr=LR
    )
    plot_training_loss(train_losses, val_losses, sub_dir)

    # 构建联合概率密度模型
    density_model = PCFDensityModel(model, pca, scaler_mean, scaler_std)

    # 生成场景
    generated_scenarios = density_model.sample(N_GENERATED)
    print(f"\n  生成场景: {generated_scenarios.shape}")
    print(f"  范围: [{generated_scenarios.min():.4f}, {generated_scenarios.max():.4f}]")

    # 计算历史数据的联合概率密度
    log_probs_hist = density_model.log_prob(daily_matrix)
    log_probs_gen = density_model.log_prob(generated_scenarios)
    print(f"\n  联合概率密度模型:")
    print(f"    历史数据 log p(x): 均值={log_probs_hist.mean():.2f}, "
          f"标准差={log_probs_hist.std():.2f}")
    print(f"    生成数据 log p(x): 均值={log_probs_gen.mean():.2f}, "
          f"标准差={log_probs_gen.std():.2f}")

    # 绘制联合概率密度分布图
    plot_joint_density(log_probs_hist, log_probs_gen, sub_dir)

    # 评估
    ks_stat, ks_pvalue = evaluate_ks_test(daily_matrix, generated_scenarios)
    evaluate_pdf(daily_matrix, generated_scenarios, sub_dir)
    evaluate_psd(daily_matrix, generated_scenarios, sub_dir)
    plot_sample_scenarios(daily_matrix, generated_scenarios, sub_dir)
    plot_pca_roundtrip(daily_matrix, density_model, sub_dir)
    plot_statistics_comparison(daily_matrix, generated_scenarios, sub_dir)
    evaluate_correlation_matrix(daily_matrix, generated_scenarios, sub_dir)
    evaluate_conditional_distribution(daily_matrix, generated_scenarios, sub_dir)
    evaluate_extreme_coverage(daily_matrix, generated_scenarios, sub_dir)

    return ks_stat, ks_pvalue, generated_scenarios, density_model


def main():
    # 配置
    DATA_PATH = os.path.join(os.path.dirname(__file__), '原始数据', '北山风电场2023-2025.xlsx')
    CAPACITY_KW = 48500

    # 输出目录
    output_dir = os.path.join(os.path.dirname(__file__), 'output', 'figures')
    os.makedirs(output_dir, exist_ok=True)

    # ---- Step 1: 数据加载与清洗 ----
    daily_matrix, valid_dates = load_and_clean_data(DATA_PATH, CAPACITY_KW)

    # ---- Step 2: PCA 分析 ----
    # 先做完整 PCA 查看方差分布
    pca_full = PCA()
    pca_full.fit(daily_matrix)
    cumulative_var = np.cumsum(pca_full.explained_variance_ratio_)

    # 论文建议：较少主成分反而效果更好，尝试多个 M 值
    # 选择 M=10（约 93-94% CEV）作为主要实验
    M_primary = 10
    pca_primary = PCA(n_components=M_primary)
    reduced_primary = pca_primary.fit_transform(daily_matrix)
    cev_primary = sum(pca_primary.explained_variance_ratio_)
    print(f"\n主实验 PCA: M={M_primary}, CEV={cev_primary*100:.2f}%")

    plot_cev_curve(cumulative_var, M_primary, output_dir)

    # ---- Step 3: 运行 PCF 实验 ----
    ks_stat, ks_pvalue, scenarios, density_model = run_pcf_experiment(
        daily_matrix, M_primary, pca_primary, reduced_primary,
        output_dir, label=f"PCF{M_primary}"
    )

    # ---- 可选：对比更低维度的实验 ----
    M_secondary = 6
    pca_secondary = PCA(n_components=M_secondary)
    reduced_secondary = pca_secondary.fit_transform(daily_matrix)
    cev_secondary = sum(pca_secondary.explained_variance_ratio_)
    print(f"\n对比实验 PCA: M={M_secondary}, CEV={cev_secondary*100:.2f}%")

    ks_stat2, ks_pvalue2, scenarios2, density_model2 = run_pcf_experiment(
        daily_matrix, M_secondary, pca_secondary, reduced_secondary,
        output_dir, label=f"PCF{M_secondary}"
    )

    # ---- 汇总结果 ----
    print("\n" + "=" * 60)
    print("实验结果汇总")
    print("=" * 60)
    print(f"  PCF{M_primary} (CEV={cev_primary*100:.1f}%): KS stat = {ks_stat:.4f}")
    print(f"  PCF{M_secondary} (CEV={cev_secondary*100:.1f}%): KS stat = {ks_stat2:.4f}")

    # ---- Step 4: 保存结果数据 ----
    results_dir = os.path.join(os.path.dirname(__file__), 'output', 'results')
    os.makedirs(results_dir, exist_ok=True)

    # 保存清洗后的历史数据矩阵
    df_hist = pd.DataFrame(
        daily_matrix,
        index=valid_dates,
        columns=[f't{i*15}min' for i in range(96)]
    )
    df_hist.index.name = 'date'
    df_hist.to_csv(os.path.join(results_dir, 'historical_daily_cf.csv'))

    # 保存生成场景
    df_scen1 = pd.DataFrame(
        scenarios,
        columns=[f't{i*15}min' for i in range(96)]
    )
    df_scen1.to_csv(os.path.join(results_dir, f'generated_scenarios_PCF{M_primary}.csv'), index=False)

    df_scen2 = pd.DataFrame(
        scenarios2,
        columns=[f't{i*15}min' for i in range(96)]
    )
    df_scen2.to_csv(os.path.join(results_dir, f'generated_scenarios_PCF{M_secondary}.csv'), index=False)

    # 保存历史数据的联合概率密度值
    log_probs = density_model2.log_prob(daily_matrix)  # 用 PCF6 模型（效果更好）
    df_density = pd.DataFrame({
        'date': valid_dates,
        'log_prob': log_probs,
        'prob': np.exp(log_probs)
    })
    df_density.to_csv(os.path.join(results_dir, 'historical_joint_density.csv'), index=False)

    # 保存评估指标汇总
    summary = {
        '实验': [f'PCF{M_primary}', f'PCF{M_secondary}'],
        '主成分数M': [M_primary, M_secondary],
        'CEV(%)': [cev_primary * 100, cev_secondary * 100],
        'KS统计量': [ks_stat, ks_stat2],
        'KS_p_value': [ks_pvalue, ks_pvalue2],
    }
    pd.DataFrame(summary).to_csv(os.path.join(results_dir, 'evaluation_summary.csv'), index=False)

    # ---- 演示联合概率密度模型的使用 ----
    print("\n" + "=" * 60)
    print("联合概率密度模型使用示例")
    print("=" * 60)
    print(f"\n  模型: PCF{M_secondary} (推荐，效果更好)")
    print(f"  输入: 96 维容量因子向量 x ∈ [0,1]^96")
    print(f"  输出: 联合概率密度 p(x) 或 log p(x)")
    print(f"\n  示例 - 计算第一天历史数据的联合概率密度:")
    x_example = daily_matrix[0:1]
    lp = density_model2.log_prob(x_example)
    print(f"    x = daily_matrix[0] (日期: {valid_dates[0]})")
    print(f"    log p(x) = {lp[0]:.4f}")
    print(f"    p(x) = exp(log p(x)) = {np.exp(lp[0]):.6e}")
    print(f"\n  示例 - 从联合分布采样 5 个场景:")
    samples = density_model2.sample(5)
    print(f"    shape: {samples.shape}")
    print(f"    第1个场景前5个时段: {samples[0, :5]}")

    print(f"\n结果数据已保存到: {results_dir}")
    print(f"  - historical_daily_cf.csv (清洗后历史数据)")
    print(f"  - generated_scenarios_PCF{M_primary}.csv")
    print(f"  - generated_scenarios_PCF{M_secondary}.csv")
    print(f"  - historical_joint_density.csv (每天的联合概率密度)")
    print(f"  - evaluation_summary.csv")
    print(f"\n所有图片已保存到: {output_dir}")
    print("完成！")


if __name__ == '__main__':
    main()
