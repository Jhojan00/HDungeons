import state
from player import Player
from state import State
from world import BSP, connections_to_world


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

    def create_viewport(self) -> list[str]:
        """Creates a new viewport with the stored width and height."""
        return [" " * self.width for _ in range(self.height)]

    def render_room(self, viewport: list[str]):
        """Renders the current room using the overlapping points."""
        cells = self.state.current_room.cells_to_str()

        rx1 = self.state.current_room.x
        ry1 = self.state.current_room.y
        rx2 = self.state.current_room.x + self.state.current_room.width
        ry2 = self.state.current_room.y + self.state.current_room.height

        x1 = self._x
        y1 = self._y
        x2 = self._x + self.width
        y2 = self._y + self.height

        # Overlapping points.
        xl = max(x1, rx1)
        xr = min(x2, rx2)
        yb = max(y1, ry1)
        yt = min(y2, ry2)

        for y_pos in range(yb, yt):
            lpadding = " " * (xl - x1)
            content = cells[y_pos - ry1][xl - rx1 : xr - rx1]
            rpadding = " " * (len(viewport[y_pos - y1]) - len(lpadding) - len(content))

            viewport[y_pos - y1] = lpadding + content + rpadding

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

    def render(self) -> str:
        self._update_pos()
        viewport = self.create_viewport()
        self.render_room(viewport)
        self.render_player(viewport)
        self.render_decorations(viewport)

        return "\n".join(viewport)


if __name__ == "__main__":
    import blessed

    term = blessed.Terminal()

    rwg = BSP(0, 0, 300, 100, 40, 20)
    rwg.init()
    conns = rwg.connect()
    world = connections_to_world(conns)

    state = State(world, Player(10, 10))
    camera = Camera(state, 120, 30)

    with term.cbreak(), term.hidden_cursor():
        print(term.home + term.clear)
        while (k := term.inkey(1 / 20)) != "q":
            print(term.clear)

            print(camera.render())

            if k.name == "KEY_UP":
                state.player_move(y=-1)

            if k.name == "KEY_DOWN":
                state.player_move(y=1)

            if k.name == "KEY_LEFT":
                state.player_move(-1)

            if k.name == "KEY_RIGHT":
                state.player_move(1)
