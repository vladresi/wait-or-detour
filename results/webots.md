# Webots

The same 30 routes and the same decision code as in the 2-D study, now with wheels, contact and friction. Carts are found by a lidar with 1 cm of noise.

| Blocking, latency | Method | Median time (s) | in 2-D | Route changes / km | in 2-D | Violations / km | in 2-D | Smallest gap (cm) |
|---|---|---|---|---|---|---|---|---|
| 2 s, 50 ms | JPS-DWA adaptive | 36.2 | 35.9 | 0 | 0 | 37 | 3 | 2.2 |
| 2 s, 50 ms | JPS-DWA replanning | 41.2 | 42.3 | 288 | 277 | 51 | 29 | 3.2 |
| 2 s, 50 ms | Proposed | 36.1 | 37.0 | 38 | 42 | 0 | 0 | 5.6 |
| 2 s, 250 ms | JPS-DWA adaptive | 36.6 | 36.3 | 0 | 0 | 84 | 81 | 1.5 |
| 2 s, 250 ms | JPS-DWA replanning | 40.5 | 41.0 | 318 | 300 | 79 | 56 | -0.0 |
| 2 s, 250 ms | Proposed | 38.2 | 37.8 | 38 | 38 | 0 | 10 | 6.0 |
| 15 s, 50 ms | JPS-DWA adaptive | 62.9 | 62.9 | 0 | 0 | 54 | 7 | 0.9 |
| 15 s, 50 ms | JPS-DWA replanning | 45.0 | 45.3 | 149 | 136 | 47 | 22 | 3.2 |
| 15 s, 50 ms | Proposed | 59.5 | 57.5 | 86 | 86 | 0 | 0 | 4.9 |
| 15 s, 250 ms | JPS-DWA adaptive | 62.9 | 62.6 | 0 | 0 | 91 | 74 | 1.0 |
| 15 s, 250 ms | JPS-DWA replanning | 45.8 | 46.6 | 146 | 137 | 71 | 60 | -0.0 |
| 15 s, 250 ms | Proposed | 61.2 | 54.5 | 96 | 90 | 0 | 11 | 6.0 |

360 of 360 trips arrived, 2 physical contacts. Trip time differs from the 2-D study by 0.4 s (median), 8.2 s (95th percentile), 31.8 s at most.
Lidar error of the cart position: 0.31 cm on average, 19.3 cm at worst.

## Hypotheses

Ratio = proposed / comparison, paired bootstrap over routes. p: Wilcoxon, Holm-adjusted over the four conditions.

| Comparison | Condition | Webots | 95% interval | p | 2-D |
|---|---|---|---|---|---|
| H2 median time vs JPS-DWA adaptive | 2 s, 50 ms | 1.00 | 0.95 to 1.06 | 1 | 1.03 |
| H2 median time vs JPS-DWA adaptive | 2 s, 250 ms | 1.04 | 1.01 to 1.12 | 0.0015 | 1.04 |
| H2 median time vs JPS-DWA adaptive | 15 s, 50 ms | 0.95 | 0.82 to 1.04 | 0.27 | 0.91 |
| H2 median time vs JPS-DWA adaptive | 15 s, 250 ms | 0.97 | 0.84 to 1.10 | 1 | 0.87 |
| H2 median time vs JPS-DWA adaptive | 2 s, both | 1.02 | 0.99 to 1.08 |  | 1.03 |
| H2 median time vs JPS-DWA adaptive | 15 s, both | 0.97 | 0.85 to 1.05 |  | 0.89 |
| H2 median time vs JPS-DWA adaptive | all | 1.06 | 0.99 to 1.14 |  | 1.04 |
| Median time vs JPS-DWA replanning | 2 s, 50 ms | 0.88 | 0.83 to 0.95 | 0.0044 | 0.87 |
| Median time vs JPS-DWA replanning | 2 s, 250 ms | 0.94 | 0.89 to 1.02 | 0.061 | 0.92 |
| Median time vs JPS-DWA replanning | 15 s, 50 ms | 1.32 | 1.14 to 1.49 | 3.3e-06 | 1.27 |
| Median time vs JPS-DWA replanning | 15 s, 250 ms | 1.34 | 1.15 to 1.48 | 1.1e-05 | 1.17 |
| Median time vs JPS-DWA replanning | 2 s, both | 0.91 | 0.87 to 0.99 |  | 0.90 |
| Median time vs JPS-DWA replanning | 15 s, both | 1.34 | 1.15 to 1.48 |  | 1.22 |
| Median time vs JPS-DWA replanning | all | 1.03 | 0.97 to 1.10 |  | 1.00 |
| Violations vs JPS-DWA adaptive | 2 s, 50 ms | 0.00 | 0.00 to 0.00 | 0.00091 | 0.00 |
| Violations vs JPS-DWA adaptive | 2 s, 250 ms | 0.00 | 0.00 to 0.00 | 0.0002 | 0.12 |
| Violations vs JPS-DWA adaptive | 15 s, 50 ms | 0.00 | 0.00 to 0.00 | 0.00032 | 0.00 |
| Violations vs JPS-DWA adaptive | 15 s, 250 ms | 0.00 | 0.00 to 0.00 | 0.0001 | 0.18 |
| Violations vs JPS-DWA adaptive | 2 s, both | 0.00 | 0.00 to 0.00 |  | 0.12 |
| Violations vs JPS-DWA adaptive | 15 s, both | 0.00 | 0.00 to 0.00 |  | 0.17 |
| Violations vs JPS-DWA adaptive | all | 0.00 | 0.00 to 0.00 |  | 0.14 |
| Violations vs JPS-DWA replanning | 2 s, 50 ms | 0.00 | 0.00 to 0.00 | 0.00026 | 0.00 |
| Violations vs JPS-DWA replanning | 2 s, 250 ms | 0.00 | 0.00 to 0.00 | 0.00016 | 0.14 |
| Violations vs JPS-DWA replanning | 15 s, 50 ms | 0.00 | 0.00 to 0.00 | 0.00026 | 0.00 |
| Violations vs JPS-DWA replanning | 15 s, 250 ms | 0.00 | 0.00 to 0.00 | 0.00014 | 0.15 |
| Violations vs JPS-DWA replanning | 2 s, both | 0.00 | 0.00 to 0.00 |  | 0.09 |
| Violations vs JPS-DWA replanning | 15 s, both | 0.00 | 0.00 to 0.00 |  | 0.11 |
| Violations vs JPS-DWA replanning | all | 0.00 | 0.00 to 0.00 |  | 0.10 |

## Braking from 0.35 m/s

The driving program slows the wheels by 0.8 m/s² and its safety check relies on that. Stopping distance at exactly 0.8 m/s²: 7.7 cm.

| Wheel friction | Load | Normal braking: distance (cm) | Mean deceleration (m/s²) | Wheels stopped at once: distance (cm) | Mean deceleration (m/s²) |
|---|---|---|---|---|---|
| 1.2 | none | 6.8 | 0.90 | 0.6 | 9.92 |
| 1.2 | 1 kg, 0 cm forward | 6.8 | 0.90 | 0.7 | 8.83 |
| 1.2 | 1 kg, 4 cm forward | 6.8 | 0.90 | 1.1 | 5.72 |
| 0.6 | none | 6.8 | 0.90 | 1.4 | 4.43 |
| 0.6 | 1 kg, 0 cm forward | 6.8 | 0.90 | 1.2 | 5.17 |
| 0.6 | 1 kg, 4 cm forward | 6.8 | 0.90 | 1.4 | 4.24 |
| 0.3 | none | 7.0 | 0.88 | 2.9 | 2.10 |
| 0.3 | 1 kg, 0 cm forward | 6.9 | 0.88 | 2.9 | 2.11 |
| 0.3 | 1 kg, 4 cm forward | 6.9 | 0.89 | 3.0 | 2.06 |
| 0.15 | none | 7.3 | 0.84 | 5.9 | 1.04 |
| 0.15 | 1 kg, 0 cm forward | 7.3 | 0.84 | 5.9 | 1.04 |
| 0.15 | 1 kg, 4 cm forward | 7.2 | 0.85 | 5.9 | 1.04 |
| 0.1 | none | 8.8 | 0.70 | 8.8 | 0.70 |
| 0.1 | 1 kg, 0 cm forward | 8.8 | 0.70 | 8.8 | 0.70 |
| 0.1 | 1 kg, 4 cm forward | 8.7 | 0.70 | 8.7 | 0.70 |
| 0.05 | none | 16.9 | 0.36 | 16.9 | 0.36 |
| 0.05 | 1 kg, 0 cm forward | 16.9 | 0.36 | 16.9 | 0.36 |
| 0.05 | 1 kg, 4 cm forward | 16.7 | 0.37 | 16.7 | 0.37 |
