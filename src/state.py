from player import Player
from world import BSP, CellKind, Room, clamp


class State:
    """Game state."""

    def __init__(self, world: BSP, player: Player):
        self.world = world
        self._current_room = world.left_most()
        self._player = player

        self._player.set_pos(*self.clamp_into_room(self._player.x, self._player.y))

    def clamp_into_room(self, x: int, y: int) -> tuple[int, int]:
        x = clamp(
            self.current_room.x + 1,
            self.current_room.x + self.current_room.width - 2,
            x,
        )
        y = clamp(
            self.current_room.y + 1,
            self.current_room.y + self.current_room.height - 2,
            y,
        )

        return x, y

    @property
    def current_room(self) -> Room:
        return self._current_room.value

    def change_room(self, node: BSP):
        self._current_room = node
        player_x, player_y = self.clamp_into_room(10, 10)
        self._player.set_pos(player_x, player_y)

    @property
    def player(self) -> Player:
        return self._player

    def player_move(self, x: int = 0, y: int = 0):
        new_x, new_y = self.player.x + x, self.player.y + y
        new_x, new_y = self.clamp_into_room(new_x, new_y)

        collides = self.current_room.collides(new_x, new_y)

        if collides is None:
            self._player.set_pos(new_x, new_y)
            return

        match collides.kind:
            case CellKind.Wall:
                return
            case CellKind.Portal:
                self._player.set_pos(new_x, new_y)
                self.change_room(collides.value)
