class Player:
    def __init__(self, x: int, y: int, symbol: str = "♙"):
        self.x = x
        self.y = y
        self.symbol = symbol

    def set_pos(self, x: int, y: int):
        self.x = x
        self.y = y
