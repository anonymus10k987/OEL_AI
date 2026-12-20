"""Shared helpers: output folders, stamped tables, stamped figures, logging,
and a measured run of any algorithm (time run + separate tracemalloc run)."""
import gc
import os
import time
import tracemalloc

import pandas as pd

from deliveryagent import heuristics as H
from deliveryagent import search as S
from deliveryagent.viz import add_stamp, plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results")
TAB = os.path.join(OUT, "tables")
FIG = os.path.join(OUT, "figures")
for d in (TAB, FIG):
    os.makedirs(d, exist_ok=True)

_LOG = []


def set_output(folder):
    """Send tables/figures/log to another folder (used by --quick so the full results stay intact)."""
    global OUT, TAB, FIG
    OUT = folder
    TAB, FIG = os.path.join(OUT, "tables"), os.path.join(OUT, "figures")
    for d in (TAB, FIG):
        os.makedirs(d, exist_ok=True)


def log(msg=""):
    print(msg, flush=True)
    _LOG.append(str(msg))


def flush_log(stamp):
    with open(os.path.join(OUT, "console_log.txt"), "w") as f:
        f.write(stamp + "\n" + "\n".join(_LOG) + "\n")


def save_table(df, name, title, stamp, floatfmt=".2f"):
    """CSV (stamp in the first line) + Markdown (title, stamp, table)."""
    with open(os.path.join(TAB, f"{name}.csv"), "w") as f:
        f.write(f"# {stamp}\n")
        df.to_csv(f, index=False)
    with open(os.path.join(TAB, f"{name}.md"), "w") as f:
        f.write(f"### {title}\n\n_{stamp}_\n\n")
        f.write(df.to_markdown(index=False, floatfmt=floatfmt))
        f.write("\n")
    log(f"\n[{name}] {title}\n{stamp}\n" + df.to_string(index=False))


def save_fig(fig, name, stamp, panels=False):
    if not panels:
        for ax in fig.axes:                     # IEEE style: the caption carries the title
            ax.set_title("")
    if fig._suptitle is not None:
        fig._suptitle.set_text("")
    if panels:                                  # small multiples: shared legend + stamp below the panels
        fig.tight_layout(rect=(0, 0.215, 1, 1), w_pad=1.2)
    else:
        fig.tight_layout(rect=(0, 0.055, 1, 1))  # leave a strip at the bottom for the stamp
    add_stamp(fig, stamp)
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(FIG, f"{name}.{ext}"), bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)
    log(f"[figure] results/figures/{name}.png")


ALGS = ["BFS", "UCS", "DLS", "IDS", "Greedy", "A*"]


def dls_limit(problem):
    """DLS depth limit chosen without solving: 2 x the step length of a
    nearest-neighbour tour over the stops in Manhattan distance."""
    W = problem.world
    cur = W.cell(problem.initial()[0])
    left = [s for i, s in enumerate(problem.stops) if not problem.start_mask >> i & 1]
    steps = 0
    while left:
        nxt = min(left, key=lambda u: abs(u[0] - cur[0]) + abs(u[1] - cur[1]))
        steps += abs(nxt[0] - cur[0]) + abs(nxt[1] - cur[1])
        left.remove(nxt)
        cur = nxt
    return 2 * steps


def run_alg(problem, alg, hs=None, heuristic="trm", memory=True, **lim):
    """Run one algorithm; returns (SearchResult, peak_kb). Heuristic for Greedy and A*."""
    if alg in ("Greedy", "A*") or alg.startswith("WA*"):
        H.attach(problem, heuristic, hs)
    fn = {
        "BFS": lambda: S.bfs(problem, **lim),
        "UCS": lambda: S.ucs(problem, **lim),
        "DLS": lambda: S.dls(problem, dls_limit(problem), **lim),
        "IDS": lambda: S.ids(problem, **lim),
        "Greedy": lambda: S.greedy(problem, **lim),
        "A*": lambda: S.astar(problem, **lim),
    }.get(alg)
    if fn is None and alg.startswith("WA*"):
        w = float(alg.split("=")[1].rstrip(")"))
        fn = lambda: S.astar(problem, weight=w, **lim)  # noqa: E731
    problem._cache = {}                       # no warm transition cache between runs
    gc.collect()
    res = fn()
    peak_kb = float("nan")
    if memory:
        problem._cache = {}
        gc.collect()
        tracemalloc.start()
        fn()
        peak_kb = tracemalloc.get_traced_memory()[1] / 1024
        tracemalloc.stop()
    return res, peak_kb


def timer():
    t0 = time.perf_counter()
    return lambda: time.perf_counter() - t0


def df(rows):
    return pd.DataFrame(rows)
