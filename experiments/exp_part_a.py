"""Part A: NumPy cost map vs Python loop, twist effect on the state space,
and the simple-reflex-agent failure in our city."""
import numpy as np

from deliveryagent import heuristics as H
from deliveryagent import search as S
from deliveryagent.api import build_problem
from deliveryagent.instance import TERRAINS, cost_map_loop, cost_map_vectorised, time_cost_maps
from deliveryagent.reflex import run_reflex
from deliveryagent.twists.tidal import TidalFords
from deliveryagent.twists.wind import WindDrift
from deliveryagent.viz import (draw_grid, map_panel, panel_figure, panels_legend, plt, route_geometry, route_text,
                              terrain_legend)
from deliveryagent.world import DeliveryProblem, World

from .common import df, log, save_fig, save_table


def cost_map_speed(inst):
    lut = inst.cost_lut()
    assert np.array_equal(cost_map_vectorised(inst.grid, lut), cost_map_loop(inst.grid, lut))
    rows = []
    rng = np.random.default_rng(int(inst.instance_id, 16))
    for n in (inst.n, 100, 400, 1000):
        g = inst.grid if n == inst.n else rng.choice([-1, 0, 1, 2, 3], size=(n, n)).astype(np.int8)
        reps = 200 if n <= 100 else 5
        t = time_cost_maps(g, lut, repeats=reps)
        rows.append({"grid": f"{n}x{n}", "cells": n * n, "vectorised_ms": t["vectorised"] * 1e3,
                     "loop_ms": t["loop"] * 1e3, "speed-up": t["loop"] / t["vectorised"]})
    return df(rows)


def twist_effect(inst):
    """Same instance with no twists, wind only, and wind + tidal fords: state-space size and optimal cost."""
    lut = inst.cost_lut()
    rows = []
    wcfg = {k: v for k, v in inst.config["twists"]["wind_drift"].items() if not k.startswith("_")}
    tide = inst.config["twists"]["third_twist"]["tidal_fords"]
    for label, twists in (("no twists", []), ("wind drift", [WindDrift(**wcfg)]),
                          ("wind + tidal fords", [WindDrift(**wcfg), TidalFords(**tide)])):
        W = World(inst.grid, lut, twists, inst.terrain_cost)
        P = DeliveryProblem(W, inst.start, inst.stops)
        states, edges = H.explore_state_space(P)
        r = S.ucs(P)
        drift = 0
        if twists:
            drift = sum(1 for s, s2, c in edges if abs(W.cell(s[0])[0] - W.cell(s2[0])[0])
                        + abs(W.cell(s[0])[1] - W.cell(s2[0])[1]) == 2)
        rows.append({"model": label, "clock period": W.period, "reachable states": len(states),
                     "transitions": len(edges), "drift transitions": drift,
                     "optimal cost (UCS)": r.cost, "steps": r.depth})
    return df(rows)


def reflex_demo(inst, stamp):
    P, _ = build_problem(inst)
    acts = []
    ok, cells, s = run_reflex(P, max_steps=60, actions_out=acts)
    # detect the loop: last 10 cells
    loop = cells[-6:]
    log(f"Simple reflex agent: goal reached = {ok}; stuck state {P.describe_state(s)}; last cells {loop}")
    H.attach(P, "trm")
    r = S.astar(P)
    n_show = 14                                   # enough actions to show two trips round the loop
    g0, g1 = route_geometry(P, acts[:n_show]), route_geometry(P, r.actions)
    assert g0["cells"] == cells[:len(g0["cells"])]
    a, b = cells[-1], cells[-2]
    fig, axes = panel_figure(3)
    draw_grid(axes[0], inst.grid, inst.start, inst.stops)
    axes[0].set_title(f"(a) instance {inst.instance_id}\n{len(inst.stops)} stops, start {inst.start}", fontsize=7.5, pad=3)
    axes[0].set_xlabel("column", fontsize=7, labelpad=1); axes[0].set_ylabel("row", fontsize=7, labelpad=1)
    axes[0].tick_params(labelsize=6.5)
    map_panel(axes[1], inst.grid, inst.start, inst.stops, g0, f"(b) simple reflex agent\nfirst {n_show} actions, never finishes", every=2)
    axes[1].annotate("loops here\nforever", xy=(5, 10.5), xytext=(1.6, 7.6), fontsize=6, ha="center", zorder=10,
                     bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="black", lw=0.6),
                     arrowprops=dict(arrowstyle="->", color="black", lw=0.7))
    map_panel(axes[2], inst.grid, inst.start, inst.stops, g1, f"(c) A*+TRM: cost {r.cost:g}\n{route_text(g1)}")
    panels_legend(fig, axes, inst.terrain_cost)
    save_fig(fig, "fig_map_reflex", stamp, panels=True)
    log(f"Reflex loop between {b} and {a}")
    return ok, loop


def instance_map(inst, stamp, wind=None):
    fig, ax = plt.subplots(figsize=(3.4, 3.9))
    draw_grid(ax, inst.grid, inst.start, inst.stops)
    from deliveryagent.viz import marker_handles
    terrain_legend(ax, inst.terrain_cost, loc="upper center", anchor=(0.5, -0.13), ncol=4, extra=marker_handles())
    ax.set_title(f"Instance {inst.instance_id}: {inst.n}x{inst.n}, start {inst.start}")
    save_fig(fig, "fig_instance_map", stamp)


def run(inst, stamp):
    log("\n=== Part A: modelling ===")
    instance_map(inst, stamp)
    save_table(cost_map_speed(inst), "tab_costmap_speed",
               "Cost-map construction: NumPy vectorised vs plain Python loop (median time)", stamp, ".3f")
    save_table(twist_effect(inst), "tab_twist_effect",
               "Effect of the transition twists (wind drift, tidal fords) on the state space and the optimal cost", stamp)
    return reflex_demo(inst, stamp)
