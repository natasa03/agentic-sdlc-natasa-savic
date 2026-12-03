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


def check_move(payload, get_grid, check_boundary):
    """Return whether the requested position is reachable on the grid.

    Args:
        payload: dict with keys gridId, x, y.
        get_grid: callable(grid_id) -> CONFIG item dict or None.
        check_boundary: callable(x, y, width, height) -> decision dict.

    Returns:
        Decision dict from the boundary (and later obstacle) check.
    """
    grid = get_grid(payload["gridId"])
    return check_boundary(payload["x"], payload["y"], grid["width"], grid["height"])
