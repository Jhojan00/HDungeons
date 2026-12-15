import random
import secrets
from collections.abc import Callable

from src.generation import clamp
from src.player import Player
from src.world import CellKind, Room, create_new_world


class State:
    """Central Game state."""

    def __init__(
        self,
        player: Player,
        world_width: int,
        world_height: int,
        world_min_width: int,
        world_min_height: int,
        soul_prob: float = 0.003,
        your_soul_prob: float = 0.1,
        seed: int | None = None,
        on_change_world: Callable | None = None,
        on_sould_found: Callable | None = None,
    ):
        if seed is None:
            seed = secrets.randbits(32)

        self.seed = seed

        self.world_width = world_width
        self.world_height = world_height
        self.world_min_width = world_min_width
        self.world_min_height = world_min_height
        self.soul_prob = soul_prob
        self.your_soul_prob = your_soul_prob
        self.on_change_world = on_change_world
        self.on_sould_found = on_sould_found

        self._player = player

        self.depth = 1

    def init(self):
        """Initializates the global state; mandatory for world generation."""
        self.rng = random.Random(self.seed)

        self.world = create_new_world(
            0,
            0,
            self.world_width,
            self.world_height,
            self.world_min_width,
            self.world_min_height,
            self.rng,
            self.soul_prob,
            self.your_soul_prob,
        )

        self._player.set_pos(*self.current_room.center)

    @property
    def current_room(self) -> Room:
        return self.world.current_room

    def change_room(self, room: Room):
        """Change the current room to another, locating it in a logical position."""
        self.world.current_room = room
        self._player.set_pos(*self.current_room.center)

    def change_world(self) -> None:
        self.world = create_new_world(
            0,
            0,
            self.world_width + self.player.sanity,
            self.world_height + self.player.sanity // 2,
            self.world_min_width + self.player.sanity // 8,
            self.world_min_height + self.player.sanity // 10,
            self.rng,
            self.soul_prob,
            self.your_soul_prob,
        )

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

            case CellKind.DimensionalPortal:
                self.player.sanity += self.rng.randint(0, 20)
                self.depth += 1

                if self.on_change_world:
                    self.on_change_world()

                self.change_world()

            case CellKind.Soul:
                self.player.souls += 1
                collides.value[0][collides.value[1]] = None
                self._player.set_pos(new_x, new_y)

            case CellKind.YourSoul:
                collides.value[0][collides.value[1]] = None
                if self.on_sould_found:
                    self.on_sould_found()
                self._player.set_pos(new_x, new_y)
