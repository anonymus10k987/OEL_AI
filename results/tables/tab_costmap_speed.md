### Cost-map construction: NumPy vectorised vs plain Python loop (median time)

_Amna Siddiqui (503743) | Faiza Ilyas (506156) | M. Abdullah (505231)_

| grid      |   cells |   vectorised_ms |   loop_ms |   speed-up |
|:----------|--------:|----------------:|----------:|-----------:|
| 20x20     |     400 |           0.005 |     0.042 |      7.706 |
| 100x100   |   10000 |           0.033 |     0.971 |     29.485 |
| 400x400   |  160000 |           0.736 |    17.260 |     23.440 |
| 1000x1000 | 1000000 |           6.255 |   125.745 |     20.104 |
