### Faster but inadmissible heuristics: plan quality gap vs optimal A*

_Amna Siddiqui (503743) | Faiza Ilyas (506156) | M. Abdullah (505231)_

| method                          |   ours: cost |   ours: gap % |   ours: expanded | 21 cities: gap %    |   cities with worse plan | 21 cities: expanded   |
|:--------------------------------|-------------:|--------------:|-----------------:|:--------------------|-------------------------:|:----------------------|
| A* + TRM (admissible)           |        98.75 |          0.00 |              735 | 0.00 ± 0.00         |                        0 | 1478 ± 599            |
| A* + sum-relaxed (inadmissible) |        98.75 |          0.00 |              646 | 4.69 ± 4.08         |                       10 | 1771 ± 800            |
| WA* w=3 + TRM (inadmissible)    |       112.75 |         14.18 |               19 | 7.60 ± 3.03         |                       19 | 87 ± 55               |
| Greedy + TRM                    |       120.25 |         21.77 |               19 | 26.95 ± 7.44        |                       21 | 72 ± 33               |
