import math
import unittest

from src.generation import clamp, distance, overlaps


class TestGenerationMath(unittest.TestCase):
    def test_clamp_between_value(self):
        val = 15
        a = 10
        b = 20

        result = clamp(a, b, val)

        self.assertEqual(result, 15)

    def test_clamp_higher_value(self):
        val = 100
        a = 10
        b = 20

        result = clamp(a, b, val)

        self.assertEqual(result, 20)

    def test_clamp_lower_value(self):
        val = -100
        a = 10
        b = 20

        result = clamp(a, b, val)

        self.assertEqual(result, 10)

    def test_clamp_lower_edge(self):
        val = 10
        a = 10
        b = 20

        result = clamp(a, b, val)

        self.assertEqual(result, 10)

    def test_clamp_upper_edge(self):
        val = 20
        a = 10
        b = 20

        result = clamp(a, b, val)

        self.assertEqual(result, 20)

    def test_clamp_inverted_bounds(self):
        val = 20
        a = 20
        b = 10
        self.assertRaises(ValueError, clamp, a, b, val)

    def test_clamp_equal_bounds(self):
        val = 20
        a = 10
        b = 10

        result = clamp(a, b, val)

        self.assertEqual(result, 10)

    def test_overlaps_overlapping_lines(self):
        l1 = (0, 10)
        l2 = (5, 25)

        d = overlaps(*l1, *l2)

        self.assertEqual(d, 5)

    def test_overlaps_non_overlapping_lines(self):
        l1 = (-10, 0)
        l2 = (5, 25)

        d = overlaps(*l1, *l2)

        self.assertEqual(d, -5)

    def test_overlaps_edge_overlapping(self):
        l1 = (-10, 2)
        l2 = (2, 123)

        d = overlaps(*l1, *l2)

        self.assertEqual(d, 0)

    def test_overlaps_same_line(self):
        l1 = (-10, 2)

        d = overlaps(*l1, *l1)

        self.assertEqual(d, 12)

    def test_overlaps_inverted_line(self):
        l1 = (10, -10)
        l2 = (8, -2)
        self.assertRaises(ValueError, overlaps, *l1, *l2)

    def test_distance_normal_points(self):
        p1 = (-12, 3)
        p2 = (23, 14)

        d = distance(*p1, *p2)

        other = math.dist(p1, p2)

        self.assertAlmostEqual(d, other)

    def test_distance_equal_points(self):
        p1 = (-12, 3)

        d = distance(*p1, *p1)

        other = math.dist(p1, p1)

        self.assertAlmostEqual(d, other)

    def test_distance_inverted_points(self):
        p1 = (3, -12)
        p2 = (-12, 3)

        d = distance(*p1, *p2)

        other = math.dist(p1, p2)

        self.assertAlmostEqual(d, other)
