from dataclasses import dataclass
from enum import StrEnum
from typing import Any

from generation import BSP, Connection, Direction, Graph


def connections_to_world(connections: Graph, connection_max_size: int = 4) -> "World":
    """Transforms a connections graph to a World instance."""
    references: dict[BSP, Room] = {}

    for node, cons in connections.items():
        if not references.get(node):
            references[node] = Room(node.x, node.y, node.width, node.height, set())

        for target, c in cons:
            room = references.setdefault(
                target,
                Room(target.x, target.y, target.width, target.height, set()),
            )
            references[node].connections.add((room, c))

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
        self._drop_without_connections(rooms)
        if not rooms:
            raise ValueError("Rooms' list must have at least one room.")

        self.rooms = rooms
        self.current_room = self._spawn()

    def _drop_without_connections(self, rooms: list["Room"]) -> None:
        """Drops any room that does not have at least one connection."""
        for i in range(len(rooms)):
            if not rooms[i].connections:
                del rooms[i]

    def _spawn(self) -> "Room":
        """Chooses the closest room to (0, 0)."""
        best = self.rooms[0]

        for room in self.rooms:
            if room.x < best.x and room.y < best.y:
                best = room

        return best


def render(self) -> list[str]:
    """Renders the current room."""
    return self.current_room.cells_to_str()


class CellKind(StrEnum):
    """Cell representation for non-empty cells."""

    Wall = "█"
    Portal = ":"
    DimensionalPortal = ">"


@dataclass(slots=True)
class Cell:
    """Represents a non-empty cell in a room."""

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
        connections: set[tuple["Room", Connection]],
    ):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.connections = connections

        self.cells = self._build_cells()

    @property
    def center(self) -> tuple[int, int]:
        """Rooms absolute center position."""
        return (self.x + self.width // 2, self.y + self.height // 2)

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

    def init_connections(self, max_size: int) -> None:
        """Initializates connections between rooms using overlapping walls."""
        for target, conn in self.connections:
            if conn.direction in (Direction.UP, Direction.DOWN):
                new_a = conn.a - self.x
                new_b = conn.b - self.x

                distance = new_b - new_a

                if distance > max_size:
                    rest = distance - max_size
                    mid = rest // 2

                    new_a += mid
                    new_b -= rest - mid

                idx = 0 if conn.direction == Direction.UP else -1
                cell = self.cells[idx]

                for i in range(new_a, new_b):
                    cell[i] = Cell(CellKind.Portal, target)

            else:
                new_a = conn.a - self.y
                new_b = conn.b - self.y

                distance = new_b - new_a

                if distance > max_size:
                    rest = distance - max_size
                    new_a += rest // 2
                    new_b -= rest // 2

                idx = 0 if conn.direction == Direction.RIGHT else -1

                for cell in self.cells[new_a:new_b]:
                    cell[idx] = Cell(CellKind.Portal, target)

    def cells_to_str(self) -> list[str]:
        """Parses current cells to str."""
        rows = [[e.kind if e else " " for e in row] for row in self.cells]
        rows = ["".join(row) for row in rows]
        return rows

    def collides(self, x: int, y: int) -> Cell | None:
        """Returns the colliding object."""
        return self.cells[y - self.y][x - self.x]
