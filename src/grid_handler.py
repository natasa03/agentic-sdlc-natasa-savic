"""Grid Handler — entry point for PUT /grids/{gridId}."""

import json


def handle(event, save_grid):
    grid_id = event["pathParameters"]["gridId"]
    body = json.loads(event["body"])
    save_grid(grid_id, body["width"], body["height"], body["obstacles"])
