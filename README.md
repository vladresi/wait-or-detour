# Should a robot wait at a blocked aisle or take another route?

**It depends on how well it knows the place.** Compared with the published method, which never leaves its first route, estimating how long the aisle will stay blocked costs about 3% with short blockages. With long ones it saves 13% to 19%, but only if the robot's records come from the same site. Checking the whole braking path cuts close passes by 91%, and costs about 5% in time.

![Two methods on the same route, short blockages](results/trip_2s.gif)

Black: robot. Orange: carts that come out of a niche, block the aisle and go back. Shown four times faster.

The question comes from a research report that builds on C. Gao et al., *Improved JPS and DWA path planning algorithm for mobile robots*, Mechatronics 118, 103540, [doi:10.1016/j.mechatronics.2026.103540](https://doi.org/10.1016/j.mechatronics.2026.103540). "JPS-DWA adaptive" is that method, written from the equations in the paper. The authors share no code or data, so this is not their program.

## Results

A simulated 6.5 × 9 m warehouse, 30 random routes, blockages of about 2 s or 15 s, sensor delay of 50 or 250 ms. Every method drives the same routes: 1,320 trips, all of which reached the goal without a collision.

| Hypothesis in the report | Found | Verdict |
|---|---|---|
| H1. Hysteresis halves the route changes | −66% with short blockages, −33% with long ones | only for short blockages |
| H2. Estimating the blocking time cuts the median trip time by 15% compared with JPS-DWA | +3% with short blockages, −11% with long ones (95% interval: −21% to +1%, not significant) | not confirmed |
| H3. Checking the braking path cuts violations of the minimum distance by 80% | −91% (95% interval: 81% to 98%) | confirmed |

![Trip times](results/time.png)

**The published method always waits.** It plans one global route and never plans again; the local controller only steers around obstacles. In an aisle too narrow to pass, that means waiting: nearly ideal for 2 s, 63 s instead of 46 s per trip for 15 s.

**Planning again at once is the opposite extreme.** "JPS-DWA replanning" always takes the route that is free now. It is the fastest method with long blockages and among the slowest with short ones. Against it, the proposed robot is 10% faster and 22% slower.

**Why the proposed robot gains so little.** Two separate reasons:

1. *Caution.* It stops for a cart that is just coming out. The replanning robot slips past it, sometimes with less than 1 cm to spare. Even a robot that knows the exact blocking time ("Oracle") is slower than that.
2. *Doubt.* Its records mix short and long blockages, so it first waits to find out which kind this is. With records from the same site it equals the published method on short blockages (+0% to +2%) and beats it on long ones (−13% and −19%).

Records from the wrong site remove the gain. The method is only as good as its records.

**Old sightings are what break the published method.** With 50 ms of delay it comes too close 3 to 7 times per km, with 250 ms 74 to 81 times (on wheels, below, 50 ms is already too much). Its speed limit (eq. 20) treats the cart as standing still and the sighting as fresh.

**A rule without statistics is a serious rival.** "Wait as long as the detour would cost, then leave" is about 4% faster than the proposed method with short blockages and about 19% slower with long ones.

**How old may a sighting of the cart be?** At 0.35 m/s, with the cart approaching head-on at 0.3 m/s: 0.32 s when 0.5 m is free, 1.09 s when 1 m is free. Under about 0.3 m the robot has to slow down first.

All tables, tests and intervals: [results/summary.md](results/summary.md).

## On wheels, in Webots

![Both methods in Webots, long blockages](results/webots_15s.gif)

The same 30 routes and the same decision code, now with motors, friction and contact, and with carts found by a simulated lidar (1 cm noise). The robot is the MitCad model from [grover-pathfinding](https://github.com/vladresi/grover-pathfinding). 360 trips, three methods:

- **All arrived.** Trip times differ from the 2-D study by 0.4 s (median). Single trips differ by up to 32 s, when a cart gives way in one simulation and blocks the aisle in the other.
- **The proposed robot never came too close.** The published method did so 37 to 91 times per km, already with 50 ms of delay. The replanning robot touched a cart twice, both times on the same route.
- **The gain in time shrinks.** Against the published method: +2% with short blockages, −3% with long ones (95% interval: −15% to +5%). H2 fails here too. Only the mixed records were used here, so the gain with records from the same site is a 2-D result.
- **The assumed braking holds.** The robot really slows down by at least 0.8 m/s² with a wheel friction coefficient of 0.15 or more, with or without a 1 kg load, centred or 4 cm forward. At 0.1 it manages only 0.70 m/s², and the safety check would promise too much.

Tables: [results/webots.md](results/webots.md).

Full report as a Word file: [English](docs/Wait-or-detour-report.docx), [Romanian](docs/Documentatie-asteapta-sau-ocoleste.docx).

## A note on the paper's equations

Equation 6 gives a direction factor from 0.85 to 1.20, depending on the angle between the direction to the goal and the nearest of 16 reference directions (eq. 5). Those directions lie π/8 apart, so that angle is never more than π/16, and **the factor is always 0.85**. As printed, the "directional guidance" is the Manhattan distance scaled down by up to 15%.

That still helps, for another reason: the Manhattan distance overestimates diagonal moves, and scaling it down corrects part of this. On 500 random 30 × 30 maps, paths were on average 2.6% longer than the shortest with the plain Manhattan distance and 0.3% longer with the paper's formula, for about twice as many expanded nodes. With the ordinary octile distance the excess is zero. The authors' code may differ from the printed equation. Measuring the angle from the search direction, which the text suggests, gave 2.0% here. Details: [results/heuristics.md](results/heuristics.md).

This does not affect the results above.

## How it works

- **Published method.** Search, node removal, weights and speed limits follow eqs. 2 to 32 and Table 1. It slows down near the goal, as the speed plots of the paper show.
- **Other routes.** A* or Jump Point Search on a 25 cm grid, then shortened wherever the full footprint fits. Both find equally long grid paths. JPS expands about a quarter of the nodes.
- **Waiting time.** A Kaplan-Meier estimate from 200 past blockages, a quarter of them not watched to the end.
- **Decision.** Backward induction: at every moment, keep waiting or leave. A route change is charged 1 s and must win three times in a row.
- **Driving.** Dynamic window approach. The braking check rejects any command after which the robot could not stop before the area the cart can reach by then.

## Limitations

- Simulation only, no physical robot. Cart speed, blocking times, masses and friction are assumptions, not measurements.
- The paper does not say how its three scores are scaled, how many path nodes the curvature uses, or how far ahead a command is checked. I chose these. Other choices moved the medians by at most 1.5 s.
- Speed limits, robot size and steering target are the same for all methods and are not the paper's: 0.35 m/s here, about 0.48 m/s there.
- In Webots the robot expects each cart in front of its own niche.
- The robot is round and knows its own position exactly. The report also asks for loads that stick out, which I did not model.
- Carts start when the robot comes near, so every route meets about three. Real aisles are quieter.
- The robot thinks about the cart it sees, not about others it may meet on the detour. The oracle has the same blind spot, so it is not a true lower bound.
- The unfinished records are cut at random. The report also asks what happens when the robot's own decisions cut them, which I did not test.

## Run it

Needs [uv](https://docs.astral.sh/uv/), and ffmpeg for the animation.

```
uv sync
uv run pytest
uv run python experiments/run.py        # about 90 s on 14 cores; --quick for a short trial
uv run python experiments/analyze.py
uv run python experiments/animate.py
uv run python experiments/heuristics.py  # the note on the equations
```

With [Webots](https://cyberbotics.com) R2025a:

```
uv run python webots/run.py brake       # 10 s
uv run python webots/run.py trips --seeds 30   # about 10 minutes, six windows at a time
uv run python webots/run.py film
uv run python webots/compare.py
```

## Pe scurt, în română

Un robot găsește culoarul blocat de un cărucior: așteaptă sau ocolește? Metoda din articol nu își schimbă niciodată traseul, deci așteaptă mereu. Față de ea, estimarea duratei blocajului pierde circa 3% la blocaje scurte și câștigă 13–19% la cele lungi, dar numai cu istoric din același loc. Verificarea întregului drum de frânare reduce cu 91% trecerile prea apropiate. În Webots, cu roți, frecare și lidar, robotul propus nu a trecut niciodată prea aproape, dar câștigul de timp aproape dispare. În plus, factorul de direcție din ecuația 6 a articolului iese mereu 0,85, deci nu ține cont de direcție.

## License

MIT
