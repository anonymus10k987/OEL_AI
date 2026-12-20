### A* vs IDS under a memory cap on instance 692e1f34 (A* needs 1372 nodes)

_Amna Siddiqui (503743) | Faiza Ilyas (506156) | M. Abdullah (505231)_

| memory cap (nodes)   | A* status    |   A* cost |   A* expanded |   A* peak nodes | IDS status   |   IDS cost |   IDS expanded |   IDS peak nodes |   IDS runtime ms |
|:---------------------|:-------------|----------:|--------------:|----------------:|:-------------|-----------:|---------------:|-----------------:|-----------------:|
| 500                  | memory_limit |    nan    |           205 |             507 | node_budget  |     nan    |        1500001 |              451 |          3488.62 |
| 1000                 | memory_limit |    nan    |           483 |            1002 | node_budget  |     nan    |        1500001 |              954 |          3200.28 |
| 2000                 | ok           |     98.75 |           735 |            1372 | ok           |     118.75 |         114048 |             1955 |           236.23 |
| 5000                 | ok           |     98.75 |           735 |            1372 | ok           |     118.75 |          30789 |             3460 |            65.13 |
| 10000                | ok           |     98.75 |           735 |            1372 | ok           |     118.75 |          30789 |             3460 |            65.55 |
| 20000                | ok           |     98.75 |           735 |            1372 | ok           |     118.75 |          30789 |             3460 |            64.24 |
| none                 | ok           |     98.75 |           735 |            1372 | ok           |     118.75 |          30789 |             3460 |            64.14 |
