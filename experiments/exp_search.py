"""Part B and C: algorithms, heuristics, inadmissible case, memory limit,
random scenarios with 95% CIs, ablation, routes."""
import numpy as np

from deliveryagent import heuristics as H
from deliveryagent import search as S
from deliveryagent.api import build_problem
from deliveryagent.scenarios import make_scenario
from deliveryagent.stats import fmt, mean_ci
from deliveryagent.viz import (bar_with_ci, draw_grid, draw_route, plt, route_geometry, route_legend, route_text,
                              terrain_legend)

from .common import ALGS, df, log, run_alg, save_fig, save_table

HEURS = {"manhattan_nearest": "B1: Manhattan-nearest", "manhattan_farthest": "B2: Manhattan-farthest",
         "trm": "TRM (ours)"}
ABL = {"trm": "TRM full", "trm_no_mst": "TRM - MST term", "trm_manhattan": "TRM - terrain/obstacle map",
       "manhattan_nearest": "neither (B1)"}


def _row(name, alg, res, kb, extra=None):
    r = {"instance": name, "algorithm": alg, "status": res.status, "cost": res.cost if res.solved else np.nan,
         "steps": res.depth if res.solved else np.nan, "expanded": res.expanded, "generated": res.generated,
         "peak nodes stored": res.max_stored, "peak memory KB": kb, "runtime ms": res.runtime * 1e3}
    r.update(extra or {})
    return r


def instances(inst, cfg):
    yield inst.instance_id + " (ours)", inst
    for i in range(cfg["experiments"]["n_scenarios"]):
        yield None, make_scenario(cfg, i)


# --------------------------------------------------------------- B.1 / C.2
def compare_algorithms(inst, cfg, stamp):
    lim = {"node_budget": cfg["experiments"]["node_budget"], "time_budget": cfg["experiments"]["time_budget_s"]}
    rows = []
    for label, I in instances(inst, cfg):
        P, _ = build_problem(I)
        hs = H.HeuristicSet(P)
        for alg in ALGS:
            res, kb = run_alg(P, alg, hs, "trm", **lim)
            rows.append(_row(label or I.instance_id, alg, res, kb))
        log(f"  algorithms done on {label or I.instance_id}")
    data = df(rows)
    ours = data[data.instance.str.endswith("(ours)")].drop(columns=["instance"])
    save_table(ours, "tab_algorithms_instance", f"All algorithms on instance {inst.instance_id} (Greedy and A* use TRM)", stamp)
    # optimality gap vs UCS per instance
    ucs = data[data.algorithm == "UCS"].set_index("instance")["cost"]
    data["gap %"] = [100 * (c / ucs[i] - 1) if np.isfinite(c) else np.nan for i, c in zip(data.instance, data.cost)]
    summary = []
    for alg in ALGS:
        d = data[data.algorithm == alg]
        row = {"algorithm": alg, "solved": f"{int((d.status == 'ok').sum())}/{len(d)}"}
        for col, lab, dig in (("cost", "path cost", 1), ("gap %", "gap vs UCS %", 1), ("expanded", "nodes expanded", 0),
                              ("runtime ms", "runtime ms", 1), ("peak memory KB", "peak memory KB", 0)):
            m, h, _ = mean_ci(d[col])
            row[lab] = fmt(m, h, dig)
        summary.append(row)
    save_table(df(summary), "tab_algorithms_ci",
               f"Algorithms over our instance + {cfg['experiments']['n_scenarios']} seeded scenarios: mean ± 95% CI (solved runs)", stamp)
    import os
    from . import common
    data.to_csv(os.path.join(common.TAB, "raw_algorithms.csv"), index=False)
    # figure: expanded and runtime with CI
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.4))
    for ax, col, lab in ((axes[0], "expanded", "nodes expanded (log)"), (axes[1], "peak memory KB", "peak memory KB (log)")):
        ms, hs_ = zip(*[mean_ci(data[data.algorithm == a][col])[:2] for a in ALGS])
        bar_with_ci(ax, ALGS, ms, hs_, lab, log=True)
    fig.suptitle("Algorithms: mean and 95% CI over 21 cities", y=1.02)
    save_fig(fig, "fig_algorithms_ci", stamp)
    return data


# ------------------------------------------------------------------- B.3
def heuristic_checks(inst, cfg, stamp):
    """Admissibility / consistency of every heuristic over every reachable state
    of our instance and of each scenario (exact h* by reverse Dijkstra)."""
    rows = []
    agg = {h: {"adm": 0, "cons": 0, "ratio": []} for h in H.HeuristicSet.NAMES if h != "zero"}
    for label, I in instances(inst, cfg):
        P, _ = build_problem(I)
        hs = H.HeuristicSet(P)
        states, edges = H.explore_state_space(P)
        hstar = H.true_cost_to_go(states, edges, P)
        for h in agg:
            c = H.check_heuristic(hs.get(h), states, edges, hstar)
            agg[h]["adm"] += c["admissibility_violations"]
            agg[h]["cons"] += c["consistency_violations"]
            agg[h]["ratio"].append(c["mean_h_over_hstar"])
            if label:
                rows.append({"heuristic": h, "states": c["states"], "edges": c["edges"],
                             "admissibility violations": c["admissibility_violations"],
                             "consistency violations": c["consistency_violations"],
                             "mean h/h*": c["mean_h_over_hstar"]})
    save_table(df(rows), "tab_heuristic_checks_instance",
               f"Heuristic checks on every reachable state/edge of instance {inst.instance_id}", stamp, ".3f")
    rows2 = [{"heuristic": h, "admissibility violations (21 cities)": v["adm"],
              "consistency violations (21 cities)": v["cons"],
              "mean h/h* ± CI": fmt(*mean_ci(v["ratio"])[:2], 3)} for h, v in agg.items()]
    save_table(df(rows2), "tab_heuristic_checks_all", "Heuristic checks over all 21 cities", stamp)


def compare_heuristics(inst, cfg, stamp, names=HEURS, table="tab_heuristics", title=None):
    rows = []
    for label, I in instances(inst, cfg):
        P, _ = build_problem(I)
        hs = H.HeuristicSet(P)
        for h in names:
            res, kb = run_alg(P, "A*", hs, h)
            rows.append(_row(label or I.instance_id, h, res, kb))
    data = df(rows)
    out = []
    for h, lab in names.items():
        d = data[data.algorithm == h]
        o = d[d.instance.str.endswith("(ours)")].iloc[0]
        row = {"heuristic": lab, "ours: expanded": int(o.expanded), "ours: cost": o.cost}
        for col, l, dig in (("expanded", "expanded", 0), ("runtime ms", "runtime ms", 2),
                            ("peak memory KB", "memory KB", 0), ("cost", "cost", 1)):
            row[f"21 cities: {l}"] = fmt(*mean_ci(d[col])[:2], dig)
        out.append(row)
    save_table(df(out), table, title or "A* with each heuristic: our instance and mean ± 95% CI over 21 cities", stamp)
    return data


# ------------------------------------------------------------------- B.4
def inadmissible_case(inst, cfg, stamp):
    w = cfg["experiments"]["inadmissible_weight"]
    variants = [("A* + TRM (admissible)", "A*", "trm"), ("A* + sum-relaxed (inadmissible)", "A*", "sum_relaxed"),
                (f"WA* w={w:g} + TRM (inadmissible)", f"WA*(w={w:g})", "trm"), ("Greedy + TRM", "Greedy", "trm")]
    rows, best = [], None
    for label, I in instances(inst, cfg):
        P, _ = build_problem(I)
        hs = H.HeuristicSet(P)
        base = None
        for name, alg, h in variants:
            res, _ = run_alg(P, alg, hs, h, memory=False)
            base = base or res
            gap = 100 * (res.cost / base.cost - 1)
            rows.append({"instance": label or I.instance_id, "method": name, "cost": res.cost, "gap %": gap,
                         "expanded": res.expanded, "runtime ms": res.runtime * 1e3})
            if name.startswith("A* + sum") and (best is None or gap > best[0]):
                best = (gap, I, label)
    data = df(rows)
    summ = []
    for name, _, _ in variants:
        d = data[data.method == name]
        o = d[d.instance.str.endswith("(ours)")].iloc[0]
        summ.append({"method": name, "ours: cost": o.cost, "ours: gap %": o["gap %"], "ours: expanded": int(o.expanded),
                     "21 cities: gap % ": fmt(*mean_ci(d["gap %"])[:2], 2),
                     "cities with worse plan": int((d["gap %"] > 1e-9).sum()),
                     "21 cities: expanded": fmt(*mean_ci(d["expanded"])[:2], 0)})
    save_table(df(summ), "tab_inadmissible", "Faster but inadmissible heuristics: plan quality gap vs optimal A*", stamp)
    # route figure for the worst case of the inadmissible heuristic
    gap, I, label = best
    P, _ = build_problem(I)
    hs = H.HeuristicSet(P)
    r1, _ = run_alg(P, "A*", hs, "trm", memory=False)
    r2, _ = run_alg(P, "A*", hs, "sum_relaxed", memory=False)
    fig, ax = plt.subplots(figsize=(3.4, 3.9))
    draw_grid(ax, I.grid, I.start, I.stops)
    g1, g2 = route_geometry(P, r1.actions), route_geometry(P, r2.actions)
    draw_route(ax, g1, 0, f"A*+TRM: cost {r1.cost:g}, {route_text(g1)}", offset=-0.11)
    draw_route(ax, g2, 1, f"A*+sum: cost {r2.cost:g}, {route_text(g2)}", offset=0.11)
    route_legend(ax)
    ax.set_title(f"Inadmissible heuristic, city {I.instance_id}: gap {gap:.1f}%")
    save_fig(fig, "fig_inadmissible_route", stamp)
    log(f"Worst inadmissible case: {I.instance_id} gap {gap:.2f}% (cost {r2.cost} vs {r1.cost})")
    return gap, I.instance_id


# ------------------------------------------------------------------- B.5
def memory_limit(inst, cfg, stamp):
    """A* (frontier + reached table) vs IDS (path + bounded transposition table)
    under the same cap on nodes held in memory."""
    P, _ = build_problem(inst)
    hs = H.attach(P, "trm")
    budget = cfg["experiments"]["node_budget"]
    rows = []
    free_a = S.astar(P)
    free_ids = S.ids(P)
    for M in cfg["experiments"]["memory_limits"] + [None]:
        a = S.astar(P, memory_limit=M)
        tl = None if M is None else max(M - 64, 0)          # leave room for the path
        i = S.ids(P, table_limit=tl, memory_limit=M, node_budget=budget, time_budget=cfg["experiments"]["time_budget_s"])
        rows.append({"memory cap (nodes)": "none" if M is None else M,
                     "A* status": a.status, "A* cost": a.cost if a.solved else np.nan, "A* expanded": a.expanded,
                     "A* peak nodes": a.max_stored,
                     "IDS status": i.status, "IDS cost": i.cost if i.solved else np.nan, "IDS expanded": i.expanded,
                     "IDS peak nodes": i.max_stored, "IDS runtime ms": i.runtime * 1e3})
    save_table(df(rows), "tab_memory_limit",
               f"A* vs IDS under a memory cap on instance {inst.instance_id} (A* needs {free_a.max_stored} nodes)", stamp)
    # pure IDS (path only, no table) on sub-problems of growing size
    rows2 = []
    from deliveryagent.world import DeliveryProblem
    order = sorted(inst.stops, key=lambda s: abs(s[0] - inst.start[0]) + abs(s[1] - inst.start[1]))
    for k in range(1, len(order) + 1):
        sub = DeliveryProblem(P.world, inst.start, order[:k])
        H.attach(sub, "trm")
        a = S.astar(sub)
        i = S.ids(sub, use_table=False, node_budget=budget, time_budget=cfg["experiments"]["time_budget_s"])
        rows2.append({"stops": k, "A* expanded": a.expanded, "A* peak nodes": a.max_stored, "A* steps": a.depth,
                      "IDS(no table) status": i.status, "IDS expanded": i.expanded, "IDS peak nodes": i.max_stored,
                      "IDS steps": i.depth if i.solved else np.nan, "IDS runtime ms": i.runtime * 1e3})
    save_table(df(rows2), "tab_memory_pure_ids", "Pure IDS (path memory only) vs A* on growing sub-problems", stamp)
    log(f"free A*: {free_a.max_stored} nodes, free IDS: {free_ids.max_stored} nodes")


# ------------------------------------------------------------------- C.3
def route_figures(inst, stamp):
    P, _ = build_problem(inst)
    hs = H.HeuristicSet(P)
    fig, ax = plt.subplots(figsize=(3.4, 3.95))
    draw_grid(ax, inst.grid, inst.start, inst.stops)
    for k, alg in enumerate(["A*", "BFS", "Greedy"]):
        r, _ = run_alg(P, alg, hs, "trm", memory=False)
        g = route_geometry(P, r.actions)
        draw_route(ax, g, k, f"{alg}: cost {r.cost:g}, {route_text(g)}", offset=(k - 1) * 0.22)
    route_legend(ax)
    wind = inst.config["twists"]["wind_drift"]["schedule"]
    ax.set_title(f"Routes on {inst.instance_id} (wind {''.join(wind)} per step)")
    save_fig(fig, "fig_routes", stamp)


# ------------------------------------------------------------------- C.4
def ablation(inst, cfg, stamp):
    return compare_heuristics(inst, cfg, stamp, ABL, "tab_ablation",
                              "Ablation of TRM: remove one component at a time (A*, mean ± 95% CI over 21 cities)")


def run(inst, cfg, stamp):
    log("\n=== Part B/C: search ===")
    route_figures(inst, stamp)
    compare_algorithms(inst, cfg, stamp)
    heuristic_checks(inst, cfg, stamp)
    compare_heuristics(inst, cfg, stamp)
    inadmissible_case(inst, cfg, stamp)
    memory_limit(inst, cfg, stamp)
    ablation(inst, cfg, stamp)
