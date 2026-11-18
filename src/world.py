import random
from dataclasses import dataclass
from enum import StrEnum
from typing import Any


def clamp(a: int, b: int, value: int) -> int:
    """Clamps a value between `a` and `b`."""
    return min(max(a, value), b)


class CellKind(StrEnum):
    Wall = "█"
    Portal = "❖"


@dataclass(slots=True)
class Cell:
    kind: CellKind
    value: Any = None


class Room:
    """Dungeon room represented with cells.

    Attributes:
        cells: A width*height list of cells that represent the room.

    """

    def __init__(
        self,
        x: int,
        y: int,
        width: int,
        height: int,
        connections: set["BSP"],
    ):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.connections = connections

        self.cells = self._build_cells()
        self._add_connections()

    def _add_connections(self) -> None:
        i = 2
        for node in self.connections:
            self.cells[self.height - i][self.width - 2] = Cell(CellKind.Portal, node)
            i += 2

    def _build_cells(self) -> list[list[Cell | None]]:
        """Initializates a grid of cells for the room."""
        cells: list[list[Cell | None]] = []

        x1 = self.x
        y1 = self.y

        x2 = self.x + self.width
        y2 = self.y + self.height

        for pos_y in range(y1, y2):
            cells.append([])
            for pos_x in range(x1, x2):
                if pos_y in (y1, y2 - 1) or pos_x in (x1, x2 - 1):
                    cells[-1].append(Cell(CellKind.Wall))
                    continue

                cells[-1].append(None)

        return cells

    def cells_to_str(self) -> list[str]:
        """Parses current cells to str."""
        rows = [[e.kind if e else " " for e in row] for row in self.cells]
        rows = ["".join(row) for row in rows]
        return rows

    def collides(self, x: int, y: int) -> Cell | None:
        """Checks if the given coordinate collides with an object."""
        return self.cells[y - self.y][x - self.x]


class BSP:
    """World Random Generation using Binary Space Partitioning.

    Attributes:
        parent: Node's parent, None if is the root.
        right: None or another BSP if the space has been particioned.
        left: None or another BSP if the space has been particioned.
        rng: Random number generator initializated with the given seed,
            used for world generation and reproducible results.
        connections: Node's connections with each other.
        room: Leaf node's shrunk room.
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

        self.parent: BSP | None = None
        self.right: BSP | None = None
        self.left: BSP | None = None

        if isinstance(rng, random.Random):
            self.rng = rng
        else:
            self.rng = random.Random(rng)

        self.connections: dict[BSP, set[BSP]] = {}  # Non-directed graph.
        self.room: Room | None = None

    def init(self, min_width: int, min_height: int):
        """Initializates a tree cutting, shrinking and connecting it."""
        self.cut()
        self.shrink(min_width, min_height)
        self.connect()
        self.add_rooms()

    @property
    def is_leaf(self) -> bool:
        """Whether the node is leaf or not."""
        return not (self.left and self.right)

    def _get_node_with_state(self, x: int, y: int, width: int, height: int) -> "BSP":
        """Initializates a BSP child node with the parent state."""
        new = BSP(x, y, width, height, self.min_width, self.min_height, self.rng)

        new.parent = self
        new.connections = self.connections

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

        self._cut(vertical, axis_value)

        if self.right:
            self.right.cut()

        if self.left:
            self.left.cut()

    def _shrink(self, min_width: int, min_height: int) -> None:

        new_width = self.rng.randint(min_width, self.width)
        new_height = self.rng.randint(min_height, self.height)

        self.width = new_width
        self.height = new_height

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

    def _add_edge(self, a: "BSP", b: "BSP"):
        self.connections.setdefault(a, set()).add(b)
        self.connections.setdefault(b, set()).add(a)

    def _connect(self) -> list["BSP"]:
        if self.is_leaf:
            return [self]

        left_nodes = []
        right_nodes = []
        if self.left:
            left_nodes = self.left._connect()

        if self.right:
            right_nodes = self.right._connect()

        if left_nodes and right_nodes:
            self._add_edge(self.rng.choice(left_nodes), self.rng.choice(right_nodes))

        return left_nodes + right_nodes

    def connect(self) -> None:
        """Naturally connects nodes."""
        self._connect()

    def add_rooms(self) -> None:
        """Adds rooms to every leaf node."""
        if self.is_leaf:
            connections = self.connections.get(self, set())
            self.value = Room(self.x, self.y, self.width, self.height, connections)
            return

        if self.left:
            self.left.add_rooms()

        if self.right:
            self.right.add_rooms()

    def left_most(self) -> "BSP":
        if self.left:
            return self.left.left_most()

        if self.right:
            return self.right.left_most()

        return self

    def _bsp_to_str(self, board: list[list[str]]) -> None:
        """Space representation for debugging purposes."""
        if self.left:
            self.left._bsp_to_str(board)
        if self.right:
            self.right._bsp_to_str(board)

        if self.is_leaf:
            for h in range(self.y, self.y + self.height):
                board[h][self.x] = "#"
                board[h][self.x + self.width - 1] = "#"

            for w in range(self.x, self.x + self.width):
                board[self.y][w] = "#"
                board[self.y + self.height - 1][w] = "#"

    def _edges_to_str(self, board: list[list[str]]):
        """Edges representation for debugging purposes."""

        visited: set[tuple[BSP, BSP]] = set()

        for start, conns in self.connections.items():
            for end in conns:
                if (start, end) in visited or (end, start) in visited:
                    continue

                visited.add((start, end))

                start_x = start.x + start.width // 2
                start_y = start.y + start.height // 2
                end_x = end.x + end.width // 2
                end_y = end.y + end.height // 2

                for pos_x in range(min(start_x, end_x), max(start_x, end_x) + 1):
                    board[start_y][pos_x] = "*"

                for pos_y in range(min(start_y, end_y), max(start_y, end_y) + 1):
                    board[pos_y][pos_x] = "*"

    def __str__(self) -> str:
        board = [[" "] * self.width for _ in range(self.height)]
        self._bsp_to_str(board)
        self._edges_to_str(board)

        return "\n".join(["".join(e) for e in board])

    def __repr__(self) -> str:
        return str(id(self))[-2:]


if __name__ == "__main__":
    import os
    import sys
    import time

    connections = False

    if len(sys.argv) > 1:
        connections = sys.argv[1] == "c"

    try:
        while True:
            world = BSP(0, 0, 120, 30, 20, 10)
            world.cut()
            world.shrink(world.min_width // 2, world.min_height // 2)

            if connections:
                world.connect()

            world.add_rooms()

            print(world)
            time.sleep(1)
            os.system("clear")

    except KeyboardInterrupt:
        pass
