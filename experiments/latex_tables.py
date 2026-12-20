"""Turn the result CSVs into LaTeX table bodies for report/ (called by run_all.py),
so the report numbers always match the latest run."""
import os

import pandas as pd

from .common import ROOT, TAB

OUT = os.path.join(ROOT, "report", "generated")
NICE = {"manhattan_nearest": "B1: Manhattan-nearest", "manhattan_farthest": "B2: Manhattan-farthest",
        "trm": "TRM (ours)", "trm_no_mst": "TRM without MST", "trm_manhattan": "TRM with Manhattan distances",
        "sum_relaxed": "sum-relaxed (inadmissible)", "memory_limit": "out of memory", "node_budget": "budget hit",
        "ok": "solved", "tidal_fords": "tidal fords", "heavy_van": "heavy van", "priority_deadline": "priority deadline"}


def _esc(x):
    s = str(x)
    for a, b in (("\\", "\\textbackslash{}"), ("&", "\\&"), ("%", "\\%"), ("_", "\\_"), ("#", "\\#"),
                 ("±", "$\\pm$"), ("*", "$^*$"), ("->", "$\\to$")):
        s = s.replace(a, b)
    return s


def _num(x, d):
    if isinstance(x, float):
        if x != x:
            return "--"
        return f"{x:.{d}f}"
    return _esc(x)


def write(name, cols=None, rename=None, digits=1, filt=None):
    path = os.path.join(TAB, f"{name}.csv")
    if not os.path.exists(path):
        return
    df = pd.read_csv(path, comment="#")
    if filt is not None:
        df = filt(df)
    df = df.replace(NICE)
    if cols:
        df = df[cols]
    if rename:
        df = df.rename(columns=rename)
    lines = [" & ".join(f"\\textbf{{{_esc(c)}}}" for c in df.columns) + " \\\\ \\midrule"]
    for _, r in df.iterrows():
        lines.append(" & ".join(_num(v, digits) for v in r.values) + " \\\\")
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, f"{name}.tex"), "w") as f:
        f.write("\n".join(lines) + "\n")


def run():
    write("tab_costmap_speed", ["grid", "vectorised_ms", "loop_ms", "speed-up"],
          {"vectorised_ms": "NumPy (ms)", "loop_ms": "loop (ms)", "speed-up": "speed-up"}, 3)
    write("tab_twist_effect", ["model", "clock period", "reachable states", "drift transitions", "optimal cost (UCS)", "steps"],
          {"clock period": "period", "reachable states": "states", "drift transitions": "drift edges",
           "optimal cost (UCS)": "opt. cost"}, 2)
    write("tab_algorithms_instance", ["algorithm", "cost", "steps", "expanded", "peak nodes stored", "peak memory KB", "runtime ms"],
          {"peak nodes stored": "peak nodes", "peak memory KB": "mem KB", "runtime ms": "ms"}, 1)
    write("tab_algorithms_ci", ["algorithm", "path cost", "gap vs UCS %", "nodes expanded", "runtime ms", "peak memory KB"],
          {"gap vs UCS %": "gap %", "nodes expanded": "expanded", "peak memory KB": "mem KB"})
    write("tab_heuristic_checks_all", None,
          {"admissibility violations (21 cities)": "adm. viol.", "consistency violations (21 cities)": "cons. viol.",
           "mean h/h* ± CI": "mean h/h*"})
    write("tab_heuristics", ["heuristic", "ours: expanded", "21 cities: expanded", "21 cities: runtime ms", "21 cities: memory KB"],
          {"ours: expanded": "ours exp.", "21 cities: expanded": "expanded", "21 cities: runtime ms": "ms",
           "21 cities: memory KB": "mem KB"}, 0)
    write("tab_ablation", ["heuristic", "ours: expanded", "21 cities: expanded", "21 cities: runtime ms"],
          {"ours: expanded": "ours exp.", "21 cities: expanded": "expanded (21)", "21 cities: runtime ms": "ms (21)"}, 0)
    write("tab_inadmissible", ["method", "ours: cost", "ours: gap %", "21 cities: gap % ", "cities with worse plan", "21 cities: expanded"],
          {"ours: cost": "ours cost", "ours: gap %": "ours gap %", "21 cities: gap % ": "gap % (21)",
           "cities with worse plan": "worse", "21 cities: expanded": "expanded (21)"}, 2)
    write("tab_memory_limit", ["memory cap (nodes)", "A* status", "A* expanded", "IDS status", "IDS cost", "IDS expanded", "IDS runtime ms"],
          {"memory cap (nodes)": "cap", "A* status": "A* result", "A* expanded": "A* exp.",
           "IDS status": "IDS result", "IDS expanded": "IDS exp.", "IDS runtime ms": "IDS ms"}, 1)
    write("tab_fog_ci", ["unknown cost", "radius", "price of fog %", "replans", "expanded"],
          {"unknown cost": "unknown", "price of fog %": "extra cost %"},
          filt=lambda d: d[d.radius.isin([1, 2, 3, 5])])
    write("tab_third_twist_options", ["third twist", "clock period", "reachable states", "optimal cost", "steps", "expanded"],
          {"clock period": "period", "reachable states": "states", "optimal cost": "opt. cost"}, 2)
