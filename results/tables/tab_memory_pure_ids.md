### Pure IDS (path memory only) vs A* on growing sub-problems

_Amna Siddiqui (503743) | Faiza Ilyas (506156) | M. Abdullah (505231)_

|   stops |   A* expanded |   A* peak nodes |   A* steps | IDS(no table) status   |   IDS expanded |   IDS peak nodes |   IDS steps |   IDS runtime ms |
|--------:|--------------:|----------------:|-----------:|:-----------------------|---------------:|-----------------:|------------:|-----------------:|
|       1 |             2 |              16 |          1 | ok                     |              1 |                1 |        1.00 |             0.02 |
|       2 |            42 |             218 |         10 | ok                     |         117611 |                9 |        9.00 |           393.77 |
|       3 |          1237 |            2676 |         22 | node_budget            |        1500001 |               11 |      nan    |          4082.05 |
