# PROJECT BRIEF: CS-370 OEL (Autonomous Delivery Agent)

This file is the single source of context for anyone (human or AI agent) picking up the work.
Keep it updated. Last update: 2026-12-20.

## 1. People
| Name | CMS ID |
|---|---|
| Amna Siddiqui | 503743 |
| Faiza Ilyas | 506156 |
| M. Abdullah | 505231 |

Group of three (final). Stamp line used on every output:
`Amna Siddiqui (503743) | Faiza Ilyas (506156) | M. Abdullah (505231)`

## 2. Repositories
- OEL: https://github.com/anonymus10k987/OEL_AI (this repo, private).
- Semester project ("Smart City Delivery Control Tower"): separate repo, not created yet. It must import this
  repo's `deliveryagent.api.Planner` (`plan(start, goals)`, `cost(a, b)`).

## 3. Instance (from `python oel_instance.py 503743 506156 505231`)
- id `692e1f34`, grid 20x20, obstacle density 0.203
- terrain costs road 3, grass 4, mud 6, ford 7
- start (12,10); stops (11,5), (13,10), (6,3)
- twists: `fog_partial_observability`, `wind_drift`
- project extension (for later): adversary blocker, depth 3, slip 0.21; fleet 4, capacity 8, classes cold_chain + hazmat,
  33 parcels/day, stress 106, horizon 12, window 2, 1 charging bay, BN extra causes roadworks + public_event,
  lambda 1.09, disruptions: depot_outage@2, rival_swarm@3, vehicle_breakdown@7.
- Note: the OEL PDF says 4-6 stops but the generator gives 3 for our IDs. We follow the generator.

## 4. Requirements (OEL PDF, condensed)
- A: NumPy grid + vectorised cost map vs loop; PEAS with both twists; environment classification; agent type + why simple reflex fails.
- B: BFS, UCS, DLS, IDS, Greedy, A* from scratch; one search problem (position + delivered + twist state);
  own heuristic (proof of admissibility, consistency test, compare vs >= 2 baselines on nodes/runtime/memory/cost);
  inadmissible-heuristic case with gap; IDS vs A* under memory limit.
- C: one command (`python run_all.py`); instance + >= 20 seeded scenarios, mean +- 95% CI; routes of >= 2 algorithms; one ablation; report.
- Report: 4-6 pages IEEE. User's style rule: black and white, blue only where required (captions/footers).
- Viva: one live parameter change, rerun within ~5 min (`run_all.py --quick` takes ~20 s).
- Allowed libs: numpy, scipy, pandas, matplotlib (networkx for drawing only). No library search algorithms.

## 5. Design decisions
- **State** = (cell index, delivered bitmask, time phase = t mod lcm(twist periods), twist slots tuple). Goal: all delivered (no return to depot).
- **Wind drift** (our interpretation; generator gives no parameters): wind direction follows a repeating schedule
  (default E,E,S,S). Tailwind x0.75, headwind x1.5, crosswind x1.0. A crosswind move into exposed terrain
  (grass, ford) drifts one extra cell downwind if free; drift cell costs terrain x tailwind and also delivers.
  Changes transitions, costs and state (phase).
- **Fog**: agent sees radius 2 (Chebyshev); stop locations are known. Plans on a belief map (unknown = free,
  cost optimistic = cheapest terrain, or "expected"), replans when new cells touch its plan or an outcome differs.
- **Own heuristic TRM** (Terrain-aware Relaxed MST): min relaxed distance to an undelivered stop + MST over
  undelivered stops, relaxed distances by backward Dijkstra with cell cost x min wind factor. Proven admissible
  and consistent; verified with 0 violations over every reachable state of 21 cities.
- Baselines: Manhattan-nearest and Manhattan-farthest x cheapest cell cost. Inadmissible: sum of relaxed distances; WA* w=3.
- DLS limit = 2 x Manhattan nearest-neighbour tour length (chosen without solving). IDS uses a transposition table
  (smallest depth seen); for B.5 the table is capped to the memory limit, plus a pure path-only IDS run.
- Scenarios: 20, seeded by sha256(sorted CMS IDs|scenario|i), grid 20-24, 3-4 stops, same recipe/twists.
- Memory: tracemalloc peak KB (separate run) and peak nodes stored.
- Third twist: plug-in architecture (`deliveryagent/twists/base.py`); three candidates implemented, off by default.

## 6. Third twist candidates (needs group choice + instructor approval)
1. **Tidal fords** (recommended): ford cells flood during high-tide phases of a 6-step cycle; no move may enter a ford then. Shares the clock with the wind.
2. **Heavy van**: cost x (1 + 0.1(load-1)); wind can only drift the van when it carries <= 1 parcel.
3. **Priority deadline**: one stop must be delivered within 15 moves; state counts steps.
Switch on with `--third <name>` or `twists.third_twist.name` in config.json.

## 7. Status
| Part | Status |
|---|---|
| Code (env, twists, 6 algorithms, heuristics, API) | done, tests pass |
| Experiments + figures (run_all.py) | done |
| Third twist | waiting for group choice + approval |
| IEEE report | Word first, PDF exported from it: `report/OEL_report_692e1f34.docx` + `.pdf` (9 pages, single column, Word tables, VS Code-style screenshots of real code). Text source is `report/main.tex`; rebuild with `./report/word/build.sh` after `python run_all.py` (code_screenshot.py -> tex2blocks.py -> build_docx.js -> LibreOffice). Same pipeline as the project report. |
| Semester project | not started |

## 8. Key results (full run)
- Instance: UCS = A* optimal cost 98.75; A*+TRM expands 735 nodes vs 4309 UCS, 2812 B1, 2178 B2.
- 21 cities: A*+TRM 1478 +- 599 expanded vs UCS 7973 +- 1877; TRM h/h* = 0.69 vs 0.22/0.30 for baselines.
- Inadmissible sum heuristic: worse plan on 10/21 cities, worst gap 32.3% (S14).
- Wind raises the instance optimum from 72 to 98.75 and states from 2227 to 8912.
- Simple reflex agent loops forever between (10,5) and (11,5) (wall at (9,5)) after 2 deliveries.

## 9. Open questions
- Third twist choice (above).
- OEL asks for a 4-6 page IEEE report; the single-column Word version (user's request) is 9 pages. Raise with instructor if strict.
- Wind/fog parameter choices are ours; confirm with instructor if they expect specific values.
