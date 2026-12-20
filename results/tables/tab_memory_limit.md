### A* vs IDS under a memory cap on instance 692e1f34 (A* needs 2676 nodes)

_Amna Siddiqui (503743) | Faiza Ilyas (506156) | M. Abdullah (505231)_

| memory cap (nodes)   | A* status    |   A* cost |   A* expanded |   A* peak nodes | IDS status   |   IDS cost |   IDS expanded |   IDS peak nodes |   IDS runtime ms |
|:---------------------|:-------------|----------:|--------------:|----------------:|:-------------|-----------:|---------------:|-----------------:|-----------------:|
| 500                  | memory_limit |    nan    |           132 |             502 | node_budget  |     nan    |        1500001 |              448 |          4826.12 |
| 1000                 | memory_limit |    nan    |           348 |            1001 | node_budget  |     nan    |        1500001 |              950 |          3688.34 |
| 2000                 | memory_limit |    nan    |           860 |            2003 | node_budget  |     nan    |        1500001 |             1952 |          4365.15 |
| 5000                 | ok           |     94.75 |          1237 |            2676 | node_budget  |     nan    |        1500001 |             4956 |          3503.90 |
| 10000                | ok           |     94.75 |          1237 |            2676 | ok           |     116.75 |          43887 |             7460 |           168.03 |
| 20000                | ok           |     94.75 |          1237 |            2676 | ok           |     116.75 |          43887 |             7460 |           168.70 |
| none                 | ok           |     94.75 |          1237 |            2676 | ok           |     116.75 |          43887 |             7460 |           169.07 |
