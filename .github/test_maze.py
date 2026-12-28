"""Check reachability, first contact and nearest-first ordering."""
from collections import deque
from random import Random
from unittest import TestCase

from maze import ENTRY, LEFT, MIDDLE, STEP, TOP, neighbors, plan, walls


class MazeTests(TestCase):
    def test_route(self):
        for columns in (53, 54):
            right = LEFT + STEP * (columns - 1)
            blocked = walls(columns)
            grid = [(LEFT + x*STEP, TOP + y*STEP) for x in range(columns) for y in range(7)]
            for cells in ([], [(LEFT, MIDDLE)], Random(42).sample(grid, 52), grid):
                with self.subTest(columns=columns, targets=len(cells)):
                    route, arrivals = plan(cells, columns)
                    path = [p[:2] for p in route]
                    self.assertEqual(path[:2], [ENTRY, (LEFT, MIDDLE)])
                    self.assertEqual(path[-2:], [(right, MIDDLE), (right+STEP, MIDDLE)])
                    for a,b in zip(path[1:-2],path[2:-1]):
                        self.assertIn(b, neighbors(a, right, blocked))
                    self.assertEqual(set(arrivals), set(cells))
                    previous = 1
                    for cell, distance in arrivals.items():
                        index = path.index(cell)
                        self.assertEqual(index*STEP, distance)
                        # No other uneaten square should be closer by open corridors.
                        queue = deque([(path[previous], 0)])
                        visited = set()
                        while queue:
                            point, steps = queue.popleft()
                            if steps >= index-previous:
                                break
                            if point in visited:
                                continue
                            visited.add(point)
                            self.assertLess(arrivals.get(point, -1), distance)
                            queue.extend((q, steps+1) for q in neighbors(point, right, blocked))
                        previous = index
