def project_buffers(
    base_buffer: list[str],
    base_x: int,
    base_y: int,
    base_width: int,
    base_height: int,
    target_buffer: list[str],
    target_x: int,
    target_y: int,
    target_width: int,
    target_height: int,
) -> None:
    """Projects target_buffer into base_buffer using overlapping points."""

    bx1 = base_x
    bx2 = base_x + base_width
    by1 = base_y
    by2 = base_y + base_height

    tx1 = target_x
    tx2 = target_x + target_width
    ty1 = target_y
    ty2 = target_y + target_height

    # Overlapping points.
    xl = max(bx1, tx1)
    xr = min(bx2, tx2)
    yb = max(by1, ty1)
    yt = min(by2, ty2)

    for y_pos in range(yb, yt):
        lpadding = base_buffer[y_pos - by1][: xl - bx1]
        content = target_buffer[y_pos - ty1][xl - tx1 : xr - tx1]
        rpadding = base_buffer[y_pos - by1][xr - bx1 :]

        base_buffer[y_pos - by1] = lpadding + content + rpadding


def build_buffer(width: int, height: int) -> list[str]:
    """Creates a new buffer of width*height dimensions."""
    return [" " * width for _ in range(height)]


def write_into_buffer(text: str, buffer: list[str], row: int = 0) -> None:
    """Writes a text into a buffer, truncates if not enough space."""
    length = len(buffer)

    if row >= length:
        raise ValueError("Buffer/Screen is too small to draw a text.")

    if len(text) > len(buffer[row]):
        text = text[: len(buffer[row])]

    buffer[row] = text
