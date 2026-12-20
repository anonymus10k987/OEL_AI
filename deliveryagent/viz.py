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


def draw_route(ax, cells, k=0, label=None, offset=0.0):
    st = ROUTE_STYLES[k % len(ROUTE_STYLES)]
    rr = np.array([c[0] for c in cells], dtype=float) + offset
    cc = np.array([c[1] for c in cells], dtype=float) + offset
    ax.plot(cc, rr, linestyle=st["ls"], color=st["color"], linewidth=st["lw"], label=label, zorder=5 + k * 0.1,
            solid_capstyle="round", solid_joinstyle="round")
    # direction arrows every few segments
    for j in range(2, len(cells) - 1, 6):
        ax.annotate("", xy=(cc[j + 1], rr[j + 1]), xytext=(cc[j], rr[j]),
                    arrowprops=dict(arrowstyle="-|>", color=st["color"], lw=0, mutation_scale=7), zorder=6)


def route_legend(ax, ncol=2):
    h, l = ax.get_legend_handles_labels()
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
