"""Reproduce every table and figure of the OEL report with one command.

    python run_all.py                      # everything (instance + 20 scenarios)
    python run_all.py --quick              # our instance only, written to results_quick/ (viva: ~20 s)
    python run_all.py --set overrides.start=[12,11]          # viva parameter change
    python run_all.py --set twists.wind_drift.schedule='["N","N","E","E"]'
    python run_all.py --third tidal_fords  # plug in a third twist

Outputs go to results/tables (CSV + Markdown) and results/figures (PNG + PDF);
the console log is saved to results/console_log.txt. Every output carries the
member stamp.
"""
import argparse
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

from deliveryagent.instance import load_config, load_instance  # noqa: E402
from deliveryagent.twists import build_twists  # noqa: E402
from experiments import exp_part_a, exp_search, exp_twists, latex_tables  # noqa: E402
from experiments.common import flush_log, log, set_output  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=None)
    ap.add_argument("--set", action="append", default=[], help="key.path=JSON value, e.g. overrides.start=[3,4]")
    ap.add_argument("--third", default=None, help="third twist name (tidal_fords | heavy_van | priority_deadline)")
    ap.add_argument("--quick", action="store_true", help="our instance only, no random scenarios")
    ap.add_argument("--scenarios", type=int, default=None)
    args = ap.parse_args()
    sets = list(args.set)
    if args.third:
        sets.append(f"twists.third_twist.name={json.dumps(args.third)}")
    cfg = load_config(args.config, sets)
    if args.quick:
        cfg["experiments"]["n_scenarios"] = 0
        set_output(os.path.join(ROOT, "results_quick"))   # keep the full results in results/ intact
    if args.scenarios is not None:
        cfg["experiments"]["n_scenarios"] = args.scenarios
    t0 = time.time()
    inst = load_instance(cfg)
    cfg["_instance_twists"] = inst.twists          # random scenarios use the same twists
    stamp = inst.stamp
    trans, fog = build_twists(inst)
    log(stamp)
    log(f"Instance {inst.instance_id}: {inst.n}x{inst.n}, start {inst.start}, stops {inst.stops}")
    log(f"Terrain costs {inst.terrain_cost}; twists {inst.twists}")
    for t in trans:
        log(f"  twist: {t.describe()}")
    if fog:
        log(f"  twist: {fog.describe()}")
    if cfg.get("overrides"):
        log(f"Overrides: { {k: v for k, v in cfg['overrides'].items() if not k.startswith('_')} }")
    exp_part_a.run(inst, stamp)
    exp_search.run(inst, cfg, stamp)
    exp_twists.run(inst, cfg, stamp)
    if not args.quick:
        latex_tables.run()                         # refresh the report's tables
    log(f"\nDone in {time.time() - t0:.1f} s")
    log(stamp)
    flush_log(stamp)


if __name__ == "__main__":
    main()
