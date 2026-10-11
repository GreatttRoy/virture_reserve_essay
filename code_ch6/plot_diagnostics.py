"""CSV-only preparation figures; never presented as formal market results."""
import os
from .common import RESULTS, FIGURES, Progress, sha256, write_csv

os.environ.setdefault('MPLCONFIGDIR', str(FIGURES / '.mplconfig'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd


def main():
    FIGURES.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({'font.size': 10, 'axes.spines.top': False,
                         'axes.spines.right': False, 'savefig.dpi': 180})
    progress = Progress(3, '准备阶段诊断图')
    manifest = []

    def save(fig, name, sources, question):
        fig.tight_layout()
        for ext in ('png', 'pdf'):
            fig.savefig(FIGURES / f'{name}.{ext}', bbox_inches='tight')
        plt.close(fig)
        for source in sources:
            manifest.append(dict(figure=f'{name}.png', source_csv=source,
                                 source_sha256=sha256(RESULTS / source),
                                 question=question, status='preparation_only'))
        progress.step(name)

    fig, ax = plt.subplots(1, 2, figsize=(11, 3.6))
    df = pd.read_csv(RESULTS / 'dc_curve_reconstruction.csv')
    for i, (_, rows) in enumerate(df.groupby('source_file', sort=False)):
        ax[0].plot(rows.hour, rows.power_MW, label=f'Template {i+1}')
    ax[0].set(xlabel='Hour', ylabel='Power (MW)', title='Reconstructed input templates')
    ax[0].legend(fontsize=8)
    wind = pd.read_csv(RESULTS / 'wind_box.csv')
    x = wind.t.to_numpy() * .25
    ax[1].fill_between(x, wind.actual_lower_MW.to_numpy(), wind.actual_upper_MW.to_numpy(),
                       alpha=.25, color='#27868b', label='Box bounds')
    ax[1].plot(x, wind.forecast_MW, color='#17656a', label='Research forecast')
    ax[1].set(xlabel='Hour', ylabel='Wind power (MW)', title='Wind input: forecast and box')
    ax[1].legend(fontsize=8)
    save(fig, 'diagnostic_inputs', ['dc_curve_reconstruction.csv', 'wind_box.csv'],
         'What input shapes and uncertainty bounds enter the model?')

    df = pd.read_csv(RESULTS / 'legacy_profit_audit.csv')
    df = df[(df.scenario == 3) & df.supplier.str.startswith('CRVRC')]
    fig, ax = plt.subplots(figsize=(7.5, 3.7))
    x = list(range(len(df)))
    ax.bar([v-.18 for v in x], df.income_minus_bid_old_interval, width=.36,
           label='Revenue minus bid cost', color='#357c97')
    ax.bar([v+.18 for v in x], df.income_minus_component_cost_old_interval, width=.36,
           label='Revenue minus component cost', color='#d19849')
    ax.set(xticks=x, xticklabels=df.supplier, ylabel='Balance (legacy interval units)',
           title='Legacy scenario 3 audit — not revised-model profit')
    ax.legend(fontsize=8)
    save(fig, 'diagnostic_legacy_profit', ['legacy_profit_audit.csv'],
         'How much does including the bid markup change reported balances?')

    df = pd.read_csv(RESULTS / 'zero_migration_counterexample.csv')
    fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.5))
    ax[0].step(df.hour, df.baseline_rate_tasks_per_h / 1000, where='post', label='Baseline')
    ax[0].step(df.hour, df.call_rate_tasks_per_h / 1000, where='post', label='Called schedule')
    ax[0].set(xlabel='Hour', ylabel='Service (thousand tasks/h)', title='Local queue counterexample')
    ax[0].legend(fontsize=8)
    ax[1].step(df.hour, df.source_net_reduction_MW, where='post', label='Net reduction')
    ax[1].step(df.hour, df.awarded_MW, where='post', label='Contracted reserve')
    ax[1].axhline(0, color='gray', lw=.7)
    ax[1].set(xlabel='Hour', ylabel='Power (MW)', title='Zero migration; positive temporal flexibility')
    ax[1].legend(fontsize=8)
    save(fig, 'diagnostic_zero_migration', ['zero_migration_counterexample.csv'],
         'Do the existing local relations exclude reserve with zero migration? No.')
    write_csv(FIGURES / 'diagnostic_manifest.csv', manifest)


if __name__ == '__main__':
    main()
