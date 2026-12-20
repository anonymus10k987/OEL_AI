### A* vs IDS under a memory cap on instance 692e1f34 (A* needs 1372 nodes)

_Amna Siddiqui (503743) | Faiza Ilyas (506156) | M. Abdullah (505231)_

| memory cap (nodes)   | A* status    |   A* cost |   A* expanded |   A* peak nodes | IDS status   |   IDS cost |   IDS expanded |   IDS peak nodes |   IDS runtime ms |
|:---------------------|:-------------|----------:|--------------:|----------------:|:-------------|-----------:|---------------:|-----------------:|-----------------:|
| 500                  | memory_limit |    nan    |           205 |             507 | node_budget  |     nan    |        1500001 |              451 |          3449.36 |
| 1000                 | memory_limit |    nan    |           483 |            1002 | node_budget  |     nan    |        1500001 |              954 |          3360.92 |
| 2000                 | ok           |     98.75 |           735 |            1372 | ok           |     118.75 |         114048 |             1955 |           233.94 |
| 5000                 | ok           |     98.75 |           735 |            1372 | ok           |     118.75 |          30789 |             3460 |            61.64 |
| 10000                | ok           |     98.75 |           735 |            1372 | ok           |     118.75 |          30789 |             3460 |            63.80 |
| 20000                | ok           |     98.75 |           735 |            1372 | ok           |     118.75 |          30789 |             3460 |            63.90 |
| none                 | ok           |     98.75 |           735 |            1372 | ok           |     118.75 |          30789 |             3460 |            63.65 |
