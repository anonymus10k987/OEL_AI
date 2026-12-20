# Autonomous Delivery Agent — CS-370 Artificial Intelligence, Open Ended Lab

| Member | CMS ID |
|---|---|
| Amna Siddiqui | 503743 |
| Faiza Ilyas | 506156 |
| M. Abdullah | 505231 |

**Instance `692e1f34`** (generated from our CMS IDs by `oel_instance.py`): 20×20 grid, obstacle density 0.203,
terrain costs road 3 / grass 4 / mud 6 / ford 7, start (12, 10), stops (11, 5), (13, 10), (6, 3),
assigned twists **wind drift** and **fog (partial observability)**.

A delivery agent must visit every stop at minimum cost. We formulate this as one search problem
(state = position, delivered set, wind phase), implement BFS, UCS, DLS, IDS, Greedy best-first and A\* from
scratch, and design our own heuristic, **TRM** (Terrain-aware Relaxed MST), which is proven admissible and
consistent and checked on every reachable state of 21 cities.

## Deliverables

| Deliverable | Where |
|---|---|
| Source code | `deliveryagent/` (model, twists, search, heuristics), `experiments/` (report experiments) |
| One command for all results | `python run_all.py` |
| Requirements | `requirements.txt` |
| Tests | `tests/` (`python -m pytest -q`) |
| Report (IEEE) | `report/OEL_report_692e1f34.pdf` (Word source: `report/OEL_report_692e1f34.docx`) |
| Generated tables and figures | `results/tables/`, `results/figures/`, console log in `results/console_log.txt` |

## Setup and running

```bash
pip install -r requirements.txt
python run_all.py            # every table and figure in the report (about 6 minutes)
python run_all.py --quick    # our instance only, written to results_quick/ (under a minute: about 48 s measured)
python -m pytest -q          # correctness checks
```

Every console line, table and figure carries the member stamp from `oel_instance.stamp()`.

## Changing a parameter (viva)

The instance is generated at run time from the CMS IDs in `config.json`; nothing is hard-coded.
Change a value in `config.json` or pass `--set key.path=<JSON>`, then rerun:

```bash
python run_all.py --quick --set 'overrides.delivery_stops=[[11,5],[13,10],[6,4]]'
python run_all.py --quick --set 'overrides.terrain_cost={"mud": 9}'
python run_all.py --quick --set 'overrides.start=[12,12]'
python run_all.py --quick --set 'overrides.blocked=[[11,6]]'
python run_all.py --quick --set 'twists.wind_drift.schedule=["N","N","W","W"]'
python run_all.py --quick --set twists.fog_partial_observability.radius=3
```

## Twists

- **Wind drift.** The wind follows a repeating schedule (default E, E, S, S). Tailwind ×0.75, headwind ×1.5,
  crosswind ×1.0. A crosswind move onto grass or ford is pushed one more cell downwind if that cell is free.
- **Fog.** The agent sees terrain within radius 2, plans on a belief map (unseen cells assumed free) and
  replans when new cells change its plan.
- **Tidal fords (our third twist, approved by the instructor).** Ford cells flood on a 6-step tide cycle
  (high tide in phases 3, 4, 5). A move into a ford at high tide is forbidden, and the van may wait one step
  in place. It is on by default (`deliveryagent/twists/tidal.py`); `python run_all.py --no-third` switches it off.

## Code layout

| Path | Contents |
|---|---|
| `oel_instance.py` | instructor's instance generator (unmodified) |
| `config.json` | members, viva overrides, twist settings, experiment settings |
| `deliveryagent/instance.py` | loads the instance; vectorised vs. loop cost map |
| `deliveryagent/world.py` | grid world and delivery search problem |
| `deliveryagent/search.py` | BFS, UCS, DLS, IDS, Greedy, A\* |
| `deliveryagent/heuristics.py` | baselines, TRM, inadmissible heuristic, admissibility/consistency checker |
| `deliveryagent/twists/` | wind drift, fog (online replanning), tidal fords |
| `deliveryagent/reflex.py` | simple reflex agent (why it fails) |
| `deliveryagent/api.py` | `plan(start, goals)` and `cost(a, b)`, reused by the semester project |
| `experiments/` | one module per report section, called by `run_all.py` |
| `report/` | the report, its LaTeX text source, the code screenshots and the Word build (`report/word/build.sh`) |

## Libraries

numpy, scipy (t-quantile for confidence intervals), pandas, matplotlib. No library search implementations are used.
