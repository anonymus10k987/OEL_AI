### A* vs IDS under a memory cap on instance 692e1f34 (A* needs 1372 nodes)

_Amna Siddiqui (503743) | Faiza Ilyas (506156) | M. Abdullah (505231)_

| memory cap (nodes)   | A* status    |   A* cost |   A* expanded |   A* peak nodes | IDS status   |   IDS cost |   IDS expanded |   IDS peak nodes |   IDS runtime ms |
|:---------------------|:-------------|----------:|--------------:|----------------:|:-------------|-----------:|---------------:|-----------------:|-----------------:|
| 500                  | memory_limit |    nan    |           205 |             507 | node_budget  |     nan    |        1500001 |              451 |          3492.93 |
| 1000                 | memory_limit |    nan    |           483 |            1002 | node_budget  |     nan    |        1500001 |              954 |          3379.17 |
| 2000                 | ok           |     98.75 |           735 |            1372 | ok           |     118.75 |         114048 |             1955 |           243.44 |
| 5000                 | ok           |     98.75 |           735 |            1372 | ok           |     118.75 |          30789 |             3460 |            66.79 |
| 10000                | ok           |     98.75 |           735 |            1372 | ok           |     118.75 |          30789 |             3460 |            67.08 |
| 20000                | ok           |     98.75 |           735 |            1372 | ok           |     118.75 |          30789 |             3460 |            67.00 |
| none                 | ok           |     98.75 |           735 |            1372 | ok           |     118.75 |          30789 |             3460 |            67.83 |
