from world import BSP, Room, clamp


class State:
    """Dummy class for game state."""

    def __init__(self, world: BSP, player: list[int]):
        self.world = world
        self._current_room = next(iter(world.connections))
        self._player = list(self.clamp_into_room(*player))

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

    @property
    def player(self) -> list[int]:
        return self._player

    def player_move(self, x: int = 0, y: int = 0):
        new_x, new_y = list(
            self.clamp_into_room(self.player[0] + x, self.player[1] + y)
        )

        if not self.current_room.collides(new_x, new_y):
            self._player = [new_x, new_y]
