import sys

import blessed

from src.camera import Camera
from src.player import Player
from src.state import State
from src.ui import UI

# === BSP Parameters ===
SEED = None
BSP_WIDTH = 350
BSP_HEIGHT = 80
BSP_MIN_WIDTH = 50
BSP_MIN_HEIGHT = 20


# === Rendering Parameters ===
SCREEN_WIDTH = 120
SCREEN_HEIGHT = 40
FRAME_DURATION = 1 / 20

# === World Parameters ===
SOUL_PROB = 0.003  # Souls per room.
YOUR_SOUL_PROB = 0.15  # Player's soul in a world.


# === Dimensional Messages ===
SKIP_INTRO = False
INTRO = [
    "Old man:",
    "",
    "> Welcome to hell...",
    "> This is all you deserve, ",
    "> ...",
    "> Did you think you could take her?",
    "> Did you think she was going to be yours?",
    "> What a moron!",
    "> ...",
    "> Your only hope is to find YOUR SOUL (%)",
    "> I hope one day you can find it.",
    "",
]
MESSAGES = [
    '"This is pointless"',
    '"You are not enough"',
    '"Why do you keep trying?"',
    '"You are misserable"',
    '"It\'s all your fault"',
    '"This could\'ve been different"',
    '"Nobody is coming to save you"',
    '"You always ruin everything"',
    '"Look at what you\'ve become"',
    '"They were right about you"',
    '"Nothing you do ever changes anything"',
    '"You can\'t outrun your past"',
    '"Why bother starting if you know how it ends?"',
    '"Everyone else moved on without you"',
    '"You\'re just pretending to be strong"',
]
WIN_MESSAGE = [
    "",
    "Old man:",
    "> You got your soul back!",
    "> Maybe you deserve her love",
    "> But she doesn't deserve yours...",
    "",
    "> Don't get destroyed again...",
    "",
]


def end_game(ui: UI, term: blessed.Terminal):
    ui.print_scene(term, WIN_MESSAGE)
    sys.exit(0)


def main() -> None:
    """Game loop."""

    player = Player()
    state = State(
        player,
        BSP_WIDTH,
        BSP_HEIGHT,
        BSP_MIN_WIDTH,
        BSP_MIN_HEIGHT,
        SOUL_PROB,
        YOUR_SOUL_PROB,
        SEED,
    )
    camera = Camera(state, round(SCREEN_WIDTH * 0.8), round(SCREEN_HEIGHT * 0.8))
    ui = UI(state, camera, SCREEN_WIDTH - 5, SCREEN_HEIGHT - 5)

    term = blessed.Terminal()
    term.set_window_title("HDungeons")

    state.on_change_world = lambda: ui.print_scene(term, [state.rng.choice(MESSAGES)])
    state.on_sould_found = lambda: end_game(ui, term)

    print(term.home + term.clear)
    with term.cbreak(), term.hidden_cursor():
        state.init()
        if not SKIP_INTRO:
            ui.print_scene(term, INTRO)

        while (k := term.inkey(FRAME_DURATION)) != "q":
            ui.force_resolution(term)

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
