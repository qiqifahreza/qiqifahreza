"""Calendar maze. A wall blocks the edge between two adjacent day centres."""
from collections import deque

STEP = 17
LEFT, TOP = 37, 84
MIDDLE = TOP + 3 * STEP
ENTRY = (LEFT - STEP, MIDDLE)


def walls(columns):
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
    return blocked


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


def plan(cells, columns):
    right = LEFT + (columns-1)*STEP
    blocked = walls(columns)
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


def draw(columns):
    segments = []
    for (x,y),(u,v) in sorted(walls(columns)):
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
