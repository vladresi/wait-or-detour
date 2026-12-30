"""How long will the aisle stay blocked? Kaplan-Meier estimate and the stopping problem."""
import numpy as np

DT = 0.25      # s, step of the decision problem
HORIZON = 60.0


def kaplan_meier(durations, ended):
    """Return (times, survival just after each time). `ended` is False for censored records."""
    durations, ended = np.asarray(durations, float), np.asarray(ended, bool)
    times = np.unique(durations[ended])
    at_risk = np.array([(durations >= t).sum() for t in times])
    deaths = np.array([((durations == t) & ended).sum() for t in times])
    return times, np.cumprod(1 - deaths / at_risk) if len(times) else np.array([])


def survival(km, t):
    """P(duration > t). Constant beyond the last recorded end: nothing is known there."""
    times, s = km
    return np.concatenate(([1.0], s))[np.searchsorted(times, t, side="right")]


def cost_of_waiting(km, elapsed, through, reach, detour_now, detour_there):
    """Expected time to the goal when the robot stays on the blocked route for now.

    through       travel time to the goal if the aisle were free
    reach         travel time to the stopping point in front of the obstacle
    detour_now    travel time of the other route, from here
    detour_there  travel time of the other route, from the stopping point

    Backward induction: at every step the robot may still give up and take the detour.
    """
    t = np.arange(0, HORIZON + DT, DT)
    s = survival(km, elapsed + t)
    clears = np.where(s[:-1] > 1e-9, 1 - s[1:] / np.maximum(s[:-1], 1e-9), 0.0)
    moved = np.minimum(t, reach)
    share = moved / reach if reach > 0 else np.ones_like(t)
    detour = detour_now + (detour_there - detour_now) * share
    free = through - moved
    value = detour[-1]
    for i in range(len(t) - 2, -1, -1):
        wait = DT + clears[i] * free[i + 1] + (1 - clears[i]) * value
        value = min(detour[i], wait) if i else wait
    return value
