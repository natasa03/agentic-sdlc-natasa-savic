"""Grid Handler — entry point for PUT /grids/{gridId}."""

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
