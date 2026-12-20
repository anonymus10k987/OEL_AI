"""Twist experiments: fog (online replanning) (the tidal-ford effect is in exp_part_a.twist_effect)."""
import copy

import numpy as np

from deliveryagent import heuristics as H
from deliveryagent import search as S
from deliveryagent.api import build_problem
from deliveryagent.instance import apply_overrides
from deliveryagent.scenarios import make_scenario
from deliveryagent.stats import fmt, mean_ci
from deliveryagent.twists import twist_factory
from deliveryagent.twists.fog import Fog, run_online
from deliveryagent.viz import map_panel, panel_figure, panels_legend, plt, route_geometry, route_text

from .common import df, log, save_fig, save_table


def astar_trm(problem):
    H.attach(problem, "trm")
    return S.astar(problem)


def fog_sweep(inst, cfg, stamp):
    fcfg = {k: v for k, v in cfg["twists"]["fog_partial_observability"].items() if not k.startswith("_")}
    radii = cfg["experiments"]["fog_radii"]
    rows = []
    cities = [inst] + [make_scenario(cfg, i) for i in range(cfg["experiments"]["n_scenarios"])]
    for I in cities:
        P, _ = build_problem(I)
        oracle = astar_trm(P).cost
        for mode in ("optimistic", "expected"):
            for R in radii:
                fog = Fog(radius=R, metric=fcfg.get("metric", "chebyshev"), unknown_cost=mode)
                out = run_online(I, fog, twist_factory(I), astar_trm)
                rows.append({"city": I.instance_id, "unknown cost": mode, "radius": R, "solved": out["solved"],
                             "realised cost": out["cost"], "oracle cost": oracle,
                             "price of fog %": 100 * (out["cost"] / oracle - 1), "replans": out["replans"],
                             "expanded": out["expanded"], "seen %": 100 * out["known_fraction"]})
    data = df(rows)
    ours = data[data.city == inst.instance_id].drop(columns=["city"])
    save_table(ours, "tab_fog_instance", f"Fog on instance {inst.instance_id}: online A*+TRM with replanning vs full-knowledge plan", stamp)
    summ = []
    for mode in ("optimistic", "expected"):
        for R in radii:
            d = data[(data["unknown cost"] == mode) & (data.radius == R)]
            summ.append({"unknown cost": mode, "radius": R, "solved": f"{int(d.solved.sum())}/{len(d)}",
                         "price of fog %": fmt(*mean_ci(d["price of fog %"])[:2], 1),
                         "replans": fmt(*mean_ci(d.replans)[:2], 1), "expanded": fmt(*mean_ci(d.expanded)[:2], 0)})
    save_table(df(summ), "tab_fog_ci", "Fog radius sweep over 21 cities: mean ± 95% CI", stamp)
    # figure: (a) the online run on our instance, (b) price of fog vs radius over 21 cities
    fog = Fog(**fcfg)
    out = run_online(inst, fog, twist_factory(inst), astar_trm)
    P, _ = build_problem(inst)
    r = astar_trm(P)
    known = np.zeros_like(inst.grid, dtype=bool)
    for cell in out["trajectory"]:
        rr, cc = fog.visible(cell, inst.n)
        known[rr, cc] = True
    g1 = route_geometry(P, out["actions"])
    assert g1["cells"] == out["trajectory"], "drawn fog route must match the executed trajectory"
    same = list(out["actions"]) == list(r.actions)
    fig, axes = panel_figure(2)
    ax = axes[0]
    map_panel(ax, inst.grid, inst.start, inst.stops, g1,
              f"(a) under fog, radius {fog.radius}: cost {out['cost']:g}\n{route_text(g1)}, {out['replans']} replans",
              known=known)
    from collections import Counter
    for (rc, cc_), n in Counter(out["replan_cells"]).items():
        ax.text(cc_ + 0.45, rc + 0.45, f"R{n}" if n > 1 else "R", fontsize=5, ha="center", va="center", zorder=10,
                color="black", bbox=dict(boxstyle="square,pad=0.12", fc="#f2f2f2", ec="black", lw=0.4))
    ax = axes[1]
    for k, (mode, ls) in enumerate((("optimistic", "-o"), ("expected", "--s"))):
        ms, hs = zip(*[mean_ci(data[(data["unknown cost"] == mode) & (data.radius == R)]["price of fog %"])[:2] for R in radii])
        ax.errorbar(range(len(radii)), ms, yerr=hs, fmt=ls, color="black" if k == 0 else "#666666",
                    markersize=3.5, capsize=3, linewidth=1, markerfacecolor="white", label=f"unseen cells {mode}")
    ax.set_xticks(range(len(radii)))
    ax.set_xticklabels([str(R) if R < inst.n else "no fog" for R in radii])
    ax.set_box_aspect(1)
    ax.set_title("(b) extra cost of fog, 21 cities\nmean and 95% CI", fontsize=7.5, pad=3)
    ax.set_xlabel("fog radius (cells)", fontsize=7, labelpad=1)
    ax.set_ylabel("extra cost vs full map (%)", fontsize=7, labelpad=1)
    ax.tick_params(labelsize=6.5)
    ax.grid(color="#d0d0d0", linewidth=0.4)
    ax.legend(fontsize=6, frameon=False)
    from matplotlib.patches import Patch
    extra = [Patch(facecolor="white", edgecolor="#9a9a9a", hatch="....", label="never seen"),
             Patch(facecolor="#f2f2f2", edgecolor="black", label="R = replanned here")]
    panels_legend(fig, axes[:1], inst.terrain_cost, extra)
    save_fig(fig, "fig_fog", stamp, panels=True)
    log(f"Fog route identical to full-map plan: {same}")


def run(inst, cfg, stamp):
    log("\n=== Twists ===")
    fog_sweep(inst, cfg, stamp)
