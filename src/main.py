from camera import Camera
from generation import BSP
from player import Player
from state import State
from world import connections_to_world


def main() -> None:
    """Game loop."""
    bsp = BSP(0, 0, 1000, 300, 50, 20)
    bsp.init()

    player = Player()
    world = connections_to_world(bsp.connect())
    state = State(world, player)
    camera = Camera(state, 100, 30)

    render = camera.render()

    print(render)


if __name__ == "__main__":
    main()
