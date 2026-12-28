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

    def test_pursuit(self):
        from maze import pursuit
        self.assertNotEqual(walls(53, 2026), walls(53, 2027))
        dodged = False
        for year in range(2026, 2030):
            for columns in (53, 54):
                right = LEFT + STEP * (columns-1)
                blocked = walls(columns, year)
                grid = [(LEFT+x*STEP, TOP+y*STEP) for x in range(columns) for y in range(7)]
                for cells in ([], Random(year).sample(grid, 52), grid):
                    with self.subTest(year=year, columns=columns, targets=len(cells)):
                        route, arrivals, tracks = pursuit(cells, columns, year)
                        baseline, hits = plan(cells, columns, year)
                        dodged |= route != baseline
                        self.assertEqual(hits, arrivals)
                        path = [p[:2] for p in route]
                        self.assertEqual({p:path.index(p)*STEP for p in cells}, arrivals)
                        self.assertEqual(len(tracks), 4)
                        for track in tracks:
                            self.assertEqual(len(path), len(track))
                            self.assertGreater(len(set(track)), 5)
                        for track in [path[1:-1], *tracks]:
                            for a,b in zip(track,track[1:]):
                                if a != b:
                                    self.assertIn(b, neighbors(a, right, blocked))
                        for tick in range(1, len(path)):
                            used = set()
                            for track in [path, *tracks]:
                                edge = set(track[tick-1:tick+1])
                                self.assertFalse(edge & used)
                                used.update(edge)
        self.assertTrue(dodged)

    def test_month_rollover(self):
        from datetime import date, timedelta
        from visuals import calendar_window, calendar
        for today, expected in [
            (date(2026,12,29), date(2026,1,1)),
            (date(2027,1,1), date(2026,2,1)),
            (date(2027,2,28), date(2026,3,1)),
            (date(2028,2,29), date(2027,3,1)),
        ]:
            raw = {today-timedelta(days=i): 1 for i in range(1,367)}
            days = calendar_window(raw, today)
            self.assertEqual((min(days),max(days)),(expected,today))
            self.assertEqual(days[today],0)
            for mobile in (False, True):
                # Check both variants with a sparse activity pattern.
                svg = calendar({d:int(d.day==1) for d in days},mobile)
                self.assertEqual(svg.count('y="65" font-size='),12)
