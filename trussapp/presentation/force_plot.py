"""Optional force-width visualization. The original SceneBuilder is unchanged."""

from copy import deepcopy
from .scene import OverviewSceneBuilder
from .i18n import Translator


def force_scene(truss, analysis, lang="en"):
    scene = deepcopy(OverviewSceneBuilder().build(truss, analysis, Translator(lang)))
    forces = {m.id: abs(m.force) for m in analysis.members}
    maximum = max(forces.values(), default=0.0)
    for item in scene.items:
        if item.type == "line" and item.ref and item.ref.kind == "member":
            item.width = (
                1.5 + 5.5 * forces.get(item.ref.id, 0.0) / maximum if maximum else 1.5
            )
    return scene


def plot_png(truss, result):
    """Portable scientific plot for the ninth Excel sheet, with loads/reactions."""
    from io import BytesIO
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg

    fig = Figure(figsize=(10, 5), dpi=120)
    FigureCanvasAgg(fig)
    ax = fig.subplots()
    points = {p.id: p for p in truss.points}
    maximum = max([abs(m.force) for m in result.members] + [1e-300])
    for m in result.members:
        a, b = points[m.start_point], points[m.end_point]
        color = {"tension": "#d1431b", "compression": "#1d5fd1", "zero": "#8a93a3"}[
            m.state.value
        ]
        ax.plot(
            [a.x, b.x],
            [a.y, b.y],
            color=color,
            linewidth=1.5 + 5.5 * abs(m.force) / maximum,
        )
        ax.annotate(
            f"{m.id}: {m.force:.6g} N",
            ((a.x + b.x) / 2, (a.y + b.y) / 2),
            xytext=(0, 8),
            textcoords="offset points",
            ha="center",
            fontsize=8,
        )
    for p in truss.points:
        ax.plot(p.x, p.y, "ko", markersize=4)
        ax.annotate(
            p.name or p.id, (p.x, p.y), xytext=(5, -12), textcoords="offset points"
        )
    vectors = [(l.point, l.fx, l.fy, "#b4208a", l.id) for l in truss.loads]
    vectors += [
        (
            r.point,
            r.value if r.axis == "x" else 0.0,
            r.value if r.axis == "y" else 0.0,
            "#148a4a",
            r.name,
        )
        for r in result.reactions
    ]
    span = max(
        max(p.x for p in truss.points) - min(p.x for p in truss.points),
        max(p.y for p in truss.points) - min(p.y for p in truss.points),
        1e-9,
    )
    scale = max([abs(fx) + abs(fy) for _, fx, fy, _, _ in vectors] + [1e-300])
    for pid, fx, fy, color, name in vectors:
        if fx == fy == 0:
            continue
        p = points[pid]
        dx, dy = fx / scale * span * 0.16, fy / scale * span * 0.16
        ax.annotate(
            "",
            (p.x + dx, p.y + dy),
            (p.x, p.y),
            arrowprops=dict(arrowstyle="->", color=color, lw=1.8),
        )
        ax.annotate(name, (p.x + dx, p.y + dy), color=color, fontsize=8)
    for s in truss.supports:
        p = points[s.point]
        ax.plot(
            p.x,
            p.y,
            marker="^" if s.kind == "pin" else "s",
            markersize=10,
            markerfacecolor="none",
            markeredgecolor="#a26a00",
        )
    ax.set(
        xlabel="x (m)",
        ylabel="y (m)",
        title="Tension: orange | Compression: blue | Zero: grey\nLoads: magenta | Reactions: green | Width = 1.5 + 5.5 |N| / max|N|",
    )
    ax.set_aspect("equal", adjustable="datalim")
    ax.margins(0.25)
    ax.grid(alpha=0.2)
    fig.tight_layout()
    stream = BytesIO()
    fig.savefig(stream, format="png")
    stream.seek(0)
    return stream
