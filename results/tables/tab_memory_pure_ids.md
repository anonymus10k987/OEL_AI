### Pure IDS (path memory only) vs A* on growing sub-problems

_Amna Siddiqui (503743) | Faiza Ilyas (506156) | M. Abdullah (505231)_

|   stops |   A* expanded |   A* peak nodes |   A* steps | IDS(no table) status   |   IDS expanded |   IDS peak nodes |   IDS steps |   IDS runtime ms |
|--------:|--------------:|----------------:|-----------:|:-----------------------|---------------:|-----------------:|------------:|-----------------:|
|       1 |             1 |               7 |          1 | ok                     |              1 |                1 |        1.00 |             0.02 |
|       2 |            39 |             173 |         10 | ok                     |          17949 |                9 |        9.00 |            37.01 |
|       3 |           735 |            1372 |         20 | node_budget            |        1500001 |               13 |      nan    |          2942.67 |
