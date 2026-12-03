"""Tests for the Grid Handler (GRID-BE-001.1, GRID-BE-001.4)."""

import json

from src.grid_handler import handle
from src.grid_repository import GridWriteError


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


# ---------------------------------------------------------------------------
# GRID-BE-001.4-S1 (handler side)
# ---------------------------------------------------------------------------


def test_grid_be_001_4_s1_handler_returns_500_without_stack_trace():
    """GRID-BE-001.4-S1 (handler side)"""
    # GIVEN an API Gateway proxy event with gridId="grid-1" and body
    # {"width": 5, "height": 5, "obstacles": [{"x": 2, "y": 3}]}, and
    # save_grid raises GridWriteError (simulating a DynamoDB failure)
    event = {
        "pathParameters": {"gridId": "grid-1"},
        "body": json.dumps({"width": 5, "height": 5, "obstacles": [{"x": 2, "y": 3}]}),
    }

    def failing_save_grid(grid_id, width, height, obstacles):
        raise GridWriteError("Failed to write grid")

    # WHEN the Grid Handler processes the error
    result = handle(event, failing_save_grid)

    # THEN the Grid Handler returns HTTP 500 Internal Server Error with body
    # {"error": "Internal error"}
    assert result["statusCode"] == 500
    assert json.loads(result["body"]) == {"error": "Internal error"}
    # AND no stack trace appears in the response body
    assert "Traceback" not in result["body"]
