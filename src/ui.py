from buffer import build_buffer, project_buffers, write_into_buffer
from camera import Camera
from state import State


class UI:
    """Handles screen rendering and HUD updates.

    Attributes:
        buffer: Buffer of size screen_width * screen_height,
            printed to the screen each frame.
    """

    def __init__(
        self, state: State, camera: Camera, screen_width: int, screen_height: int
    ):
        if camera.width > screen_width or camera.height > screen_height:
            raise ValueError("Camera cannot be bigger than the screen.")

        self.state = state
        self.camera = camera
        self.screen_width = screen_width
        self.screen_height = screen_height

        self.buffer = build_buffer(self.screen_width, self.screen_height)

    def hud(self) -> list[str]:
        hud_buffer = build_buffer(
            self.screen_width - self.camera.width, self.screen_height
        )

        player = self.state.player

        write_into_buffer("=== Stats ===", hud_buffer)
        write_into_buffer(f"Name: {player.name}", hud_buffer, 1)
        write_into_buffer(f"Souls: {player.souls}", hud_buffer, 2)
        write_into_buffer(f"Sanity: -{player.sanity}", hud_buffer, 3)
        write_into_buffer(f"Seed: {self.state.seed}", hud_buffer, 4)
        write_into_buffer(f"Depth: {self.state.depth}", hud_buffer, 5)

        write_into_buffer("=== Controls ===", hud_buffer, 8)
        write_into_buffer("(q) Exit", hud_buffer, 9)
        write_into_buffer("(w) Move up", hud_buffer, 10)
        write_into_buffer("(a) Move left", hud_buffer, 11)
        write_into_buffer("(s) Move down", hud_buffer, 12)
        write_into_buffer("(d) Move right", hud_buffer, 13)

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
