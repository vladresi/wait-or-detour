# Results

30 paired routes per condition. Route changes and violations are totals per km driven.

## Blocking about 2 s, latency 50 ms

| Method | Arrived | Median time (s) | Mean time (s) | Route changes / km | Violations / km | Smallest gap (cm) |
|---|---|---|---|---|---|---|
| A*-DWA | 30/30 | 41.5 | 41.5 | 295 | 29 | 3.2 |
| JPS-DWA adaptive | 30/30 | 35.9 | 36.5 | 0 | 3 | 2.1 |
| Proposed | 30/30 | 37.0 | 37.5 | 42 | 0 | 4.9 |
| JPS-DWA replanning | 30/30 | 42.3 | 41.5 | 277 | 29 | 3.6 |
| no hysteresis | 30/30 | 37.7 | 37.6 | 113 | 0 | 5.7 |
| no duration estimate | 30/30 | 44.5 | 44.3 | 310 | 0 | 6.0 |
| fixed-horizon check | 30/30 | 35.6 | 36.3 | 38 | 42 | 2.5 |
| Timeout rule | 30/30 | 35.2 | 35.8 | 0 | 0 | 3.7 |
| Oracle | 30/30 | 35.2 | 35.8 | 0 | 0 | 4.5 |
| Proposed, right records | 30/30 | 35.9 | 36.3 | 3 | 0 | 4.9 |
| Proposed, wrong records | 30/30 | 43.0 | 42.6 | 251 | 0 | 5.7 |

Friedman over the three main methods: time p = 0.00068, route changes p = 2.9e-11.

## Blocking about 2 s, latency 250 ms

| Method | Arrived | Median time (s) | Mean time (s) | Route changes / km | Violations / km | Smallest gap (cm) |
|---|---|---|---|---|---|---|
| A*-DWA | 30/30 | 41.5 | 42.0 | 304 | 63 | 0.7 |
| JPS-DWA adaptive | 30/30 | 36.3 | 36.6 | 0 | 81 | 1.9 |
| Proposed | 30/30 | 37.8 | 38.8 | 38 | 10 | 3.5 |
| JPS-DWA replanning | 30/30 | 41.0 | 41.4 | 300 | 56 | 0.8 |
| no hysteresis | 30/30 | 37.9 | 38.3 | 117 | 6 | 3.3 |
| no duration estimate | 30/30 | 43.6 | 43.7 | 306 | 11 | 3.7 |
| fixed-horizon check | 30/30 | 36.3 | 36.3 | 39 | 81 | 0.9 |
| Timeout rule | 30/30 | 36.0 | 36.6 | 0 | 10 | 4.1 |
| Oracle | 30/30 | 35.6 | 36.5 | 0 | 10 | 3.9 |
| Proposed, right records | 30/30 | 37.0 | 37.9 | 3 | 7 | 3.7 |
| Proposed, wrong records | 30/30 | 42.4 | 42.8 | 259 | 11 | 3.5 |

Friedman over the three main methods: time p = 8.3e-06, route changes p = 3.4e-12.

## Blocking about 15 s, latency 50 ms

| Method | Arrived | Median time (s) | Mean time (s) | Route changes / km | Violations / km | Smallest gap (cm) |
|---|---|---|---|---|---|---|
| A*-DWA | 30/30 | 46.4 | 48.2 | 139 | 20 | 3.2 |
| JPS-DWA adaptive | 30/30 | 62.9 | 61.8 | 0 | 7 | 1.1 |
| Proposed | 30/30 | 57.5 | 58.8 | 86 | 0 | 4.2 |
| JPS-DWA replanning | 30/30 | 45.3 | 47.0 | 136 | 22 | 3.6 |
| no hysteresis | 30/30 | 61.6 | 58.2 | 125 | 0 | 5.7 |
| no duration estimate | 30/30 | 54.2 | 53.5 | 149 | 0 | 6.0 |
| fixed-horizon check | 30/30 | 52.8 | 54.8 | 83 | 28 | 0.5 |
| Timeout rule | 30/30 | 67.0 | 66.2 | 166 | 0 | 4.0 |
| Oracle | 30/30 | 50.7 | 52.3 | 133 | 0 | 4.1 |
| Proposed, right records | 30/30 | 54.5 | 54.2 | 133 | 0 | 3.7 |
| Proposed, wrong records | 30/30 | 63.7 | 63.2 | 89 | 0 | 3.9 |

Friedman over the three main methods: time p = 9.8e-05, route changes p = 5.8e-11.

## Blocking about 15 s, latency 250 ms

| Method | Arrived | Median time (s) | Mean time (s) | Route changes / km | Violations / km | Smallest gap (cm) |
|---|---|---|---|---|---|---|
| A*-DWA | 30/30 | 47.1 | 48.9 | 142 | 49 | 0.8 |
| JPS-DWA adaptive | 30/30 | 62.6 | 61.5 | 0 | 74 | 1.1 |
| Proposed | 30/30 | 54.5 | 58.2 | 90 | 11 | 3.7 |
| JPS-DWA replanning | 30/30 | 46.6 | 47.9 | 137 | 60 | 0.8 |
| no hysteresis | 30/30 | 54.2 | 56.5 | 131 | 13 | 3.3 |
| no duration estimate | 30/30 | 49.5 | 50.5 | 136 | 9 | 3.9 |
| fixed-horizon check | 30/30 | 52.0 | 54.2 | 67 | 81 | 0.9 |
| Timeout rule | 30/30 | 65.3 | 65.2 | 177 | 8 | 4.0 |
| Oracle | 30/30 | 49.2 | 50.5 | 119 | 12 | 3.7 |
| Proposed, right records | 30/30 | 50.6 | 52.9 | 119 | 10 | 3.7 |
| Proposed, wrong records | 30/30 | 59.2 | 62.2 | 81 | 6 | 3.7 |

Friedman over the three main methods: time p = 3.4e-05, route changes p = 2.3e-11.

## Hypotheses of the report

Ratio = proposed / comparison, 95% interval from a paired bootstrap over routes. p: Wilcoxon, Holm-adjusted over the four conditions.

| Hypothesis | Condition | Ratio | 95% interval | p |
|---|---|---|---|---|
| H1 route changes vs no hysteresis (target 0.50) | 2 s, 50 ms | 0.36 | 0.21 to 0.54 | 0.0038 |
| H1 route changes vs no hysteresis (target 0.50) | 2 s, 250 ms | 0.32 | 0.18 to 0.52 | 0.0038 |
| H1 route changes vs no hysteresis (target 0.50) | 15 s, 50 ms | 0.67 | 0.49 to 0.94 | 0.034 |
| H1 route changes vs no hysteresis (target 0.50) | 15 s, 250 ms | 0.67 | 0.57 to 0.79 | 0.0038 |
| H1 route changes vs no hysteresis (target 0.50) | 2 s, both | 0.34 | 0.20 to 0.52 |  |
| H1 route changes vs no hysteresis (target 0.50) | 15 s, both | 0.67 | 0.56 to 0.80 |  |
| H1 route changes vs no hysteresis (target 0.50) | all | 0.53 | 0.43 to 0.65 |  |
| H1 route changes vs JPS-DWA replanning (target 0.50) | 2 s, 50 ms | 0.12 | 0.06 to 0.20 | 1.3e-05 |
| H1 route changes vs JPS-DWA replanning (target 0.50) | 2 s, 250 ms | 0.11 | 0.06 to 0.17 | 1.3e-05 |
| H1 route changes vs JPS-DWA replanning (target 0.50) | 15 s, 50 ms | 0.51 | 0.37 to 0.68 | 0.00099 |
| H1 route changes vs JPS-DWA replanning (target 0.50) | 15 s, 250 ms | 0.53 | 0.39 to 0.71 | 0.00099 |
| H1 route changes vs JPS-DWA replanning (target 0.50) | 2 s, both | 0.12 | 0.06 to 0.18 |  |
| H1 route changes vs JPS-DWA replanning (target 0.50) | 15 s, both | 0.52 | 0.39 to 0.68 |  |
| H1 route changes vs JPS-DWA replanning (target 0.50) | all | 0.26 | 0.19 to 0.35 |  |
| H2 median time vs JPS-DWA adaptive (target 0.85) | 2 s, 50 ms | 1.03 | 0.97 to 1.07 | 0.4 |
| H2 median time vs JPS-DWA adaptive (target 0.85) | 2 s, 250 ms | 1.04 | 1.01 to 1.10 | 0.00039 |
| H2 median time vs JPS-DWA adaptive (target 0.85) | 15 s, 50 ms | 0.91 | 0.81 to 1.01 | 0.4 |
| H2 median time vs JPS-DWA adaptive (target 0.85) | 15 s, 250 ms | 0.87 | 0.78 to 1.03 | 0.4 |
| H2 median time vs JPS-DWA adaptive (target 0.85) | 2 s, both | 1.03 | 1.00 to 1.08 |  |
| H2 median time vs JPS-DWA adaptive (target 0.85) | 15 s, both | 0.89 | 0.79 to 1.01 |  |
| H2 median time vs JPS-DWA adaptive (target 0.85) | all | 1.04 | 0.98 to 1.12 |  |
| H2 median time vs JPS-DWA replanning | 2 s, 50 ms | 0.87 | 0.82 to 0.95 | 0.0052 |
| H2 median time vs JPS-DWA replanning | 2 s, 250 ms | 0.92 | 0.87 to 0.99 | 0.013 |
| H2 median time vs JPS-DWA replanning | 15 s, 50 ms | 1.27 | 1.14 to 1.43 | 0.0001 |
| H2 median time vs JPS-DWA replanning | 15 s, 250 ms | 1.17 | 1.08 to 1.40 | 2.8e-05 |
| H2 median time vs JPS-DWA replanning | 2 s, both | 0.90 | 0.85 to 0.96 |  |
| H2 median time vs JPS-DWA replanning | 15 s, both | 1.22 | 1.11 to 1.40 |  |
| H2 median time vs JPS-DWA replanning | all | 1.00 | 0.96 to 1.07 |  |
| H2 median time vs no duration estimate | 2 s, 50 ms | 0.83 | 0.79 to 0.88 | 1.5e-08 |
| H2 median time vs no duration estimate | 2 s, 250 ms | 0.87 | 0.81 to 0.92 | 7.7e-06 |
| H2 median time vs no duration estimate | 15 s, 50 ms | 1.06 | 0.99 to 1.21 | 0.0016 |
| H2 median time vs no duration estimate | 15 s, 250 ms | 1.10 | 1.02 to 1.31 | 0.00088 |
| H2 median time vs no duration estimate | 2 s, both | 0.84 | 0.81 to 0.90 |  |
| H2 median time vs no duration estimate | 15 s, both | 1.11 | 1.00 to 1.26 |  |
| H2 median time vs no duration estimate | all | 0.93 | 0.90 to 0.97 |  |
| H3 violations vs fixed-horizon check (target 0.20) | 2 s, 50 ms | 0.00 | 0.00 to 0.00 | 0.0035 |
| H3 violations vs fixed-horizon check (target 0.20) | 2 s, 250 ms | 0.12 | 0.00 to 0.25 | 0.00082 |
| H3 violations vs fixed-horizon check (target 0.20) | 15 s, 50 ms | 0.00 | 0.00 to 0.00 | 0.0083 |
| H3 violations vs fixed-horizon check (target 0.20) | 15 s, 250 ms | 0.14 | 0.03 to 0.29 | 0.00074 |
| H3 violations vs fixed-horizon check (target 0.20) | 2 s, both | 0.08 | 0.00 to 0.17 |  |
| H3 violations vs fixed-horizon check (target 0.20) | 15 s, both | 0.11 | 0.02 to 0.21 |  |
| H3 violations vs fixed-horizon check (target 0.20) | all | 0.09 | 0.02 to 0.19 |  |
| H3 violations vs JPS-DWA adaptive (target 0.20) | 2 s, 50 ms | 0.00 | 0.00 to 0.00 | 0.32 |
| H3 violations vs JPS-DWA adaptive (target 0.20) | 2 s, 250 ms | 0.12 | 0.00 to 0.26 | 0.00025 |
| H3 violations vs JPS-DWA adaptive (target 0.20) | 15 s, 50 ms | 0.00 | 0.00 to 0.00 | 0.31 |
| H3 violations vs JPS-DWA adaptive (target 0.20) | 15 s, 250 ms | 0.18 | 0.04 to 0.35 | 0.00037 |
| H3 violations vs JPS-DWA adaptive (target 0.20) | 2 s, both | 0.12 | 0.00 to 0.25 |  |
| H3 violations vs JPS-DWA adaptive (target 0.20) | 15 s, both | 0.17 | 0.04 to 0.35 |  |
| H3 violations vs JPS-DWA adaptive (target 0.20) | all | 0.14 | 0.03 to 0.29 |  |
| H3 violations vs JPS-DWA replanning | 2 s, 50 ms | 0.00 | 0.00 to 0.00 | 0.0046 |
| H3 violations vs JPS-DWA replanning | 2 s, 250 ms | 0.14 | 0.00 to 0.29 | 0.00086 |
| H3 violations vs JPS-DWA replanning | 15 s, 50 ms | 0.00 | 0.00 to 0.00 | 0.0046 |
| H3 violations vs JPS-DWA replanning | 15 s, 250 ms | 0.15 | 0.04 to 0.28 | 0.00038 |
| H3 violations vs JPS-DWA replanning | 2 s, both | 0.09 | 0.00 to 0.20 |  |
| H3 violations vs JPS-DWA replanning | 15 s, both | 0.11 | 0.02 to 0.21 |  |
| H3 violations vs JPS-DWA replanning | all | 0.10 | 0.02 to 0.21 |  |
| Time vs timeout rule | 2 s, 50 ms | 1.05 | 1.00 to 1.09 | 0.00092 |
| Time vs timeout rule | 2 s, 250 ms | 1.05 | 1.01 to 1.10 | 0.0001 |
| Time vs timeout rule | 15 s, 50 ms | 0.86 | 0.80 to 0.94 | 1.1e-05 |
| Time vs timeout rule | 15 s, 250 ms | 0.83 | 0.78 to 0.94 | 0.0001 |
| Time vs timeout rule | 2 s, both | 1.04 | 1.02 to 1.09 |  |
| Time vs timeout rule | 15 s, both | 0.84 | 0.79 to 0.93 |  |
| Time vs timeout rule | all | 1.00 | 0.95 to 1.06 |  |
| Time: braking check vs fixed-horizon check | 2 s, 50 ms | 1.04 | 0.99 to 1.09 | 0.0059 |
| Time: braking check vs fixed-horizon check | 2 s, 250 ms | 1.04 | 1.01 to 1.11 | 1.9e-05 |
| Time: braking check vs fixed-horizon check | 15 s, 50 ms | 1.09 | 1.00 to 1.19 | 0.0015 |
| Time: braking check vs fixed-horizon check | 15 s, 250 ms | 1.05 | 0.92 to 1.20 | 0.0015 |
| Time: braking check vs fixed-horizon check | 2 s, both | 1.03 | 1.02 to 1.08 |  |
| Time: braking check vs fixed-horizon check | 15 s, both | 1.06 | 0.97 to 1.18 |  |
| Time: braking check vs fixed-horizon check | all | 1.05 | 1.02 to 1.11 |  |
| H2 with records from the right site, vs JPS-DWA adaptive | 2 s, 50 ms | 1.00 | 0.97 to 1.04 | 0.11 |
| H2 with records from the right site, vs JPS-DWA adaptive | 2 s, 250 ms | 1.02 | 1.00 to 1.06 | 0.016 |
| H2 with records from the right site, vs JPS-DWA adaptive | 15 s, 50 ms | 0.87 | 0.75 to 0.95 | 0.016 |
| H2 with records from the right site, vs JPS-DWA adaptive | 15 s, 250 ms | 0.81 | 0.73 to 0.95 | 0.01 |
| H2 with records from the right site, vs JPS-DWA replanning | 2 s, 50 ms | 0.85 | 0.81 to 0.90 | 0.00054 |
| H2 with records from the right site, vs JPS-DWA replanning | 2 s, 250 ms | 0.90 | 0.86 to 0.95 | 0.0027 |
| H2 with records from the right site, vs JPS-DWA replanning | 15 s, 50 ms | 1.20 | 1.06 to 1.32 | 0.00054 |
| H2 with records from the right site, vs JPS-DWA replanning | 15 s, 250 ms | 1.08 | 1.00 to 1.32 | 0.0027 |
| H2 with records from the right site, vs no duration estimate | 2 s, 50 ms | 0.81 | 0.77 to 0.85 | 6.9e-06 |
| H2 with records from the right site, vs no duration estimate | 2 s, 250 ms | 0.85 | 0.80 to 0.89 | 7.7e-06 |
| H2 with records from the right site, vs no duration estimate | 15 s, 50 ms | 1.00 | 1.00 to 1.07 | 0.36 |
| H2 with records from the right site, vs no duration estimate | 15 s, 250 ms | 1.02 | 1.00 to 1.15 | 0.36 |

## Mean time when both kinds of blockage are equally common

| Method | Mean time (s) |
|---|---|
| A*-DWA | 45.1 |
| JPS-DWA adaptive | 49.1 |
| Proposed | 48.3 |
| JPS-DWA replanning | 44.5 |
| no hysteresis | 47.7 |
| no duration estimate | 48.0 |
| fixed-horizon check | 45.4 |
| Timeout rule | 51.0 |
| Oracle | 43.8 |
| Proposed, right records | 45.3 |
| Proposed, wrong records | 52.7 |

## Search effort

Expanded nodes per trip, all conditions: A*-DWA 22134, JPS-DWA replanning 4892, JPS-DWA adaptive 33.

## How old may a sighting be?

Robot at 0.35 m/s, braking at 0.8 m/s², cart approaching head-on at up to 0.3 m/s, 5 cm left at the end.

| Free distance to the cart (m) | Oldest usable sighting (s) |
|---|---|
| 0.2 | none, slow down first |
| 0.3 | 0.01 |
| 0.4 | 0.17 |
| 0.5 | 0.32 |
| 0.75 | 0.71 |
| 1 | 1.09 |
| 1.5 | 1.86 |
