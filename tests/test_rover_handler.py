"""Tests for the Rover Handler — ROVER-BE-001.1, ROVER-BE-001.3."""

import json

from src.rover_handler import handle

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
