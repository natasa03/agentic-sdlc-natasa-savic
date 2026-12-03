"""Tests for the Grid Handler (GRID-BE-001.1)."""

import json

from src.grid_handler import handle


def test_grid_be_001_1_s1_well_formed_request_is_parsed_and_forwarded():
    """GRID-BE-001.1-S1"""
    # GIVEN an API Gateway proxy event with gridId="grid-1" and body
    # {"width": 5, "height": 5, "obstacles": [{"x": 2, "y": 3}]}
    event = {
        "pathParameters": {"gridId": "grid-1"},
        "body": json.dumps({"width": 5, "height": 5, "obstacles": [{"x": 2, "y": 3}]}),
    }
    calls = []

    def recording_save_grid(grid_id, width, height, obstacles):
        calls.append((grid_id, width, height, obstacles))

    # WHEN the Grid Handler is invoked
    handle(event, recording_save_grid)

    # THEN the handler extracts gridId="grid-1", width=5, height=5,
    # obstacles=[{"x": 2, "y": 3}] and calls save_grid with those values
    assert calls == [("grid-1", 5, 5, [{"x": 2, "y": 3}])]
