### A* with each heuristic: our instance and mean ± 95% CI over 21 cities

_Amna Siddiqui (503743) | Faiza Ilyas (506156) | M. Abdullah (505231)_

| heuristic              |   ours: expanded |   ours: cost | 21 cities: expanded   | 21 cities: runtime ms   | 21 cities: memory KB   | 21 cities: cost   |
|:-----------------------|-----------------:|-------------:|:----------------------|:------------------------|:-----------------------|:------------------|
| B1: Manhattan-nearest  |             2812 |        98.75 | 6206 ± 1588           | 56.12 ± 12.93           | 3794 ± 629             | 134.0 ± 33.6      |
| B2: Manhattan-farthest |             2178 |        98.75 | 5137 ± 1410           | 47.86 ± 11.80           | 3375 ± 607             | 134.0 ± 33.6      |
| TRM (ours)             |              735 |        98.75 | 1478 ± 599            | 13.01 ± 4.69            | 1443 ± 418             | 134.0 ± 33.6      |
