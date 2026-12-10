class Player:
    """Player properties."""

    def __init__(self, x: int = 0, y: int = 0, name: str = "Hanred"):
        self.x = x
        self.y = y
        self.name = name

        self.souls = 0
        self.sanity = -1

    def set_pos(self, x: int, y: int):
        self.x = x
        self.y = y
