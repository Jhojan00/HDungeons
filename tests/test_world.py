import random
import secrets
import unittest
from collections import deque
from collections.abc import Generator

from src.generation import BSP
from src.world import World, connections_to_world


class TestWorld(unittest.TestCase):
    def _get_bsp(self) -> tuple[int, random.Random, BSP]:
        seed = secrets.randbits(8)
        rng = random.Random(seed)
        bsp = BSP(0, 0, 300, 200, rng=rng)
        bsp.init()

        return seed, rng, bsp

    def _gen_random_world(self, n_tests: int) -> Generator[tuple[int, BSP, World]]:
        for _ in range(n_tests):
            seed, rng, bsp = self._get_bsp()
            world = connections_to_world(bsp.connect(), rng)

            yield seed, bsp, world

    def test_connections_to_world(self):
        _, rng, bsp = self._get_bsp()
        conns = bsp.connect()

        world = connections_to_world(conns, rng)

        self.assertIs(world.rng, rng)

    def test_world_with_no_connections(self):
        _, rng, _ = self._get_bsp()
        self.assertRaises(ValueError, connections_to_world, {}, rng)

    def test_every_room_reaches_other(self):
        def helper(world: World) -> bool:
            visited = set()
            queue = deque((world.current_room,))

            while queue:
                target = queue.pop()

                if target not in visited:
                    visited.add(target)

                for r, _ in target.connections:
                    if r not in visited:
                        queue.append(r)
                        visited.add(r)

            for room in world.rooms:
                if room not in visited:
                    return False

            return True

        n_tests = 10  # Connections are really slow.

        for seed, _, world in self._gen_random_world(n_tests):
            self.assertTrue(
                helper(world), f"All rooms did not connect between them, seed: {seed}"
            )
