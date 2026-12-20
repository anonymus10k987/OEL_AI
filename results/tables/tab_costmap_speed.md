### Cost-map construction: NumPy vectorised vs plain Python loop (median time)

_Amna Siddiqui (503743) | Faiza Ilyas (506156) | M. Abdullah (505231)_

| grid      |   cells |   vectorised_ms |   loop_ms |   speed-up |
|:----------|--------:|----------------:|----------:|-----------:|
| 20x20     |     400 |           0.006 |     0.043 |      7.172 |
| 100x100   |   10000 |           0.034 |     0.975 |     28.958 |
| 400x400   |  160000 |           0.760 |    17.363 |     22.860 |
| 1000x1000 | 1000000 |           6.419 |   126.309 |     19.677 |
