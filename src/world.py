from dataclasses import dataclass
from enum import StrEnum
from typing import Any

from generation import BSP, clamp


def connections_to_world(
    connections: dict[BSP, set[tuple[bool, bool, BSP]]], connection_max_size: int = 8
) -> "World":
    """Transforms a connections graph to a World instance."""
    references: dict[BSP, Room] = {}

    for node, conn in connections.items():
        if not references.get(node):
            references[node] = Room(node.x, node.y, node.width, node.height, set())

        for vertical_cut, facing_right, cnode in conn:
            room = references.setdefault(
                cnode, Room(cnode.x, cnode.y, cnode.width, cnode.height, set())
            )
            references[node].connections.add((vertical_cut, facing_right, room))

    rooms = []
    for room in references.values():
        room.init_connections(connection_max_size)
        rooms.append(room)

    return World(rooms)


class World:
    """Represents the entire dungeon, drops rooms without connections.

    Attributes:
        current_room: Room being rendered.
    """

    def __init__(self, rooms: list["Room"]):
        self.rooms = rooms
        self._drop_without_connections()

        self.current_room = self._spawn()

    def _drop_without_connections(self) -> None:
        for i in range(len(self.rooms)):
            if not self.rooms[i].connections:
                del self.rooms[i]

    def _spawn(self) -> "Room":
        return self.rooms[0]  # Dummy spawn.

    def render(self) -> list[str]:
        return self.current_room.cells_to_str()


class CellKind(StrEnum):
    Wall = "█"
    Portal = "⸬"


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
        connections: set[tuple[bool, bool, "Room"]],
    ):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.connections = connections

        self.cells = self._build_cells()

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

    def init_connections(self, max_size: int = 8) -> None:
        """Initializates connections between rooms using overlapping walls."""
        for vertical_cut, facing_right, other in self.connections:
            if vertical_cut:
                a1 = max(self.y, other.y)
                a2 = min(self.y + self.height, other.y + other.height)

                a1 -= self.y
                a2 -= self.y

                a1 = clamp(self.y + 1, self.y + self.width - 1, a1)
                a2 = clamp(self.y + 1, self.y + self.width - 1, a2)

                idx = -1 if facing_right else 0

                if a2 - a1 > max_size:
                    a2 = a1 + max_size

                for row in self.cells[a1:a2]:
                    row[idx] = Cell(CellKind.Portal, other)

            else:
                a1 = max(self.x, other.x)
                a2 = min(self.x + self.width, other.x + other.width)

                a1 -= self.x
                a2 -= self.x

                a1 = clamp(self.x + 1, self.x + self.height - 1, a1)
                a2 = clamp(self.x + 1, self.x + self.height - 1, a2)

                idx = 0 if facing_right else -1

                if a2 - a1 > max_size:
                    a2 = a1 + max_size

                for i in range(a1, a2):
                    self.cells[idx][i] = Cell(CellKind.Portal, other)

    def cells_to_str(self) -> list[str]:
        """Parses current cells to str."""
        rows = [[e.kind if e else " " for e in row] for row in self.cells]
        rows = ["".join(row) for row in rows]
        return rows

    def collides(self, x: int, y: int) -> Cell | None:
        """Returns the colliding object."""
        return self.cells[y - self.y][x - self.x]
