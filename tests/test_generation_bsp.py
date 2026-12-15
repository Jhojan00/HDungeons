import random
import secrets
import unittest
from collections.abc import Generator
from itertools import product

from src.generation import BSP


class TestGenerationBSP(unittest.TestCase):
    def _bsp_equal(self, a: BSP | None, b: BSP | None) -> bool:
        if a is None or b is None:
            return a is None and b is None

        result = (
            a.x == b.x
            and a.y == b.y
            and a.width == b.width
            and a.min_width == b.min_width
            and a.min_height == b.min_height
        )
        left = self._bsp_equal(a.left, b.left)
        right = self._bsp_equal(a.right, b.right)

        return result and left and right

    def _gen_random_bsp(self, n_tests: int) -> Generator[tuple[int, BSP]]:
        for _ in range(n_tests):
            seed = secrets.randbits(8)
            rng = random.Random(seed)
            bsp = BSP(0, 0, 100, 100, rng=rng)
            bsp.init()

            yield seed, bsp

    def test_set_rng(self):
        rng1 = random.Random(1)
        rng2 = random.Random(1)
        params = (0, 0, 100, 100)

        bsp_1 = BSP(*params, rng=rng1)
        bsp_2 = BSP(*params, rng=rng2)

        bsp_1.init()
        bsp_2.init()

        self.assertTrue(self._bsp_equal(bsp_1, bsp_2))

    def test_different_rngs(self):
        n_tests = 10
        different = False

        seeds = set()

        gen = list(self._gen_random_bsp(n_tests))

        for (seed1, bsp1), (seed2, bsp2) in product(gen, gen):
            seeds.add(seed1)
            seeds.add(seed2)

            different = not self._bsp_equal(bsp1, bsp2)
            if different:
                break

        self.assertTrue(different, f"All nodes were equal, seeds: {seeds}")

    def test_min_width_gt_width(self):
        rng = random.Random(1)
        params = (0, 0, 100, 100, 200)

        self.assertRaises(ValueError, BSP, *params, rng=rng)

    def test_min_height_gt_height(self):
        rng = random.Random(1)
        params = (0, 0, 100, 100, 10, 200)

        self.assertRaises(ValueError, BSP, *params, rng=rng)

    def test_min_width_le_0(self):
        rng = random.Random(1)
        params = (0, 0, 100, 100, -10)

        self.assertRaises(ValueError, BSP, *params, rng=rng)

    def test_min_height_le_0(self):
        rng = random.Random(1)
        params = (0, 0, 100, 100, 10, -10)

        self.assertRaises(ValueError, BSP, *params, rng=rng)

    def test_get_node_with_state_rng(self):
        rng = random.Random(1)
        bsp = BSP(0, 0, 100, 100, rng=rng)

        new_node = bsp._get_node_with_state(0, 0, 50, 100)

        self.assertIs(new_node.rng, rng)
        self.assertEqual(bsp.min_width, new_node.min_width)
        self.assertEqual(bsp.min_height, new_node.min_height)

    def test_cut_normal_vertical(self):
        rng = random.Random(1)
        bsp = BSP(0, 0, 100, 100, rng=rng)
        bsp._cut(True, 50)

        self.assertTrue(self._bsp_equal(bsp.left, BSP(0, 0, 50, 100)))
        self.assertTrue(self._bsp_equal(bsp.right, BSP(50, 0, 50, 100)))

    def test_cut_normal_horizontal(self):
        rng = random.Random(1)
        bsp = BSP(0, 0, 100, 100, rng=rng)
        bsp._cut(False, 50)

        self.assertTrue(self._bsp_equal(bsp.left, BSP(0, 0, 100, 50)))
        self.assertTrue(self._bsp_equal(bsp.right, BSP(0, 50, 100, 50)))

    def test_cut_full_width(self):
        rng = random.Random(1)
        bsp = BSP(0, 0, 100, 100, rng=rng)
        bsp._cut(True, 100)

        self.assertIsNone(bsp.left)
        self.assertIsNone(bsp.right)

    def test_cut_full_height(self):
        rng = random.Random(1)
        bsp = BSP(0, 0, 100, 100, rng=rng)
        bsp._cut(False, 100)

        self.assertIsNone(bsp.left)
        self.assertIsNone(bsp.right)

    def test_cut_outside_vertical(self):
        rng = random.Random(1)
        bsp = BSP(0, 0, 100, 100, rng=rng)
        bsp._cut(True, 120)

        self.assertIsNone(bsp.left)
        self.assertIsNone(bsp.right)

    def test_cut_outside_horizontal(self):
        rng = random.Random(1)
        bsp = BSP(0, 0, 100, 100, rng=rng)
        bsp._cut(False, 120)

        self.assertIsNone(bsp.left)
        self.assertIsNone(bsp.right)

    def test_node_two_or_zero_children(self):
        def helper(bsp: BSP | None) -> bool:
            if bsp is None:
                return True

            left = int(bool(bsp.left))
            right = int(bool(bsp.right))

            return (left - right == 0) and helper(bsp.left) and helper(bsp.right)

        n_tests = 100
        for seed, bsp in self._gen_random_bsp(n_tests):
            self.assertTrue(helper(bsp), f"Node hadn't 0 or 2 children, seed: {seed}")

    def test_children_fit_parent(self):
        def helper(bsp: BSP) -> bool:
            if bsp.is_leaf:
                return True

            left = bsp.left
            right = bsp.right

            if bsp.vertical_cut:
                width = left.width + right.width
                height = left.height
                equal_dimension = left.height == right.height

                right_starts = (right.x, right.y) == (left.x + left.width, bsp.y)

            else:
                width = left.width
                height = left.height + right.height

                equal_dimension = left.width == right.width
                right_starts = (right.x, right.y) == (bsp.x, left.y + left.height)

            left_starts = (left.x, left.y) == (bsp.x, bsp.y)

            return (
                bsp.width == width
                and bsp.height == height
                and equal_dimension
                and left_starts
                and right_starts
                and helper(bsp.left)
                and helper(bsp.right)
            )

        n_tests = 100

        for seed, bsp in self._gen_random_bsp(n_tests):
            self.assertTrue(
                helper(bsp), f"Children did not fit their parent, seed: {seed}"
            )

    def test_leaf_respect_minw_and_minh(self):
        def helper(bsp: BSP) -> bool:
            if not bsp.is_leaf:
                return helper(bsp.left) and helper(bsp.right)

            return bsp.width >= bsp.min_width and bsp.height >= bsp.min_height

        n_tests = 100

        for seed, bsp in self._gen_random_bsp(n_tests):
            self.assertTrue(
                helper(bsp),
                f"Leaf did not respect its boundaries, seed: {seed}",
            )

    def test_every_node_inside_initial_margins(self):
        def helper(
            bsp: BSP | None,
            x: int,
            y: int,
            width: int,
            height: int,
        ) -> bool:
            if bsp is None:
                return True

            return (
                x <= bsp.x <= x + width
                and y <= bsp.y <= y + height
                and x <= bsp.x + bsp.width <= x + width
                and y <= bsp.y + bsp.height <= y + height
                and helper(
                    bsp.left,
                    x,
                    y,
                    width,
                    height,
                )
                and helper(
                    bsp.right,
                    x,
                    y,
                    width,
                    height,
                )
            )

        n_tests = 100

        for seed, bsp in self._gen_random_bsp(n_tests):
            self.assertTrue(
                helper(
                    bsp,
                    bsp.x,
                    bsp.y,
                    bsp.width,
                    bsp.height,
                ),
                f"Node out of bounds, seed: {seed}",
            )
