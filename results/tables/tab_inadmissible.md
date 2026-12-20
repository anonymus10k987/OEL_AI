### Faster but inadmissible heuristics: plan quality gap vs optimal A*

_Amna Siddiqui (503743) | Faiza Ilyas (506156) | M. Abdullah (505231)_

| method                          |   ours: cost |   ours: gap % |   ours: expanded | 21 cities: gap %    |   cities with worse plan | 21 cities: expanded   |
|:--------------------------------|-------------:|--------------:|-----------------:|:--------------------|-------------------------:|:----------------------|
| A* + TRM (admissible)           |        94.75 |          0.00 |             1237 | 0.00 ± 0.00         |                        0 | 3629 ± 1545           |
| A* + sum-relaxed (inadmissible) |        94.75 |          0.00 |             1014 | 5.10 ± 4.11         |                       11 | 5162 ± 2470           |
| WA* w=3 + TRM (inadmissible)    |        96.75 |          2.11 |               24 | 7.87 ± 2.92         |                       20 | 206 ± 183             |
| Greedy + TRM                    |       121.00 |         27.70 |               21 | 28.75 ± 7.33        |                       21 | 146 ± 92              |
