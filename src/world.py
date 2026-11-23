from dataclasses import dataclass
from enum import StrEnum
from typing import Any

from generation import BSP


def connections_to_world(connections: dict[BSP, set[BSP]]) -> "World":
    """Transforms a connections graph to a World instance."""
    references: dict[BSP, Room] = {}

    for node, conn in connections.items():
        if not references.get(node):
            references[node] = Room(node.x, node.y, node.width, node.height, set())

        for c in conn:
            room = references.setdefault(c, Room(c.x, c.y, c.width, c.height, set()))
            references[node].connections.add(room)

    rooms = []
    for room in references.values():
        room.init_connections()
        rooms.append(room)

    return World(rooms)


class World:
    """Represents the entire dungeon.

    Attributes:
        rooms: Dungeon's rooms.
    """

    def __init__(self, rooms: list["Room"]):
        self.rooms = rooms

    def render(self) -> str:
        return ""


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
        connections: set["Room"],
    ):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.connections = connections

        self.cells = self._build_cells()

    def init_connections(self) -> None:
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
        """Returns the colliding object."""
        return self.cells[y - self.y][x - self.x]
