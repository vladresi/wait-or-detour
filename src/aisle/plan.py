"""Grid planners: A* and Jump Point Search, 8-connected, without cutting corners."""
import heapq
import math

DIRS = [(dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if dr or dc]
SQ2 = math.sqrt(2)


def octile(a, b):
    dr, dc = abs(a[0] - b[0]), abs(a[1] - b[1])
    return max(dr, dc) + (SQ2 - 1) * min(dr, dc)


def _walkable(free, blocked):
    rows, cols = len(free), len(free[0])
    return lambda r, c: 0 <= r < rows and 0 <= c < cols and free[r][c] and (r, c) not in blocked


def _search(start, goal, successors, h=None):
    h = h or (lambda node, _: octile(node, goal))
    g, parent, done, heap = {start: 0.0}, {start: None}, set(), [(h(start, None), 0.0, start)]
    while heap:
        _, neg, node = heapq.heappop(heap)
        if node in done:
            continue
        done.add(node)
        if node == goal:
            path = []
            while node is not None:
                path.append(node)
                node = parent[node]
            return path[::-1], sum(map(octile, path, path[1:])), len(done)
        for nxt in successors(node, parent[node]):
            if nxt in done:              # only matters when h overestimates
                continue
            cost = g[node] + octile(node, nxt)
            if cost < g.get(nxt, math.inf) - 1e-12:
                g[nxt], parent[nxt] = cost, node
                heapq.heappush(heap, (cost + h(nxt, node), -cost, nxt))
    return None, math.inf, len(done)


def astar(free, start, goal, blocked=frozenset(), h=None):
    """Return (path, length in cells, expanded nodes). `h(node, parent)` replaces the octile distance."""
    ok = _walkable(free, blocked)

    def successors(node, _):
        r, c = node
        return [(r + dr, c + dc) for dr, dc in DIRS
                if ok(r + dr, c + dc) and ok(r + dr, c) + ok(r, c + dc) + (not dr or not dc) >= 2]
    return _search(start, goal, successors, h)


def jps(free, start, goal, blocked=frozenset(), h=None):
    """Jump Point Search. Same path length as A*, fewer expanded nodes."""
    ok = _walkable(free, blocked)

    def jump(r, c, dr, dc):
        while True:
            if not ok(r, c):
                return None
            if (r, c) == goal:
                return r, c
            if dr and dc:
                if jump(r, c + dc, 0, dc) or jump(r + dr, c, dr, 0):
                    return r, c
                if not (ok(r + dr, c) and ok(r, c + dc)):
                    return None
            elif dc:
                if any(ok(r + s, c) and not ok(r + s, c - dc) for s in (-1, 1)):
                    return r, c
            elif any(ok(r, c + s) and not ok(r - dr, c + s) for s in (-1, 1)):
                return r, c
            r, c = r + dr, c + dc

    def directions(node, parent):
        r, c = node
        if parent is None:
            return [(dr, dc) for dr, dc in DIRS if not (dr and dc) or (ok(r + dr, c) and ok(r, c + dc))]
        sign = lambda v: (v > 0) - (v < 0)
        dr, dc = sign(r - parent[0]), sign(c - parent[1])
        if dr and dc:
            out = [(dr, 0), (0, dc)]
            return out + [(dr, dc)] if ok(r + dr, c) and ok(r, c + dc) else out
        if dc:
            sides = [s for s in (-1, 1) if ok(r + s, c)]
            ahead = ok(r, c + dc)
            return [(0, dc)] + [(s, 0) for s in sides] + [(s, dc) for s in sides if ahead]
        sides = [s for s in (-1, 1) if ok(r, c + s)]
        ahead = ok(r + dr, c)
        return [(dr, 0)] + [(0, s) for s in sides] + [(dr, s) for s in sides if ahead]

    def successors(node, parent):
        out = [jump(node[0] + dr, node[1] + dc, dr, dc) for dr, dc in directions(node, parent)]
        return [n for n in out if n]
    return _search(start, goal, successors, h)
