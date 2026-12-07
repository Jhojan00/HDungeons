import math
import random
from itertools import product


def clamp(a: int, b: int, value: int) -> int:
    """Clamps a value between `a` and `b`."""
    return min(max(a, value), b)


def overlaps(a1: int, a2: int, b1: int, b2: int) -> int:
    """Returns the overlapping distance of two lines."""
    left = max(a1, b1)
    right = min(a2, b2)

    return right - left


def distance(x1: int, y1: int, x2: int, y2: int) -> float:
    """Returns the distance between two points."""
    return math.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)


class BSP:
    """World Random Generation using Binary Space Partitioning.

    Attributes:
        right: None or another BSP if the space has been particioned.
        left: None or another BSP if the space has been particioned.
        vertical_cut: Whether the cut is vertical or horizontal, leaves
        are not cut.
        cut_pos: Cut position if the node is not a leaf.
        rng: Random number generator initializated with the given seed,
            used for world generation and reproducible results.
    """

    def __init__(
        self,
        x: int,
        y: int,
        width: int,
        height: int,
        min_width: int = 10,
        min_height: int = 10,
        rng: int | random.Random | None = None,
    ):
        self.x = x
        self.y = y

        self.width = width
        self.height = height
        self.min_width = min_width
        self.min_height = min_height

        self.right: BSP | None = None
        self.left: BSP | None = None

        self.vertical_cut: bool | None = None
        self.cut_pos: int | None = None

        if isinstance(rng, random.Random):
            self.rng = rng
        else:
            self.rng = random.Random(rng)

    def init(self, min_width: int, min_height: int) -> None:
        """Initializates a tree cutting and shrinking it."""
        self.cut()
        self.shrink(min_width, min_height)

    @property
    def is_leaf(self) -> bool:
        """Whether the node is leaf or not."""
        return not (self.left and self.right)

    def _get_node_with_state(self, x: int, y: int, width: int, height: int) -> "BSP":
        """Initializates a BSP child node with the parent state."""
        new = BSP(x, y, width, height, self.min_width, self.min_height, self.rng)
        return new

    def _cut(self, vertical: bool, axis_value: int) -> None:
        """Cuts the space vertically or horizontally at the given axis value.

        Args:
            vertical: Whether to cut the space vertically or horizontally.
            axis_value: Absolute position of `x` or `y` where the cut will
                be made.
        """

        if vertical:
            d = axis_value - self.x
            new_width = self.width - d

            if d < self.min_width or new_width < self.min_width:
                return

            self.left = self._get_node_with_state(self.x, self.y, d, self.height)
            self.right = self._get_node_with_state(
                axis_value, self.y, new_width, self.height
            )

        else:
            d = axis_value - self.y
            new_height = self.height - d

            if d < self.min_height or new_height < self.min_height:
                return

            self.left = self._get_node_with_state(self.x, self.y, self.width, d)
            self.right = self._get_node_with_state(
                self.x, axis_value, self.width, new_height
            )

    def cut(self) -> None:
        """Randomly chooses the axis and position to cut using a normal distribution."""
        if not self.is_leaf:
            return

        std_factor = 2
        can_vertical = self.width >= 2 * self.min_width
        can_horizontal = self.height >= 2 * self.min_height

        if not can_vertical and not can_horizontal:
            return

        if can_vertical and can_horizontal:
            vertical = bool(self.rng.getrandbits(1))

        else:
            vertical = can_vertical

        if vertical:
            axis_value = round(
                self.rng.gauss(self.x + self.width / 2, self.width / std_factor)
            )
            axis_value = clamp(
                self.x + self.min_width,
                self.x + self.width - self.min_width,
                axis_value,
            )

        else:
            axis_value = round(
                self.rng.gauss(self.y + self.height / 2, self.height / std_factor)
            )
            axis_value = clamp(
                self.y + self.min_height,
                self.y + self.height - self.min_height,
                axis_value,
            )

        self.vertical_cut = vertical
        self.cut_pos = axis_value

        self._cut(vertical, axis_value)

        if self.right:
            self.right.cut()

        if self.left:
            self.left.cut()

    def _shrink(self, min_width: int, min_height: int) -> None:
        """Randomly shrinks the BSP between (min_width, min_height) and (width, height)."""

        if min_width > self.width or min_height > self.height:
            return

        new_width = self.rng.randint(min_width, self.width)
        new_height = self.rng.randint(min_height, self.height)

        rest_w = self.width - new_width
        rest_h = self.height - new_height

        self.width = new_width
        self.height = new_height

        self.x += self.rng.randint(0, rest_w)
        self.y += self.rng.randint(0, rest_h)

    def shrink(self, min_width: int, min_height: int) -> None:
        """Shrinks the node space, making it more natural.

        Args:
            min_width: minimum width after shrinking.
            min_height: minimum height after shrinking.
        """

        if self.right:
            self.right.shrink(min_width, min_height)

        if self.left:
            self.left.shrink(min_width, min_height)

        if not self.is_leaf:
            return

        self._shrink(min_width, min_height)

    def _add_edge(
        self,
        connections: dict["BSP", set[tuple[bool, bool, "BSP"]]],
        a: "BSP",
        b: "BSP",
    ):
        """Adds an connection between to vertices."""

        facing_right: bool = True

        connections.setdefault(a, set()).add((self.vertical_cut, facing_right, b))
        connections.setdefault(b, set()).add((self.vertical_cut, not facing_right, a))

    def _get_gaps(self, nodes: list["BSP"], left: bool) -> dict["BSP", float]:
        """Returns the distance between a BSP child and the cut position."""
        distances = {}
        for n in nodes:
            if self.vertical_cut:
                a1 = n.x + n.width if left else n.x

            else:
                a1 = n.y + n.height if left else n.y

            distances[n] = abs(a1 - self.cut_pos)

        return distances

    def _get_frontier(self, gaps: dict["BSP", float], k: int = 5) -> list["BSP"]:
        """Returns the k closest childs to the cut position."""
        ordered = sorted(gaps.items(), key=lambda e: e[1])
        frontier = [n[0] for n in ordered]
        return frontier[:k]

    def _get_overlapping(
        self, left: list["BSP"], right: list["BSP"]
    ) -> tuple[int, "BSP", "BSP"] | None:
        """Returns the pair with the biggest overlapping."""

        best = (0, None, None)

        for l, r in product(left, right):
            if self.vertical_cut:
                dist = overlaps(l.y, l.y + l.height, r.y, r.y + r.height)
            else:
                dist = overlaps(l.x, l.x + l.width, r.x, r.x + r.width)

            if dist > best[0]:
                best = (dist, l, r)

        return best if best[1] else None

    def _connect(
        self, connections: dict["BSP", set[tuple[bool, bool, "BSP"]]]
    ) -> list["BSP"]:
        """Creates connections between nodes at different levels."""
        if self.is_leaf:
            return [self]
        left_candidates = []
        right_candidates = []

        if self.left:
            left_candidates = self.left._connect(connections)

        if self.right:
            right_candidates = self.right._connect(connections)

        gaps_l = self._get_gaps(left_candidates, True)
        gaps_r = self._get_gaps(right_candidates, False)

        front_l = self._get_frontier(gaps_l)
        front_r = self._get_frontier(gaps_r)

        best = self._get_overlapping(front_l, front_r)
        if best:
            self._add_edge(connections, best[1], best[2])

        return left_candidates + right_candidates

    def connect(self) -> dict["BSP", set[tuple[bool, bool, "BSP"]]]:
        """Creates a new graph of connections.

        Returns:
            A new graph where each vertex is a BSP and each edge is composed
            of the cut direction, facing direction and the target vertex.
        """
        connections = {}
        self._connect(connections)
        return connections

    def _edges_to_str(
        self,
        board: list[list[str]],
        connections: dict["BSP", set["BSP"]],
        start_x: int,
        start_y: int,
    ):
        """Edges representation for debugging purposes."""

        visited: set[tuple[BSP, BSP]] = set()

        for node, conns in connections.items():
            for con in conns:
                if (node, con) in visited or (con, node) in visited:
                    continue

                visited.add((node, con))

                node_x = node.x + node.width // 2 - start_x
                node_y = node.y + node.height // 2 - start_y
                con_x = con.x + con.width // 2 - start_x
                con_y = con.y + con.height // 2 - start_y

                for pos_x in range(min(node_x, con_x), max(node_x, con_x) + 1):
                    board[node_y][pos_x] = "*"

                for pos_y in range(min(node_y, con_y), max(node_y, con_y) + 1):
                    board[pos_y][con_x] = "*"

    def _bsp_to_str(self, board: list[list[str]], start_x: int, start_y: int) -> None:
        """Space representation for debugging purposes."""
        if self.left:
            self.left._bsp_to_str(board, start_x, start_y)
        if self.right:
            self.right._bsp_to_str(board, start_x, start_y)

        if self.is_leaf:
            start_row = self.y - start_y
            start_column = self.x - start_x

            for h in range(start_row, start_row + self.height):
                board[h][start_column] = "#"
                board[h][start_column + self.width - 1] = "#"

            for w in range(start_column, start_column + self.width):
                board[start_row][w] = "#"
                board[start_row + self.height - 1][w] = "#"

    def to_str(self, connections: dict["BSP", set["BSP"]] | None = None):
        board = [[" "] * self.width for _ in range(self.height)]
        self._bsp_to_str(board, self.x, self.y)

        if connections:
            self._edges_to_str(board, connections, self.x, self.y)

        buffer = "\n".join(["".join(e) for e in board])
        return buffer

    def __repr__(self) -> str:
        return f"BSP(x={self.x}, y={self.y}, width={self.width}, height={self.height}, min_width={self.min_width}, min_height={self.min_height})"


if __name__ == "__main__":
    import os
    import sys

    connections = False
    cons = None

    if len(sys.argv) > 1:
        connections = sys.argv[1] == "-c"

    try:
        while True:
            seed = random.randint(0, 100000)
            rng = random.Random(seed)
            world = BSP(0, 0, 120, 30, 20, 10, rng)
            world.cut()
            world.shrink(world.min_width // 2, world.min_height // 2)

            if connections:
                cons = world.connect()
                cons = {k: {n[-1] for n in v} for k, v in cons.items()}

            print(world.to_str(cons))
            print(f"Seed: {seed}")

            input()
            os.system("clear")

    except KeyboardInterrupt:
        pass
