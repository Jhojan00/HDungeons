import time

from blessed import Terminal

from src.buffer import build_buffer, project_buffers, write_into_buffer
from src.camera import Camera
from src.state import State


class UI:
    """Handles screen rendering and HUD updates.

    Attributes:
        buffer: Buffer of size screen_width * screen_height,
            printed to the screen each frame.
    """

    def __init__(
        self,
        state: State,
        camera: Camera,
        screen_width: int,
        screen_height: int,
    ):
        if camera.width > screen_width or camera.height > screen_height:
            raise ValueError("Camera cannot be bigger than the screen.")

        self.state = state
        self.camera = camera
        self.screen_width = screen_width
        self.screen_height = screen_height

        self.buffer = build_buffer(self.screen_width, self.screen_height)

    def hud(self) -> list[str]:
        """Renders the HUD information."""
        hud_buffer = build_buffer(
            self.screen_width - self.camera.width, self.screen_height
        )

        player = self.state.player

        info = f"""=== Stats ===
Name: {player.name}
Souls: {player.souls}
Sanity: -{player.sanity}
Seed: {self.state.seed}
Depth: {self.state.depth}

=== Controls ===
(q) Exit
(w) Move up
(a) Move left
(s) Move down
(d) Move right

=== Items ===
(o) Souls
(%) Your soul
"""
        for i, line in enumerate(info.split("\n")):
            write_into_buffer(line, hud_buffer, i)

        return hud_buffer

    def render(self) -> str:
        """Triggers an entire screen rendering."""

        project_buffers(  # Camera projection.
            self.buffer,
            0,
            0,
            self.screen_width,
            self.screen_height,
            self.camera.render(),
            0,
            0,
            self.camera.width,
            self.camera.height,
        )

        project_buffers(
            self.buffer,
            0,
            0,
            self.screen_width,
            self.screen_height,
            self.hud(),
            self.camera.width + 1,
            0,
            self.screen_width - self.camera.width,
            self.screen_height,
        )

        result = "\n".join(self.buffer)

        self.buffer = build_buffer(self.screen_width, self.screen_height)

        return result

    def print_centered(self, term: Terminal, buffer: list[str]):
        """Prints a text in the middle of the screen."""
        height = len(buffer) // 2
        height = term.height // 2 - height

        if height <= 0:
            height = term.height // 2

        with term.location(y=height):
            centered = [term.center(line) for line in buffer]
            print("".join(centered), flush=True)

    def print_scene(self, term: Terminal, buffer: list[str], duration: float = 0.1):
        """Prints an animated text scene."""
        printed = []
        print(term.home + term.clear)

        for line in buffer:
            printed.append("")
            for c in line:
                printed[-1] += c
                self.print_centered(term, printed)
                time.sleep(duration)

        time.sleep(duration * 2)

    def force_resolution(self, term: Terminal, padding: int = 5) -> None:
        """Forces the terminal to be bigger thant the ui."""
        last_size = (-1, -1)
        while (
            term.width < self.screen_width + padding
            or term.height < self.screen_height + padding
        ):
            size = (term.width, term.height)

            if size != last_size:
                last_size = size

                print(term.clear)
                buffer = [
                    "Terminal size too small:",
                    f"Width: {term.width} Height: {term.height}",
                    "",
                    "Terminal size required:",
                    f"Width: {self.screen_width} Height: {self.screen_height}",
                ]
                self.print_centered(term, buffer)
