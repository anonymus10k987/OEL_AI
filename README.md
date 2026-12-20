# CS-370 OEL: Autonomous Delivery Agent

**Group:** Amna Siddiqui (503743) | Faiza Ilyas (506156) | M. Abdullah (505231)
**Instance:** `692e1f34` (20x20 grid, start (12,10), 3 stops, twists: fog + wind drift)

## Quick start

```bash
pip install -r requirements.txt
python run_all.py            # every table and figure of the report (~6 min)
python run_all.py --quick    # our instance only (~20 s), use this at the viva
python -m pytest -q          # correctness checks
```

Outputs: `results/tables/*.csv|*.md`, `results/figures/*.png|*.pdf`, `results/console_log.txt`.
Every output carries the member stamp from `oel_instance.stamp()`.

## Viva: changing one parameter

The instance is generated at run time from the CMS IDs in `config.json`; nothing is hard-coded.
Edit `config.json` or pass `--set` (value is JSON):

```bash
python run_all.py --quick --set 'overrides.delivery_stops=[[11,5],[13,10],[6,4]]'
python run_all.py --quick --set 'overrides.terrain_cost={"mud": 9}'
python run_all.py --quick --set 'overrides.start=[12,12]'
python run_all.py --quick --set 'twists.wind_drift.schedule=["N","N","W","W"]'
python run_all.py --quick --set twists.fog_partial_observability.radius=3
python run_all.py --quick --third tidal_fords
```

## Layout

| Path | What |
|---|---|
| `oel_instance.py` | instructor's generator (unmodified) |
| `config.json` | members, viva overrides, twist settings, experiment settings |
| `deliveryagent/instance.py` | loads the instance, vectorised vs loop cost map (Part A.1) |
| `deliveryagent/world.py` | grid world + delivery search problem (state = cell, delivered mask, time phase, twist slots) |
| `deliveryagent/search.py` | BFS, UCS, DLS, IDS, Greedy, A* (from scratch) |
| `deliveryagent/heuristics.py` | baselines, our TRM heuristic, inadmissible heuristic, admissibility/consistency checker |
| `deliveryagent/twists/` | plug-in twists: `wind.py`, `fog.py` (online replanning), `third_options.py` |
| `deliveryagent/api.py` | `plan(start, goals)` and `cost(a, b)` for the semester project |
| `deliveryagent/reflex.py` | simple reflex agent (Part A.4 failure demo) |
| `experiments/` | one module per report section, called by `run_all.py` |
| `report/` | IEEE report: `OEL_report_692e1f34.docx` and `.pdf`, built by `report/word/build.sh` from `main.tex` |
| `PROJECT_BRIEF.md` | full context, decisions, status, open questions |

No library search implementations are used. Only numpy, scipy (t-quantile), pandas, matplotlib.
