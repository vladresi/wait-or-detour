# Results

30 paired routes per condition. Route changes and violations are totals per km driven.

## Blocking about 2 s, latency 50 ms

| Method | Arrived | Median time (s) | Mean time (s) | Route changes / km | Violations / km | Smallest gap (cm) |
|---|---|---|---|---|---|---|
| A*-DWA | 30/30 | 41.5 | 41.4 | 293 | 29 | 3.2 |
| JPS-DWA adaptive | 30/30 | 35.7 | 36.2 | 0 | 3 | 2.1 |
| Proposed | 30/30 | 37.0 | 37.3 | 38 | 0 | 4.9 |
| JPS-DWA replanning | 30/30 | 42.0 | 41.7 | 286 | 29 | 3.6 |
| no hysteresis | 30/30 | 37.8 | 37.8 | 110 | 0 | 6.0 |
| no duration estimate | 30/30 | 44.6 | 44.4 | 311 | 0 | 6.0 |
| fixed-horizon check | 30/30 | 35.1 | 36.2 | 45 | 42 | 2.5 |
| Timeout rule | 30/30 | 35.2 | 35.8 | 0 | 0 | 3.7 |
| Oracle | 30/30 | 35.2 | 35.8 | 0 | 0 | 4.5 |
| Proposed, right records | 30/30 | 35.8 | 36.4 | 3 | 0 | 4.9 |
| Proposed, wrong records | 30/30 | 42.7 | 42.5 | 246 | 0 | 5.7 |

Friedman over the three main methods: time p = 0.00029, route changes p = 1.3e-12.

## Blocking about 2 s, latency 250 ms

| Method | Arrived | Median time (s) | Mean time (s) | Route changes / km | Violations / km | Smallest gap (cm) |
|---|---|---|---|---|---|---|
| A*-DWA | 30/30 | 41.5 | 41.6 | 304 | 62 | 0.4 |
| JPS-DWA adaptive | 30/30 | 36.0 | 36.4 | 0 | 81 | 1.9 |
| Proposed | 30/30 | 38.2 | 38.7 | 38 | 10 | 3.6 |
| JPS-DWA replanning | 30/30 | 41.4 | 41.7 | 306 | 58 | 0.4 |
| no hysteresis | 30/30 | 38.7 | 38.7 | 119 | 6 | 3.2 |
| no duration estimate | 30/30 | 43.8 | 43.8 | 305 | 11 | 3.7 |
| fixed-horizon check | 30/30 | 36.3 | 36.3 | 39 | 80 | 0.9 |
| Timeout rule | 30/30 | 36.0 | 36.6 | 0 | 10 | 4.1 |
| Oracle | 30/30 | 35.6 | 36.6 | 0 | 10 | 3.9 |
| Proposed, right records | 30/30 | 36.8 | 37.7 | 3 | 7 | 3.8 |
| Proposed, wrong records | 30/30 | 42.7 | 42.7 | 249 | 11 | 3.5 |

Friedman over the three main methods: time p = 4e-06, route changes p = 8.7e-12.

## Blocking about 15 s, latency 50 ms

| Method | Arrived | Median time (s) | Mean time (s) | Route changes / km | Violations / km | Smallest gap (cm) |
|---|---|---|---|---|---|---|
| A*-DWA | 30/30 | 45.0 | 48.4 | 144 | 22 | 3.2 |
| JPS-DWA adaptive | 30/30 | 62.7 | 61.5 | 0 | 7 | 1.1 |
| Proposed | 30/30 | 58.9 | 58.8 | 83 | 0 | 4.2 |
| JPS-DWA replanning | 30/30 | 45.5 | 47.4 | 137 | 24 | 3.6 |
| no hysteresis | 30/30 | 59.5 | 57.1 | 121 | 0 | 5.6 |
| no duration estimate | 30/30 | 54.2 | 53.8 | 151 | 0 | 6.0 |
| fixed-horizon check | 30/30 | 55.5 | 56.4 | 79 | 28 | 0.5 |
| Timeout rule | 30/30 | 67.0 | 66.6 | 163 | 0 | 4.0 |
| Oracle | 30/30 | 51.1 | 52.3 | 127 | 0 | 4.1 |
| Proposed, right records | 30/30 | 54.7 | 54.5 | 132 | 0 | 3.6 |
| Proposed, wrong records | 30/30 | 63.8 | 63.1 | 82 | 0 | 3.7 |

Friedman over the three main methods: time p = 4.4e-05, route changes p = 2.8e-11.

## Blocking about 15 s, latency 250 ms

| Method | Arrived | Median time (s) | Mean time (s) | Route changes / km | Violations / km | Smallest gap (cm) |
|---|---|---|---|---|---|---|
| A*-DWA | 30/30 | 46.5 | 47.8 | 141 | 51 | 0.6 |
| JPS-DWA adaptive | 30/30 | 62.4 | 61.2 | 0 | 74 | 1.1 |
| Proposed | 30/30 | 54.3 | 57.8 | 86 | 8 | 3.9 |
| JPS-DWA replanning | 30/30 | 46.1 | 47.9 | 141 | 62 | 0.4 |
| no hysteresis | 30/30 | 55.1 | 56.0 | 136 | 8 | 3.3 |
| no duration estimate | 30/30 | 50.0 | 50.6 | 136 | 9 | 3.9 |
| fixed-horizon check | 30/30 | 52.8 | 55.0 | 64 | 79 | 0.5 |
| Timeout rule | 30/30 | 65.3 | 65.4 | 177 | 8 | 4.0 |
| Oracle | 30/30 | 49.2 | 50.6 | 113 | 12 | 3.7 |
| Proposed, right records | 30/30 | 50.5 | 52.7 | 111 | 10 | 3.9 |
| Proposed, wrong records | 30/30 | 59.2 | 62.1 | 78 | 3 | 4.1 |

Friedman over the three main methods: time p = 4.9e-06, route changes p = 3.6e-11.

## Hypotheses of the report

Ratio = proposed / comparison, 95% interval from a paired bootstrap over routes. p: Wilcoxon, Holm-adjusted over the four conditions.

| Hypothesis | Condition | Ratio | 95% interval | p |
|---|---|---|---|---|
| H1 route changes vs no hysteresis (target 0.50) | 2 s, 50 ms | 0.34 | 0.20 to 0.52 | 0.0032 |
| H1 route changes vs no hysteresis (target 0.50) | 2 s, 250 ms | 0.32 | 0.18 to 0.50 | 0.0027 |
| H1 route changes vs no hysteresis (target 0.50) | 15 s, 50 ms | 0.68 | 0.50 to 0.87 | 0.017 |
| H1 route changes vs no hysteresis (target 0.50) | 15 s, 250 ms | 0.61 | 0.47 to 0.75 | 0.0032 |
| H1 route changes vs no hysteresis (target 0.50) | 2 s, both | 0.33 | 0.20 to 0.49 |  |
| H1 route changes vs no hysteresis (target 0.50) | 15 s, both | 0.64 | 0.51 to 0.77 |  |
| H1 route changes vs no hysteresis (target 0.50) | all | 0.51 | 0.41 to 0.62 |  |
| H1 route changes vs JPS-DWA replanning (target 0.50) | 2 s, 50 ms | 0.11 | 0.06 to 0.17 | 1.1e-05 |
| H1 route changes vs JPS-DWA replanning (target 0.50) | 2 s, 250 ms | 0.10 | 0.06 to 0.17 | 1.1e-05 |
| H1 route changes vs JPS-DWA replanning (target 0.50) | 15 s, 50 ms | 0.48 | 0.35 to 0.64 | 0.00045 |
| H1 route changes vs JPS-DWA replanning (target 0.50) | 15 s, 250 ms | 0.48 | 0.35 to 0.65 | 0.00045 |
| H1 route changes vs JPS-DWA replanning (target 0.50) | 2 s, both | 0.11 | 0.06 to 0.17 |  |
| H1 route changes vs JPS-DWA replanning (target 0.50) | 15 s, both | 0.48 | 0.36 to 0.63 |  |
| H1 route changes vs JPS-DWA replanning (target 0.50) | all | 0.24 | 0.17 to 0.32 |  |
| H2 median time vs JPS-DWA adaptive (target 0.85) | 2 s, 50 ms | 1.04 | 0.98 to 1.07 | 0.3 |
| H2 median time vs JPS-DWA adaptive (target 0.85) | 2 s, 250 ms | 1.06 | 1.02 to 1.10 | 0.00023 |
| H2 median time vs JPS-DWA adaptive (target 0.85) | 15 s, 50 ms | 0.94 | 0.84 to 1.02 | 0.34 |
| H2 median time vs JPS-DWA adaptive (target 0.85) | 15 s, 250 ms | 0.87 | 0.78 to 1.00 | 0.34 |
| H2 median time vs JPS-DWA adaptive (target 0.85) | 2 s, both | 1.04 | 1.01 to 1.07 |  |
| H2 median time vs JPS-DWA adaptive (target 0.85) | 15 s, both | 0.89 | 0.81 to 1.00 |  |
| H2 median time vs JPS-DWA adaptive (target 0.85) | all | 1.05 | 0.98 to 1.12 |  |
| H2 median time vs JPS-DWA replanning | 2 s, 50 ms | 0.88 | 0.82 to 0.93 | 0.00048 |
| H2 median time vs JPS-DWA replanning | 2 s, 250 ms | 0.92 | 0.86 to 0.97 | 0.0076 |
| H2 median time vs JPS-DWA replanning | 15 s, 50 ms | 1.29 | 1.15 to 1.43 | 9.4e-06 |
| H2 median time vs JPS-DWA replanning | 15 s, 250 ms | 1.18 | 1.07 to 1.37 | 0.00015 |
| H2 median time vs JPS-DWA replanning | 2 s, both | 0.90 | 0.86 to 0.95 |  |
| H2 median time vs JPS-DWA replanning | 15 s, both | 1.22 | 1.11 to 1.39 |  |
| H2 median time vs JPS-DWA replanning | all | 1.00 | 0.95 to 1.06 |  |
| H2 median time vs no duration estimate | 2 s, 50 ms | 0.83 | 0.78 to 0.88 | 7.7e-06 |
| H2 median time vs no duration estimate | 2 s, 250 ms | 0.87 | 0.81 to 0.92 | 7.7e-06 |
| H2 median time vs no duration estimate | 15 s, 50 ms | 1.09 | 1.00 to 1.21 | 0.0066 |
| H2 median time vs no duration estimate | 15 s, 250 ms | 1.08 | 1.02 to 1.26 | 0.001 |
| H2 median time vs no duration estimate | 2 s, both | 0.84 | 0.80 to 0.89 |  |
| H2 median time vs no duration estimate | 15 s, both | 1.11 | 1.01 to 1.24 |  |
| H2 median time vs no duration estimate | all | 0.92 | 0.89 to 0.96 |  |
| H3 violations vs fixed-horizon check (target 0.20) | 2 s, 50 ms | 0.00 | 0.00 to 0.00 | 0.0035 |
| H3 violations vs fixed-horizon check (target 0.20) | 2 s, 250 ms | 0.12 | 0.00 to 0.25 | 0.00082 |
| H3 violations vs fixed-horizon check (target 0.20) | 15 s, 50 ms | 0.00 | 0.00 to 0.00 | 0.0039 |
| H3 violations vs fixed-horizon check (target 0.20) | 15 s, 250 ms | 0.11 | 0.00 to 0.25 | 0.00074 |
| H3 violations vs fixed-horizon check (target 0.20) | 2 s, both | 0.08 | 0.00 to 0.17 |  |
| H3 violations vs fixed-horizon check (target 0.20) | 15 s, both | 0.08 | 0.00 to 0.18 |  |
| H3 violations vs fixed-horizon check (target 0.20) | all | 0.08 | 0.01 to 0.17 |  |
| H3 violations vs JPS-DWA adaptive (target 0.20) | 2 s, 50 ms | 0.00 | 0.00 to 0.00 | 0.32 |
| H3 violations vs JPS-DWA adaptive (target 0.20) | 2 s, 250 ms | 0.12 | 0.00 to 0.26 | 0.00025 |
| H3 violations vs JPS-DWA adaptive (target 0.20) | 15 s, 50 ms | 0.00 | 0.00 to 0.00 | 0.31 |
| H3 violations vs JPS-DWA adaptive (target 0.20) | 15 s, 250 ms | 0.14 | 0.00 to 0.32 | 0.00046 |
| H3 violations vs JPS-DWA adaptive (target 0.20) | 2 s, both | 0.12 | 0.00 to 0.25 |  |
| H3 violations vs JPS-DWA adaptive (target 0.20) | 15 s, both | 0.12 | 0.00 to 0.30 |  |
| H3 violations vs JPS-DWA adaptive (target 0.20) | all | 0.12 | 0.02 to 0.26 |  |
| H3 violations vs JPS-DWA replanning | 2 s, 50 ms | 0.00 | 0.00 to 0.00 | 0.0046 |
| H3 violations vs JPS-DWA replanning | 2 s, 250 ms | 0.14 | 0.00 to 0.28 | 0.00052 |
| H3 violations vs JPS-DWA replanning | 15 s, 50 ms | 0.00 | 0.00 to 0.00 | 0.0046 |
| H3 violations vs JPS-DWA replanning | 15 s, 250 ms | 0.11 | 0.00 to 0.23 | 0.00027 |
| H3 violations vs JPS-DWA replanning | 2 s, both | 0.09 | 0.00 to 0.19 |  |
| H3 violations vs JPS-DWA replanning | 15 s, both | 0.08 | 0.00 to 0.17 |  |
| H3 violations vs JPS-DWA replanning | all | 0.08 | 0.01 to 0.17 |  |
| Time vs timeout rule | 2 s, 50 ms | 1.05 | 1.00 to 1.08 | 0.00033 |
| Time vs timeout rule | 2 s, 250 ms | 1.06 | 1.01 to 1.10 | 6.9e-05 |
| Time vs timeout rule | 15 s, 50 ms | 0.88 | 0.81 to 0.94 | 4e-06 |
| Time vs timeout rule | 15 s, 250 ms | 0.83 | 0.77 to 0.92 | 7e-06 |
| Time vs timeout rule | 2 s, both | 1.04 | 1.02 to 1.07 |  |
| Time vs timeout rule | 15 s, both | 0.85 | 0.79 to 0.93 |  |
| Time vs timeout rule | all | 1.00 | 0.95 to 1.04 |  |
| Time: braking check vs fixed-horizon check | 2 s, 50 ms | 1.05 | 1.01 to 1.08 | 0.0022 |
| Time: braking check vs fixed-horizon check | 2 s, 250 ms | 1.05 | 1.01 to 1.10 | 2.5e-07 |
| Time: braking check vs fixed-horizon check | 15 s, 50 ms | 1.06 | 0.97 to 1.15 | 0.024 |
| Time: braking check vs fixed-horizon check | 15 s, 250 ms | 1.03 | 0.91 to 1.14 | 0.024 |
| Time: braking check vs fixed-horizon check | 2 s, both | 1.04 | 1.02 to 1.08 |  |
| Time: braking check vs fixed-horizon check | 15 s, both | 1.05 | 0.94 to 1.13 |  |
| Time: braking check vs fixed-horizon check | all | 1.06 | 1.01 to 1.11 |  |
| H2 with records from the right site, vs JPS-DWA adaptive | 2 s, 50 ms | 1.00 | 0.97 to 1.04 | 0.54 |
| H2 with records from the right site, vs JPS-DWA adaptive | 2 s, 250 ms | 1.02 | 0.99 to 1.06 | 0.01 |
| H2 with records from the right site, vs JPS-DWA adaptive | 15 s, 50 ms | 0.87 | 0.77 to 0.96 | 0.027 |
| H2 with records from the right site, vs JPS-DWA adaptive | 15 s, 250 ms | 0.81 | 0.72 to 0.95 | 0.01 |
| H2 with records from the right site, vs JPS-DWA replanning | 2 s, 50 ms | 0.85 | 0.82 to 0.90 | 3.7e-05 |
| H2 with records from the right site, vs JPS-DWA replanning | 2 s, 250 ms | 0.89 | 0.84 to 0.93 | 0.0019 |
| H2 with records from the right site, vs JPS-DWA replanning | 15 s, 50 ms | 1.20 | 1.07 to 1.33 | 0.00041 |
| H2 with records from the right site, vs JPS-DWA replanning | 15 s, 250 ms | 1.09 | 1.00 to 1.32 | 0.002 |
| H2 with records from the right site, vs no duration estimate | 2 s, 50 ms | 0.80 | 0.76 to 0.85 | 7.5e-09 |
| H2 with records from the right site, vs no duration estimate | 2 s, 250 ms | 0.84 | 0.80 to 0.88 | 7.7e-06 |
| H2 with records from the right site, vs no duration estimate | 15 s, 50 ms | 1.01 | 1.00 to 1.10 | 0.53 |
| H2 with records from the right site, vs no duration estimate | 15 s, 250 ms | 1.01 | 0.97 to 1.16 | 0.53 |

## Mean time when both kinds of blockage are equally common

| Method | Mean time (s) |
|---|---|
| A*-DWA | 44.8 |
| JPS-DWA adaptive | 48.8 |
| Proposed | 48.1 |
| JPS-DWA replanning | 44.7 |
| no hysteresis | 47.4 |
| no duration estimate | 48.2 |
| fixed-horizon check | 46.0 |
| Timeout rule | 51.1 |
| Oracle | 43.8 |
| Proposed, right records | 45.3 |
| Proposed, wrong records | 52.6 |

## Search effort

Expanded nodes per trip, all conditions: A*-DWA 22059, JPS-DWA replanning 4902, JPS-DWA adaptive 33.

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
