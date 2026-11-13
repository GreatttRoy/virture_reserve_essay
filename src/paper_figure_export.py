"""Mirror notebook figure saves to the LaTeX folder without cleaning its contents."""
from pathlib import Path
from matplotlib.figure import Figure
from src.paper_figure_style import normalize_figure_text


def install_hd_export(root, figures):
    """Install once per kernel; re-running setup refreshes the figure path mapping."""
    root = Path(root).resolve()
    out = root / 'outputs/paper_figures/latex_hd'
    out.mkdir(parents=True, exist_ok=True)
    mapping = {(root / item['current']).resolve(): f'figure_{number:02d}'
               for number, item in figures.items() if isinstance(number, int) and number >= 2}
    mapping[(root / 'outputs/paper_figures/edited/figure_02_combined.png').resolve()] = 'figure_02_combined'
    mapping[(root / 'outputs/paper_figures/edited/arrival_detail/capacity_detail.png').resolve()] = 'supplement_01'
    mapping[(root / 'outputs/paper_figures/edited/arrival_paired_capacity/capacity_heatmap.png').resolve()] = 'supplement_02'
    original = getattr(Figure.savefig, '_paper_hd_original', Figure.savefig)

    def save_and_export(figure, filename, *args, **kwargs):
        normalize_figure_text(figure)
        result = original(figure, filename, *args, **kwargs)
        if not isinstance(filename, (str, Path)):
            return result
        stem = mapping.get(Path(filename).resolve())
        if stem is None:
            return result
        # No glob, deletion, directory cleanup, or write to any figure_01 file.
        options = {k: v for k, v in kwargs.items() if k not in ('dpi', 'format', 'metadata')}
        with __import__('matplotlib').rc_context({'pdf.fonttype': 42, 'ps.fonttype': 42}):
            for extension in ('pdf', 'png'):
                original(figure, out / f'{stem}.{extension}', dpi=600, format=extension, **options)
        return result

    save_and_export._paper_hd_original = original
    Figure.savefig = save_and_export
    return out
