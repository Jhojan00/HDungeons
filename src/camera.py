from src.buffer import build_buffer, project_buffers
from src.state import State


class Camera:
    """Handles rooms and entities rendering to strings."""

    def __init__(self, state: State, width: int, height: int, player_symbol: str = "@"):
        self.width = width
        self.height = height
        self.state = state
        self.player_symbol = player_symbol

        self._x = 0
        self._y = 0

    def _update_pos(self):
        """Updates camera position to center the player."""
        self._x = self.state.player.x - self.width // 2
        self._y = self.state.player.y - self.height // 2

    def render_room(self, viewport: list[str]):
        """Renders the current room using the overlapping points."""
        room = self.state.current_room
        cells = room.cells_to_str()

        project_buffers(
            viewport,
            self._x,
            self._y,
            self.width,
            self.height,
            cells,
            room.x,
            room.y,
            room.width,
            room.height,
        )

    def render_player(self, viewport: list[str]) -> None:
        """Renders the player."""
        x, y = self.state.player.x, self.state.player.y
        x -= self._x
        y -= self._y

        viewport[y] = viewport[y][:x] + self.player_symbol + viewport[y][x + 1 :]

    def render_decorations(self, viewport: list[str]) -> None:
        """Adds simple decoration to the viewport"""
        for i in range(len(viewport)):
            viewport[i] = "║" + viewport[i][1:-2] + "║"
            if i in (len(viewport) - 1, 0):
                viewport[i] = len(viewport[i]) * "═"

            if i == 0:
                viewport[i] = "╔" + viewport[i][1:-1] + "╗"

            elif i == len(viewport) - 1:
                viewport[i] = "╚" + viewport[i][1:-1] + "╝"

    def render(self) -> list[str]:
        self._update_pos()
        viewport = build_buffer(self.width, self.height)
        self.render_room(viewport)
        self.render_player(viewport)
        self.render_decorations(viewport)

        return viewport
