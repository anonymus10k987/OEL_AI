### Ablation of TRM: remove one component at a time (A*, mean ± 95% CI over 21 cities)

_Amna Siddiqui (503743) | Faiza Ilyas (506156) | M. Abdullah (505231)_

| heuristic                  |   ours: expanded |   ours: cost | 21 cities: expanded   | 21 cities: runtime ms   | 21 cities: memory KB   | 21 cities: cost   |
|:---------------------------|-----------------:|-------------:|:----------------------|:------------------------|:-----------------------|:------------------|
| TRM full                   |              735 |        98.75 | 1478 ± 599            | 12.34 ± 4.46            | 1443 ± 418             | 134.0 ± 33.6      |
| TRM - MST term             |             2161 |        98.75 | 4873 ± 1445           | 35.30 ± 9.15            | 3268 ± 664             | 134.0 ± 33.6      |
| TRM - terrain/obstacle map |             1584 |        98.75 | 4094 ± 1207           | 41.21 ± 10.95           | 2884 ± 568             | 134.0 ± 33.6      |
| neither (B1)               |             2812 |        98.75 | 6206 ± 1588           | 55.98 ± 13.01           | 3794 ± 629             | 134.0 ± 33.6      |
