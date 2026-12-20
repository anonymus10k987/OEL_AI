"""Twist experiments: fog (online replanning) and the candidate third twists."""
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
from deliveryagent.viz import draw_grid, draw_route, plt, route_legend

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
    draw_route(ax, P.path_cells(P.initial(), r.actions), 0, f"full map: cost {r.cost:g}")
    draw_route(ax, out["trajectory"], 1, f"fog r={fog.radius}: cost {out['cost']:g}, {out['replans']} replans", offset=0.15)
    from matplotlib.patches import Patch
    ax.add_artist(ax.legend(handles=[Patch(facecolor="white", edgecolor="#9a9a9a", hatch="....", label="never seen")],
                            loc="upper right", fontsize=6.5, framealpha=0.95))
    route_legend(ax)
    ax.set_title("Fog: cells never seen are faded")
    save_fig(fig, "fig_fog_route", stamp)


def third_twist_demo(inst, cfg, stamp):
    """Plug each candidate third twist in and show it changes cost / states."""
    rows = []
    for name in (None, "tidal_fords", "heavy_van", "priority_deadline"):
        I = copy.copy(inst)
        I.config = copy.deepcopy(inst.config)
        I.config["twists"]["third_twist"]["name"] = name
        P, _ = build_problem(I)
        H.attach(P, "trm")
        states, edges = H.explore_state_space(P)
        r = S.astar(P)
        rows.append({"third twist": name or "(none)", "clock period": P.world.period, "reachable states": len(states),
                     "A* status": r.status, "optimal cost": r.cost if r.solved else np.nan,
                     "steps": r.depth if r.solved else np.nan, "expanded": r.expanded})
    save_table(df(rows), "tab_third_twist_options", "Candidate third twists plugged into our instance (A* + TRM)", stamp)


def run(inst, cfg, stamp):
    log("\n=== Twists ===")
    fog_sweep(inst, cfg, stamp)
    third_twist_demo(inst, cfg, stamp)
