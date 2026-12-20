### A* with each heuristic: our instance and mean ± 95% CI over 21 cities

_Amna Siddiqui (503743) | Faiza Ilyas (506156) | M. Abdullah (505231)_

| heuristic              |   ours: expanded |   ours: cost | 21 cities: expanded   | 21 cities: runtime ms   | 21 cities: memory KB   | 21 cities: cost   |
|:-----------------------|-----------------:|-------------:|:----------------------|:------------------------|:-----------------------|:------------------|
| B1: Manhattan-nearest  |             6618 |        94.75 | 17430 ± 4597          | 260.93 ± 67.35          | 12349 ± 2028           | 133.0 ± 33.5      |
| B2: Manhattan-farthest |             4876 |        94.75 | 14310 ± 4106          | 208.29 ± 49.49          | 10497 ± 1854           | 133.0 ± 33.5      |
| TRM (ours)             |             1237 |        94.75 | 3629 ± 1545           | 49.76 ± 16.69           | 4230 ± 1253            | 133.0 ± 33.5      |
