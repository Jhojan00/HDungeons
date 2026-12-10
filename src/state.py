from generation import clamp
from player import Player
from world import CellKind, Room, World


class State:
    """Central Game state."""

    def __init__(self, world: World, player: Player):
        self.world = world
        self._player = player

        self._player.set_pos(*self.current_room.center)

    @property
    def current_room(self) -> Room:
        return self.world.current_room

    def change_room(self, room: Room):
        """Change the current room to another, locating it in a logical position."""
        self.world.current_room = room
        self._player.set_pos(*self.current_room.center)

    def clamp_into_room(self, x: int, y: int) -> tuple[int, int]:
        """Clamps some (x, y) position inside the current room."""
        x = clamp(
            self.current_room.x,
            self.current_room.x + self.current_room.width,
            x,
        )
        y = clamp(
            self.current_room.y,
            self.current_room.y + self.current_room.height,
            y,
        )

        return x, y

    @property
    def player(self) -> Player:
        return self._player

    def player_move(self, x: int = 0, y: int = 0):
        """Allows the player to move and collide."""
        new_x, new_y = self.clamp_into_room(self.player.x + x, self.player.y + y)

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

    def set_player_name(self, name: str):
        self.player.name = name[:10]
