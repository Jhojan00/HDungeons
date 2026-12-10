import blessed

from camera import Camera
from generation import BSP
from player import Player
from state import State
from ui import UI
from world import connections_to_world

# === BSP Parameters ===
SEED = 1
BSP_WIDTH = 1000
BSP_HEIGHT = 300
BSP_MIN_WIDTH = 50
BSP_MIN_HEIGHT = 20


# === Rendering Parameters ===
SCREEN_WIDTH = 120
SCREEN_HEIGHT = 40
FRAME_DURATION = 1 / 20


def force_resolution(term: blessed.Terminal) -> None:
    last_size = (-1, -1)
    while term.width < SCREEN_WIDTH or term.height < SCREEN_HEIGHT:
        size = (term.width, term.height)

        if size != last_size:
            last_size = size

            print(term.clear)
            buffer = []

            buffer.append("Terminal size too small:")
            buffer.append(f"Width: {term.width} Height: {term.height}")

            buffer.append("")

            buffer.append("Terminal size required:")
            buffer.append(f"Width: {SCREEN_WIDTH} Height: {SCREEN_HEIGHT}")

            with term.location(y=size[1] // 2):
                print("".join([term.center(line) for line in buffer]), flush=True)


def main() -> None:
    """Game loop."""

    bsp = BSP(0, 0, BSP_WIDTH, BSP_HEIGHT, BSP_MIN_WIDTH, BSP_MIN_HEIGHT, SEED)
    bsp.init()

    player = Player()
    world = connections_to_world(bsp.connect())
    state = State(world, player)
    camera = Camera(state, round(SCREEN_WIDTH * 0.8), round(SCREEN_HEIGHT * 0.8))
    ui = UI(state, camera, SCREEN_WIDTH - 5, SCREEN_HEIGHT - 5)

    term = blessed.Terminal()
    term.set_window_title("HDungeons")

    print(term.home + term.clear)

    with term.cbreak(), term.hidden_cursor():
        while (k := term.inkey(FRAME_DURATION)) != "q":
            force_resolution(term)

            if k == "w":
                state.player_move(y=-1)

            if k == "s":
                state.player_move(y=1)

            if k == "a":
                state.player_move(-1)

            if k == "d":
                state.player_move(1)

            print(term.home, flush=True)
            print(ui.render(), flush=True)


if __name__ == "__main__":
    main()
