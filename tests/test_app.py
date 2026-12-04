"""Composition-root test — src/app.py build_app()."""

import json

from src.app import build_app
from src.in_memory_table import InMemoryTable


def test_app_full_flow_grid_rover_commands():
    """build_app wires all three handlers; full flow returns correct responses."""
    # GIVEN a fresh in-memory table
    table = InMemoryTable()
    app = build_app(table)

    # WHEN put_grid is called for grid-1 (5x5, no obstacles)
    grid_event = {
        "pathParameters": {"gridId": "grid-1"},
        "body": json.dumps({"width": 5, "height": 5, "obstacles": []}),
    }
    grid_response = app["put_grid"](grid_event)

    # AND put_rover is called for rover-1 at (0, 0) heading N on grid-1
    rover_event = {
        "pathParameters": {"roverId": "rover-1"},
        "body": json.dumps({"gridId": "grid-1", "x": 0, "y": 0, "heading": "N"}),
    }
    rover_response = app["put_rover"](rover_event)

    # AND post_commands is called for rover-1 with "MMRM"
    commands_event = {
        "pathParameters": {"roverId": "rover-1"},
        "body": json.dumps({"commands": "MMRM"}),
    }
    commands_response = app["post_commands"](commands_event)

    # THEN all three status codes are 200
    assert grid_response["statusCode"] == 200
    assert rover_response["statusCode"] == 200
    assert commands_response["statusCode"] == 200

    # AND the commands response body is {"x": 1, "y": 2, "heading": "E", "status": "OK"}
    assert json.loads(commands_response["body"]) == {
        "x": 1,
        "y": 2,
        "heading": "E",
        "status": "OK",
    }
