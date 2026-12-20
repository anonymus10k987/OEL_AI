### Cost-map construction: NumPy vectorised vs plain Python loop (median time)

_Amna Siddiqui (503743) | Faiza Ilyas (506156) | M. Abdullah (505231)_

| grid      |   cells |   vectorised_ms |   loop_ms |   speed-up |
|:----------|--------:|----------------:|----------:|-----------:|
| 20x20     |     400 |           0.005 |     0.042 |      7.656 |
| 100x100   |   10000 |           0.033 |     0.982 |     30.119 |
| 400x400   |  160000 |           0.736 |    16.800 |     22.825 |
| 1000x1000 | 1000000 |           4.339 |   124.053 |     28.593 |
