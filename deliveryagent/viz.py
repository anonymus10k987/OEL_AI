"""Black-and-white figures in IEEE style. Blue is used only for the member stamp."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import ListedColormap  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from matplotlib import patheffects as pe  # noqa: E402

BLUE = "#1f4e9c"
GRAYS = ["#ffffff", "#d9d9d9", "#a6a6a6", "#6e6e6e"]          # road, grass, mud, ford
LINESTYLES = [("-", "o"), ("--", "s"), (":", "^"), ("-.", "D")]
LINECOLORS = ["#000000", "#4d4d4d", "#000000", "#7f7f7f"]

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["STIXGeneral", "Times New Roman", "DejaVu Serif"],
    "mathtext.fontset": "stix", "font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9,
    "legend.fontsize": 7.5, "xtick.labelsize": 8, "ytick.labelsize": 8,
    "axes.edgecolor": "black", "axes.linewidth": 0.6, "savefig.dpi": 400,
})


def add_stamp(fig, stamp, y=0.008):
    fig.text(0.5, y, stamp, ha="center", va="bottom", fontsize=6.5, color=BLUE)


TERRAIN_SHADES = ["#ffffff", "#ededed", "#d9d9d9", "#c4c4c4"]     # road, grass, mud, ford (light, calm)
WALL = "#3a3a3a"
ROUTE_STYLES = [dict(color="#000000", ls="-", lw=1.9), dict(color=BLUE, ls="-", lw=1.9),
                dict(color="#8c8c8c", ls=(0, (4, 1.5)), lw=1.9), dict(color="#000000", ls=(0, (1, 1.2)), lw=1.9)]


def draw_grid(ax, grid, start, stops, terrain_cost=None, known=None, show_ids=True):
    from matplotlib.patches import Rectangle
    n = grid.shape[0]
    img = np.where(grid < 0, 4, grid)
    cmap = ListedColormap(TERRAIN_SHADES + [WALL])
    ax.imshow(img, cmap=cmap, vmin=0, vmax=4, interpolation="nearest", zorder=0)
    ax.set_xticks(np.arange(-.5, n, 1), minor=True)
    ax.set_yticks(np.arange(-.5, n, 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=0.6)
    ax.tick_params(which="minor", length=0)
    if known is not None:                      # unseen cells: light dot hatch
        for r in range(n):
            for c in range(n):
                if not known[r, c] and grid[r, c] >= 0:
                    ax.add_patch(Rectangle((c - .5, r - .5), 1, 1, fill=False, hatch="....",
                                           edgecolor="#9a9a9a", linewidth=0, zorder=1))
    step = 5
    ax.set_xticks(range(0, n, step))
    ax.set_yticks(range(0, n, step))
    for sp in ax.spines.values():
        sp.set_linewidth(0.6)
    ax.plot(start[1], start[0], marker="^", color="black", markeredgecolor="white", markeredgewidth=0.8,
            markersize=9, zorder=8, linestyle="none")
    for i, (r, c) in enumerate(stops):
        ax.plot(c, r, marker="o", color="white", markeredgecolor="black", markeredgewidth=1.1, markersize=9.5,
                zorder=8, linestyle="none")
        if show_ids:
            ax.text(c, r + 0.04, str(i + 1), ha="center", va="center", fontsize=6.5, fontweight="bold", zorder=9)
    ax.set_xlabel("column")
    ax.set_ylabel("row")


def marker_handles():
    from matplotlib.lines import Line2D
    return [Line2D([], [], marker="^", color="black", markeredgecolor="white", linestyle="none", markersize=7,
                   label="depot (start)"),
            Line2D([], [], marker="o", color="white", markeredgecolor="black", linestyle="none", markersize=7,
                   label="delivery stop")]


def terrain_legend(ax, terrain_cost, loc="upper left", extra=(), anchor=None, ncol=1):
    names = ["road", "grass", "mud", "ford"]
    handles = [Patch(facecolor=TERRAIN_SHADES[i], edgecolor="#7f7f7f", linewidth=0.5,
                     label=f"{t} ({terrain_cost[t]})") for i, t in enumerate(names)]
    handles.append(Patch(facecolor=WALL, label="blocked"))
    handles.extend(extra)
    ax.legend(handles=handles, loc=loc, framealpha=0.9, fontsize=6.5, bbox_to_anchor=anchor, ncol=ncol,
              columnspacing=0.8, handlelength=1.2, frameon=False)


def route_geometry(problem, actions, s0=None):
    """Cells visited by an action sequence, with the wind-drift segments and the waits marked.

    Segment j joins cells[j] -> cells[j+1]. A drift move adds two cells; its second segment is the push.
    """
    s = problem.initial() if s0 is None else s0
    cells = [problem.world.cell(s[0])]
    drift, waits, after = set(), {}, []
    for a in actions:
        c = problem.path_cells(s, [a])
        if a == "wait":
            waits[cells[-1]] = waits.get(cells[-1], 0) + 1
        elif len(c) > 2:
            drift.add(len(cells))
        cells += c[1:]
        s, _ = problem.step(s, a)
        after.append(problem.world.cell(s[0]))
    return {"cells": cells, "drift": drift, "waits": waits, "actions": len(actions), "after": after,
            "n_wait": sum(waits.values()), "n_drift": len(drift)}


def _lane_points(cells, base, lane=0.09):
    """Shift every segment to its right-hand side, so a back-and-forth trip shows as two parallel lines."""
    P = np.array(cells, dtype=float)
    segs = np.diff(P, axis=0)
    norms = np.zeros_like(segs)
    for j, (dr, dc) in enumerate(segs):
        L = abs(dr) + abs(dc)
        if L:
            norms[j] = np.array([dc, -dr]) / L        # right-hand normal in (row, col)
    V = P.copy()
    for j in range(len(P)):
        nb = [norms[i] for i in (j - 1, j) if 0 <= i < len(segs)]
        V[j] += (sum(nb) / max(len(nb), 1)) * lane + base
    return V


def draw_route(ax, route, k=0, label=None, offset=0.0):
    """route: a list of cells, or the dict from route_geometry (then drift and waits are drawn too)."""
    if not isinstance(route, dict):
        route = {"cells": list(route), "drift": set(), "waits": {}}
    st = ROUTE_STYLES[k % len(ROUTE_STYLES)]
    cells = route["cells"]
    V = _lane_points(cells, offset)
    rr, cc = V[:, 0], V[:, 1]
    used = getattr(ax, "_route_extras", set())
    # normal segments as one line (so the dash pattern is continuous), drift segments drawn separately
    keep = np.ones(len(cells), dtype=bool)
    xs, ys = [], []
    for j in range(len(cells) - 1):
        if j in route["drift"]:
            xs += [np.nan]; ys += [np.nan]
            continue
        if not xs or np.isnan(xs[-1]) or xs[-1] != cc[j] or ys[-1] != rr[j]:
            xs += [cc[j]]; ys += [rr[j]]
        xs += [cc[j + 1]]; ys += [rr[j + 1]]
    ax.plot(xs, ys, linestyle=st["ls"], color=st["color"], linewidth=st["lw"], label=label, zorder=5 + k * 0.1,
            solid_capstyle="round", solid_joinstyle="round")
    for j in route["drift"]:
        ax.annotate("", xy=(cc[j + 1], rr[j + 1]), xytext=(cc[j], rr[j]), zorder=6,
                    arrowprops=dict(arrowstyle="-|>", color=st["color"], lw=1.0, ls=(0, (1, 1)), mutation_scale=8))
        used.add("drift")
    # one small arrowhead on every other ordinary segment shows the direction of travel
    for j in range(0, len(cells) - 1, 2):
        if j in route["drift"] or (rr[j] == rr[j + 1] and cc[j] == cc[j + 1]):
            continue
        mx, my = (cc[j] + cc[j + 1]) / 2, (rr[j] + rr[j + 1]) / 2
        ax.annotate("", xy=(mx + (cc[j + 1] - cc[j]) * 0.12, my + (rr[j + 1] - rr[j]) * 0.12), xytext=(mx, my),
                    arrowprops=dict(arrowstyle="-|>", color=st["color"], lw=0, mutation_scale=6.5), zorder=6)
    for (r, c), n in route["waits"].items():
        ax.annotate(f"W{n}" if n > 1 else "W", xy=(c + offset, r + offset), xytext=(c + offset + 0.55, r + offset - 0.55),
                    fontsize=5.5, color=st["color"], ha="center", va="center", zorder=8,
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec=st["color"], lw=0.6),
                    arrowprops=dict(arrowstyle="-", color=st["color"], lw=0.5))
        used.add("wait")
    ax._route_extras = used


def route_legend(ax, ncol=2):
    from matplotlib.lines import Line2D
    h, l = ax.get_legend_handles_labels()
    used = getattr(ax, "_route_extras", set())
    if "drift" in used:
        h.append(Line2D([], [], color="#555555", lw=1.0, ls=(0, (1, 1)), marker=">", markersize=3.5))
        l.append("pushed by wind")
    if "wait" in used:
        h.append(Line2D([], [], ls="none", marker="s", markersize=5, markerfacecolor="white", markeredgecolor="#555555"))
        l.append("W$n$ = waited $n$ steps")
    h += marker_handles()
    l += [x.get_label() for x in marker_handles()]
    ax.legend(h, l, loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=ncol, frameon=False, fontsize=6.8,
              handlelength=2.2, columnspacing=1.0)


def bar_with_ci(ax, labels, means, halves, ylabel, log=False, hatches=None):
    hatches = hatches or ["", "///", "...", "xxx", "\\\\\\", "---", "+++", "ooo"]
    x = np.arange(len(labels))
    for i in range(len(labels)):
        ax.bar(x[i], means[i], yerr=halves[i], color="white", edgecolor="black", hatch=hatches[i % len(hatches)],
               linewidth=0.7, capsize=3, error_kw={"elinewidth": 0.7})
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=20, ha="right")
    ax.set_ylabel(ylabel)
    if log:
        ax.set_yscale("log")
    ax.grid(axis="y", color="#d0d0d0", linewidth=0.4)
    ax.set_axisbelow(True)


def route_text(g):
    """Legend text for a route: actions, with waits and wind pushes spelled out."""
    extra = []
    if g["n_wait"]:
        extra.append(f"{g['n_wait']} wait" + ("s" if g["n_wait"] > 1 else ""))
    if g["n_drift"]:
        extra.append(f"{g['n_drift']} push" + ("es" if g["n_drift"] > 1 else ""))
    return f"{g['actions']} actions" + (f" ({', '.join(extra)})" if extra else "")


# ------------------------------------------------------------ small multiples
PANEL_IN = 2.3          # every map panel has the same size (inches), so figures line up in the report


def panel_figure(n):
    fig, axes = plt.subplots(1, n, figsize=(PANEL_IN * n + 0.25, PANEL_IN + 0.95), squeeze=False)
    return fig, list(axes[0])


def step_labels(ax, g, every=5, offset=0.0, avoid=()):
    """Small step numbers along a route (action index after which the van is at that cell)."""
    seen = set()
    avoid = set(map(tuple, avoid))
    for i, cell in enumerate(g["after"], start=1):
        if (i % every and i != len(g["after"])) or cell in seen or cell in g["waits"]:
            continue
        seen.add(cell)
        d = 0.85 if tuple(cell) in avoid else 0.42          # keep clear of stop / depot markers
        ax.text(cell[1] + offset - d, cell[0] + offset - d, str(i), fontsize=5, ha="center", va="center",
                zorder=9, bbox=dict(boxstyle="circle,pad=0.12", fc="white", ec="#555555", lw=0.4))


def map_panel(ax, grid, start, stops, g, title, known=None, k=0, every=5):
    draw_grid(ax, grid, start, stops, known=known)
    draw_route(ax, g, k, None, offset=0.0)
    step_labels(ax, g, every, avoid=list(stops) + [tuple(start)])
    ax.set_title(title, fontsize=7.5, pad=3)
    ax.set_xlabel("column", fontsize=7, labelpad=1)
    ax.set_ylabel("row", fontsize=7, labelpad=1)
    ax.tick_params(labelsize=6.5)


def panels_legend(fig, axes, terrain_cost, extra_labels=()):
    """One legend under all panels: terrain, markers, and the route symbols actually used."""
    from matplotlib.lines import Line2D
    used = set().union(*[getattr(a, "_route_extras", set()) for a in axes])
    names = ["road", "grass", "mud", "ford"]
    h = [Patch(facecolor=TERRAIN_SHADES[i], edgecolor="#7f7f7f", linewidth=0.5, label=f"{t} ({terrain_cost[t]})")
         for i, t in enumerate(names)]
    h.append(Patch(facecolor=WALL, label="blocked"))
    h += marker_handles()
    h.append(Line2D([], [], color="black", lw=1.6, label="route (arrow = direction)"))
    h.append(Line2D([], [], ls="none", marker="o", markersize=5, markerfacecolor="white", markeredgecolor="#555555",
                    label="$n$ = after action $n$"))
    if "drift" in used:
        h.append(Line2D([], [], color="#555555", lw=1.0, ls=(0, (1, 1)), marker=">", markersize=3.5,
                        label="pushed by wind"))
    if "wait" in used:
        h.append(Line2D([], [], ls="none", marker="s", markersize=5, markerfacecolor="white",
                        markeredgecolor="#555555", label="W$n$ = waited $n$ steps"))
    h += list(extra_labels)
    fig.legend(handles=h, loc="upper center", ncol=5 if len(fig.axes) > 2 else 4, frameon=False,
               fontsize=6.3, columnspacing=1.0, handlelength=1.6, bbox_to_anchor=(0.5, 0.215))
