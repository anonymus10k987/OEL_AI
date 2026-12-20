### Ablation of TRM: remove one component at a time (A*, mean ± 95% CI over 21 cities)

_Amna Siddiqui (503743) | Faiza Ilyas (506156) | M. Abdullah (505231)_

| heuristic                  |   ours: expanded |   ours: cost | 21 cities: expanded   | 21 cities: runtime ms   | 21 cities: memory KB   | 21 cities: cost   |
|:---------------------------|-----------------:|-------------:|:----------------------|:------------------------|:-----------------------|:------------------|
| TRM full                   |             1237 |        94.75 | 3629 ± 1545           | 52.72 ± 23.44           | 4230 ± 1253            | 133.0 ± 33.5      |
| TRM - MST term             |             5001 |        94.75 | 13564 ± 4108          | 172.61 ± 58.59          | 10474 ± 2128           | 133.0 ± 33.5      |
| TRM - terrain/obstacle map |             3154 |        94.75 | 11222 ± 3481          | 176.99 ± 47.01          | 9190 ± 1823            | 133.0 ± 33.5      |
| neither (B1)               |             6618 |        94.75 | 17430 ± 4597          | 243.37 ± 59.18          | 12349 ± 2028           | 133.0 ± 33.5      |
