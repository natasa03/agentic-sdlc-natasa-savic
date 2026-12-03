"""Obstacle Service — checks whether a position is blocked by an obstacle."""


def check_obstacle(grid_id, x, y, table):
    """Return whether the position (x, y) on *grid_id* is free to enter.

    Returns:
        ``{"allowed": True}`` when no obstacle is stored at the position.
        ``{"allowed": False, "reason": "obstacle"}`` when one is.
    """
    item = table.get_item(f"GRID#{grid_id}", f"OBSTACLE#{x}#{y}")
    if item is not None:
        return {"allowed": False, "reason": "obstacle"}
    return {"allowed": True}
