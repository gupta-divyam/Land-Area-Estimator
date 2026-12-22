import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock

import geometry
import storage
from drawing_canvas import Board


class SurveyTests(unittest.TestCase):
    def test_open(self):
        for points in ([], [(0, 0)], [(0, 0), (3, 4)]):
            area, perimeter, lengths, error = geometry.calculate(points)
            self.assertIsNone(area)
            self.assertIsNone(perimeter)
            self.assertEqual(lengths, [5] if len(points) == 2 else [])
            self.assertTrue(error)

    def test_concave(self):
        points = [(0, 0), (4, 0), (4, 2), (2, 2), (2, 4), (0, 4)]
        for rows in (points, points[:1] + points[:0:-1]):
            result = geometry.calculate(rows)
            self.assertEqual(result, (12, 16, [4, 2, 2, 2, 2, 4], ""))

    def test_large_coordinates(self):
        x = 999999999999.0
        points = [(x, 0), (x + 0.1, 0), (x + 0.1, 100), (x, 100)]
        result = geometry.calculate(points)
        self.assertEqual(result, (10, 200.2, [0.1, 100, 0.1, 100], ""))
        line = [(x, x), (x + 0.1, x + 0.2), (x + 0.3, x + 0.6)]
        self.assertIn("overlap", geometry.check(line))

    def test_invalid(self):
        cases = [
            ([(0, 0), (1, 1), (0, 0)], "same position"),
            ([(0, 0), (2, 0), (1, 0)], "overlap"),
            ([(0, 0), (2, 2), (0, 2), (2, 0)], "intersect"),
        ]
        for points, warning in cases:
            area, perimeter, lengths, error = geometry.calculate(points)
            self.assertIsNone(area)
            self.assertIn(warning, error)
            self.assertEqual(perimeter, sum(lengths))

    def test_drag(self):
        board = Board.__new__(Board)
        board.points = [(0, 0), (0.8, 0)]
        board.left = board.bottom = -5
        board.scale = 10
        board.winfo_width = lambda: 540
        board.winfo_height = lambda: 440
        board.select = Mock()
        board.change = Mock()

        board.click(SimpleNamespace(x=58, y=390))
        board.select.assert_called_once_with(1)
        board.move(SimpleNamespace(x=-100, y=390))
        board.change.assert_not_called()
        board.move(SimpleNamespace(x=70, y=370))
        board.release(None)
        board.move(SimpleNamespace(x=90, y=370))
        board.change.assert_called_once_with(1, (2, 2))
        board.click(SimpleNamespace(x=100, y=340))
        board.change.assert_called_with(None, (5, 5))

    def test_failed_save(self):
        with TemporaryDirectory(dir=".") as folder:
            path = Path(folder) / "survey.json"
            points = [(1, 2), (3, 4)]
            storage.save(path, points)
            with self.assertRaises(ValueError):
                storage.save(path, [(float("nan"), 0)])
            self.assertEqual(storage.load(path), points)

    def test_files(self):
        with TemporaryDirectory(dir=".") as folder:
            path = Path(folder) / "survey.json"
            points = [(0, 0), (-1e12, 1e12), (2.5, -3)]
            storage.save(path, points)
            self.assertEqual(storage.load(path), points)
            for data in ("{", "{}", "[[0]]", "[[true,1]]", "[[NaN,0]]", "[[1e13,0]]"):
                path.write_text(data, encoding="utf-8")
                with self.assertRaises(ValueError):
                    storage.load(path)
