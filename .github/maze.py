"""Calendar maze. A wall blocks the edge between two adjacent day centres."""
from collections import deque

STEP = 17
LEFT, TOP = 37, 84
MIDDLE = TOP + 3 * STEP
ENTRY = (LEFT - STEP, MIDDLE)


def walls(columns, year=2026):
    blocked = set()
    for base in range(0, columns, 8):
        # Offset the upper and lower lanes so the middle stays connected.
        for offset, row, length in [(1, 1, 3), (5, 2, 2), (1, 4, 2), (4, 5, 3)]:
            for col in range(base + offset, min(base + offset + length, columns - 1)):
                x, y = LEFT + col * STEP, TOP + row * STEP
                blocked.add(((x, y), (x, y + STEP)))
        for offset, rows in [(0, (2, 3)), (3, (0, 1)), (4, (5, 6)), (6, (3, 4))]:
            if base + offset >= columns - 2:
                continue
            for row in rows:
                x, y = LEFT + (base + offset) * STEP, TOP + row * STEP
                blocked.add(((x, y), (x + STEP, y)))
    # Flip the maze vertically on alternate years, then horizontally.
    def reflect(p):
        x, y = p
        phase = (year-2026) % 4
        if phase & 1:
            y = 2*MIDDLE-y
        if phase & 2:
            x = 2*LEFT+(columns-1)*STEP-x
        return x, y
    return {tuple(sorted((reflect(a), reflect(b)))) for a,b in blocked}


def neighbors(point, right, blocked):
    x, y = point
    for dx, dy in [(STEP, 0), (0, -STEP), (0, STEP), (-STEP, 0)]:
        q = x + dx, y + dy
        if LEFT <= q[0] <= right and TOP <= q[1] <= TOP + 6*STEP:
            if (min(point, q), max(point, q)) not in blocked:
                yield q


def nearest(start, goals, right, blocked):
    queue = deque([start])
    parent = {start: None}
    while queue:
        point = queue.popleft()
        if point in goals:
            path = []
            while point != start:
                path.append(point)
                point = parent[point]
            return path[::-1]
        for q in neighbors(point, right, blocked):
            if q not in parent:
                parent[q] = point
                queue.append(q)
    raise ValueError("Unreachable contribution or exit")


def plan(cells, columns, year=2026):
    right = LEFT + (columns-1)*STEP
    blocked = walls(columns, year)
    path = [ENTRY, (LEFT, MIDDLE)]
    remaining = set(cells)
    arrivals = {}
    while remaining:
        path.extend(nearest(path[-1], remaining, right, blocked))
        arrivals[path[-1]] = (len(path)-1)*STEP
        remaining.remove(path[-1])
    path.extend(nearest(path[-1], {(right, MIDDLE)}, right, blocked))
    path.append((right+STEP, MIDDLE))
    return [(x, y, i*STEP) for i,(x,y) in enumerate(path)], arrivals


def pursuit(cells, columns, year):
    """Plan a complete, deterministic chase before exporting SVG keyframes."""
    from functools import lru_cache
    right = LEFT + (columns-1)*STEP
    blocked = walls(columns, year)
    graph = {(x, y): tuple(neighbors((x, y), right, blocked))
             for x in range(LEFT, right+1, STEP) for y in range(TOP, TOP+7*STEP, STEP)}

    @lru_cache(None)
    def distances(target):
        result = {target: 0}
        queue = deque([target])
        while queue:
            p = queue.popleft()
            for q in graph[p]:
                if q not in result:
                    result[q] = result[p]+1
                    queue.append(q)
        return result

    # Keep the nearest-first itinerary as a guaranteed escape route.
    route, hits = plan(cells, columns, year)
    pac = [(x, y) for x, y, _ in route]
    last = len(pac)-2
    points = sorted(set([1, last] + [d//STEP for d in hits.values()]))
    tracks = []
    for role in range(4):
        goals = []
        for tick in range(last+1):
            here = pac[max(1, tick)]
            ahead = pac[min(last, tick+6)]
            if role == 0:  # S: direct pursuit
                goal = here
            elif role == 1:  # U: intercept six steps ahead
                goal = ahead
            elif role == 2:  # D: flank from the opposite lane
                goal = (ahead[0], TOP if here[1] >= MIDDLE else TOP+6*STEP)
            else:  # O: cut off the next pellet, periodically guard the exit
                goal = pac[next((j for j in points if j >= tick+3), last)]
                if tick % 32 >= 23:
                    goal = (min(right, here[0]+5*STEP), MIDDLE)
            goals.append(goal)

        # Each tick reserves both ends of a move. Backtrack if a later
        # turn would trap a ghost in a dead end or force a head-on swap.
        reserved = [set() for _ in pac]
        for path in [pac, *tracks]:
            for t in range(1, len(pac)):
                reserved[t].update((path[t-1], path[t]))
        spawn = (LEFT+STEP*(4, 10, 14, 19)[role], TOP+STEP*(1, 5, 0, 6)[role])
        stack = [iter([spawn])]
        track = []
        failed = set()
        while stack:
            t = len(track)
            q = next(stack[-1], None)
            if q is None:
                stack.pop()
                if track:
                    failed.add((len(track)-1, track.pop()))
                continue
            if (t, q) in failed or q in reserved[t] or (t <= last and q in reserved[t+1]):
                continue
            track.append(q)
            if t == last+1:
                break
            cost = distances(goals[min(t+1, last)])
            choices = (*graph[q], q)
            # Different rhythms keep chasers from forming a single train.
            rest = (t+role) % (9, 6, 5, 4)[role] == 0
            stack.append(iter(sorted(choices, key=lambda p: (
                rest and p != q, cost[p], len(track)>1 and p == track[-2], p == q))))
        if not track:
            raise RuntimeError("Could not reserve a safe chase")
        tracks.append(track)

    # Among equally short routes to each pellet, choose the one with
    # the lowest cumulative exposure to nearby ghosts at each tick.
    for start, end in zip(points, points[1:]):
        goal = pac[end]
        costs = {pac[start]: 0}
        parents = []
        for t in range(start+1, end+1):
            occupied = {path[j] for path in tracks for j in (t-1,t)}
            next_costs, parent = {}, {}
            for p, cost in costs.items():
                if p in occupied:
                    continue
                for q in graph[p]:
                    if q in occupied or distances(goal)[q] > end-t:
                        continue
                    danger = sum(max(0, 5-distances(path[t])[q])**2 for path in tracks)
                    if cost+danger < next_costs.get(q, float('inf')):
                        next_costs[q] = cost+danger
                        parent[q] = p
            parents.append(parent)
            costs = next_costs
        for t in range(end, start, -1):
            pac[t-1] = parents[t-start-1][pac[t]]
    return [(x, y, i*STEP) for i,(x,y) in enumerate(pac)], hits, tracks


def draw(columns, year=2026):
    segments = []
    for (x,y),(u,v) in sorted(walls(columns, year)):
        if x == u:
            segments.append(f'M{x-8.5} {y+8.5}h17')
        else:
            segments.append(f'M{x+8.5} {y-8.5}v17')
    right = LEFT + (columns-1)*STEP + 11
    return f'''<g fill="none" stroke-linecap="round" stroke-linejoin="round">
<path stroke="#64cfff" stroke-width="2.5" d="M26 124V82Q26 73 35 73H{right-9}Q{right} 73 {right} 82V124
M26 146V188Q26 197 35 197H{right-9}Q{right} 197 {right} 188V146"/>
<path stroke="#53b6ee" stroke-width="2.2" d="{' '.join(segments)}"/>
<path stroke="#82ffc8" stroke-width="3" d="M14 124H26M14 146H26M8 130l5 5-5 5"/>
<path stroke="#ffcd69" stroke-width="3" d="M{right} 124h8M{right} 146h8M{right+2} 130l5 5-5 5"/>
</g>'''
