# Should a robot wait at a blocked aisle or take another route?

**It depends on how well it knows the place.** Estimating how long the aisle will stay blocked saves about 10% of the trip time when blockages are short, and loses about 20% when they are long. Checking the whole braking path cuts close passes by 92%, and costs about 6% in time.

![Two methods on the same route, short blockages](results/trip_2s.gif)

Black: robot. Orange: carts that come out of a niche, block the aisle and go back. Shown four times faster.

The question comes from a research report that builds on C. Gao et al., *Improved JPS and DWA path planning algorithm for mobile robots*, Mechatronics 118, 103540, [doi:10.1016/j.mechatronics.2026.103540](https://doi.org/10.1016/j.mechatronics.2026.103540). That article is not open access and **I have not read its full text**. The "JPS-DWA adaptive" method here is my reconstruction from a short description, so these results say nothing about the article's own numbers.

## Results

A simulated 6.5 × 9 m warehouse, 30 random routes, blockages of about 2 s or 15 s, sensor delay of 50 or 250 ms. Every method drives the same routes: 1,200 trips, all of which reached the goal without a collision.

| Hypothesis in the report | Found | Verdict |
|---|---|---|
| H1. Hysteresis halves the route changes | −67% with short blockages, −36% with long ones | only for short blockages |
| H2. Estimating the blocking time cuts the median trip time by 15% compared with JPS-DWA | −10% with short blockages, **+22%** with long ones | not confirmed |
| H3. Checking the braking path cuts violations of the minimum distance by 80% | −92% (95% interval: 84% to 99%) | confirmed |

![Trip times](results/time.png)

**Why H2 fails with long blockages.** Two separate reasons:

1. *Caution.* The proposed robot stops for a cart that is just coming out. JPS-DWA slips past it, sometimes with less than 1 cm to spare. Even a robot that knows the exact blocking time ("Oracle") is slower than JPS-DWA here.
2. *Doubt.* The robot's records mix short and long blockages, so it first waits to find out which kind this is. With records from the same site, it matches a robot that always takes the detour and brakes just as carefully (ratio 1.01), and with short blockages it gains 11% to 15% over JPS-DWA.

Records from the wrong site remove the gain. The method is only as good as its records.

**A rule without statistics is a serious rival.** "Wait as long as the detour would cost, then leave" is about 4% faster than the proposed method with short blockages and about 18% slower with long ones.

**How old may a sighting of the cart be?** At 0.35 m/s, with the cart approaching head-on at 0.3 m/s: 0.32 s when 0.5 m is free, 1.09 s when 1 m is free. Under about 0.3 m the robot has to slow down first.

All tables, tests and intervals: [results/summary.md](results/summary.md).

## How it works

- **Routes.** A* or Jump Point Search on a 25 cm grid, then shortened wherever the full footprint fits. Both find equally long grid paths. JPS expands about a quarter of the nodes.
- **Waiting time.** A Kaplan-Meier estimate from 200 past blockages, a quarter of them not watched to the end.
- **Decision.** Backward induction: at every moment, keep waiting or leave. A route change is charged 1 s and must win three times in a row.
- **Driving.** Dynamic window approach. The braking check rejects any command after which the robot could not stop before the area the cart can reach by then.

## Limitations

- Simulation only. Braking (0.8 m/s²), cart speed and blocking times are assumptions, not measurements.
- The robot is round and knows its own position exactly. The report also asks for loads that stick out, which I did not model.
- Carts start when the robot comes near, so every route meets about three. Real aisles are quieter.
- The robot thinks about the cart it sees, not about others it may meet on the detour. The oracle has the same blind spot, so it is not a true lower bound.
- The unfinished records are cut at random. The report also asks what happens when the robot's own decisions cut them, which I did not test.

## Run it

Needs [uv](https://docs.astral.sh/uv/), and ffmpeg for the animation.

```
uv sync
uv run pytest
uv run python experiments/run.py        # about 80 s on 14 cores; --quick for a short trial
uv run python experiments/analyze.py
uv run python experiments/animate.py
```

## Pe scurt, în română

Un robot găsește culoarul blocat de un cărucior: așteaptă sau ocolește? Estimarea duratei blocajului scurtează drumul cu circa 10% la blocaje scurte, dar îl lungește cu circa 22% la cele lungi. Verificarea întregului drum de frânare reduce cu 92% trecerile prea apropiate. Articolul de pornire nu e cu acces liber și nu l-am citit integral: metoda lui e reconstruită aici după o descriere scurtă.

## License

MIT
