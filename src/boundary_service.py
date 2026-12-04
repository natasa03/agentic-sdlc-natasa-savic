"""Boundary Service — pure function for checking whether a position is within a grid."""


def check_boundary(x: int, y: int, width: int, height: int) -> dict:
    """Return whether position (x, y) lies within a grid of the given dimensions.

    Valid cells are x in 0..width-1 and y in 0..height-1.

    Args:
        x: column coordinate.
        y: row coordinate.
        width: number of columns.
        height: number of rows.

    Returns:
        ``{"allowed": True}`` when the position is in bounds.
        ``{"allowed": False, "reason": "boundary"}`` when it is not.
    """
    if 0 <= x < width and 0 <= y < height:
        return {"allowed": True}
    return {"allowed": False, "reason": "boundary"}
