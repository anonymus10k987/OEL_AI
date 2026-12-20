### Heuristic checks on every reachable state/edge of instance 692e1f34

_Amna Siddiqui (503743) | Faiza Ilyas (506156) | M. Abdullah (505231)_

| heuristic          |   states |   edges |   admissibility violations |   consistency violations |   mean h/h* |
|:-------------------|---------:|--------:|---------------------------:|-------------------------:|------------:|
| manhattan_nearest  |    26724 |  103212 |                          0 |                        0 |       0.310 |
| manhattan_farthest |    26724 |  103212 |                          0 |                        0 |       0.390 |
| trm                |    26724 |  103212 |                          0 |                        0 |       0.657 |
| trm_no_mst         |    26724 |  103212 |                          0 |                        0 |       0.453 |
| trm_manhattan      |    26724 |  103212 |                          0 |                        0 |       0.453 |
| sum_relaxed        |    26724 |  103212 |                       3203 |                    10605 |       0.760 |
