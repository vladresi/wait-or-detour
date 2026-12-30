# The direction factor of the paper

Values that eq. 6 takes over all 160,800 offsets between a node and the goal: 0.85.

500 random 30 x 30 maps, 25% obstacles, corner to corner, before nodes are removed.

| Search | Mean extra length over the shortest path | Longest extra | Mean expanded nodes |
|---|---|---|---|
| Shortest path (JPS, octile distance) | 0.0% | 0.0% | 135 |
| JPS, Manhattan distance (eq. 2) | 2.6% | 14.3% | 43 |
| JPS, Manhattan distance times 0.85 | 0.3% | 4.9% | 85 |
| JPS, eqs. 3 to 9 as printed | 0.3% | 4.9% | 84 |
| JPS, deviation from the search direction | 2.0% | 18.7% | 43 |
| A*, octile distance | -0.0% | 0.0% | 279 |
