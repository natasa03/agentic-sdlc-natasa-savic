"""Tests for the Rover Handler — ROVER-BE-001.1, ROVER-BE-001.3."""

import json

from src.rover_handler import handle
from src.rover_repository import RoverWriteError

# ---------------------------------------------------------------------------
# ROVER-BE-001.1-S1
# ---------------------------------------------------------------------------


def test_rover_be_001_1_s1_well_formed_request_is_parsed_and_forwarded():
    """ROVER-BE-001.1-S1"""
    # GIVEN an API Gateway proxy event with roverId="rover-1" and the body
    # { "gridId": "grid-1", "x": 0, "y": 0, "heading": "N" }
    # (body field names from rover.md Assumption 3; roverId from ch 5 §5.3)
    calls = []

    def fake_save_rover(rover_id, grid_id, x, y, heading):
        calls.append((rover_id, grid_id, x, y, heading))

    event = {
        "pathParameters": {"roverId": "rover-1"},
        "body": json.dumps({"gridId": "grid-1", "x": 0, "y": 0, "heading": "N"}),
    }

    # WHEN the Rover Handler is invoked
    handle(event, fake_save_rover)

    # THEN the handler extracts roverId="rover-1", gridId="grid-1",
    # x=0, y=0, heading="N" without error
    # AND calls the Rover Repository with those values
    assert calls == [("rover-1", "grid-1", 0, 0, "N")]


# ---------------------------------------------------------------------------
# ROVER-BE-001.3-S1 (handler side)
# ---------------------------------------------------------------------------


def test_rover_be_001_3_s1_handler_returns_500_without_stack_trace():
    """ROVER-BE-001.3-S1 (handler side)"""

    # GIVEN the Rover Repository raises RoverWriteError (simulating a
    # PutItem infrastructure failure)
    def fake_save_rover(rover_id, grid_id, x, y, heading):
        raise RoverWriteError("storage unavailable")

    event = {
        "pathParameters": {"roverId": "rover-1"},
        "body": json.dumps({"gridId": "grid-1", "x": 0, "y": 0, "heading": "N"}),
    }

    # WHEN the Rover Handler processes the error
    response = handle(event, fake_save_rover)

    # THEN the Rover Handler returns HTTP 500 Internal Server Error
    assert response["statusCode"] == 500

    # AND the body is {"error": "Internal error"}
    assert json.loads(response["body"]) == {"error": "Internal error"}

    # AND no stack trace appears in the response body
    assert "Traceback" not in response["body"]
