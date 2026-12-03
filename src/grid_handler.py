"""Grid Handler — entry point for PUT /grids/{gridId} and move-check invoke."""

import json

from src.grid_repository import GridWriteError


def handle(event, save_grid):
    grid_id = event["pathParameters"]["gridId"]
    body = json.loads(event["body"])
    try:
        save_grid(grid_id, body["width"], body["height"], body["obstacles"])
    except GridWriteError:
        return {"statusCode": 500, "body": json.dumps({"error": "Internal error"})}
    return {"statusCode": 200, "body": json.dumps({})}


def check_move(payload, get_grid, check_boundary, check_obstacle=None):
    """Return whether the requested position is reachable on the grid.

    Args:
        payload: dict with keys gridId, x, y.
        get_grid: callable(grid_id) -> CONFIG item dict or None.
        check_boundary: callable(x, y, width, height) -> decision dict.
        check_obstacle: optional callable(grid_id, x, y) -> decision
            dict, run only when the boundary check passes.

    Returns:
        Decision dict from the boundary check, or from the obstacle
        check when the boundary passes and a check_obstacle is given.
    """
    grid = get_grid(payload["gridId"])
    decision = check_boundary(payload["x"], payload["y"], grid["width"], grid["height"])
    if not decision["allowed"]:
        return decision
    if check_obstacle is not None:
        return check_obstacle(payload["gridId"], payload["x"], payload["y"])
    return decision
