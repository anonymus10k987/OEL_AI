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
from deliveryagent.viz import draw_grid, draw_route, plt, route_geometry, route_legend, route_text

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
    # figure: price of fog vs radius
    fig, ax = plt.subplots(figsize=(3.4, 3.3))
    for k, (mode, ls) in enumerate((("optimistic", "-o"), ("expected", "--s"))):
        ms, hs = zip(*[mean_ci(data[(data["unknown cost"] == mode) & (data.radius == R)]["price of fog %"])[:2] for R in radii])
        ax.errorbar([str(r) for r in radii], ms, yerr=hs, fmt=ls, color="black" if k == 0 else "#666666",
                    markersize=3.5, capsize=3, linewidth=1, markerfacecolor="white", label=f"unknown = {mode}")
    ax.set_xlabel("fog radius (cells)")
    ax.set_ylabel("extra cost vs full map (%)")
    ax.grid(color="#d0d0d0", linewidth=0.4)
    ax.legend(fontsize=7)
    ax.set_title("Price of fog (21 cities, 95% CI)")
    save_fig(fig, "fig_fog_sweep", stamp)
    # trajectory figure on our instance at the configured radius
    fog = Fog(**fcfg)
    out = run_online(inst, fog, twist_factory(inst), astar_trm)
    P, _ = build_problem(inst)
    r = astar_trm(P)
    known = np.zeros_like(inst.grid, dtype=bool)
    for cell in out["trajectory"]:
        rr, cc = fog.visible(cell, inst.n)
        known[rr, cc] = True
    fig, ax = plt.subplots(figsize=(3.4, 3.9))
    draw_grid(ax, inst.grid, inst.start, inst.stops, known=known)
    g0, g1 = route_geometry(P, r.actions), route_geometry(P, out["actions"])
    assert g1["cells"] == out["trajectory"], "drawn fog route must match the executed trajectory"
    draw_route(ax, g0, 0, f"full map: cost {r.cost:g}, {route_text(g0)}", offset=-0.11)
    draw_route(ax, g1, 1, f"fog r={fog.radius}: cost {out['cost']:g}, {route_text(g1)}, {out['replans']} replans",
               offset=0.11)
    from matplotlib.patches import Patch
    ax.add_artist(ax.legend(handles=[Patch(facecolor="white", edgecolor="#9a9a9a", hatch="....", label="never seen")],
                            loc="upper right", fontsize=6.5, framealpha=0.95))
    route_legend(ax)
    ax.set_title("Fog: cells never seen are faded")
    save_fig(fig, "fig_fog_route", stamp)


def run(inst, cfg, stamp):
    log("\n=== Twists ===")
    fog_sweep(inst, cfg, stamp)
