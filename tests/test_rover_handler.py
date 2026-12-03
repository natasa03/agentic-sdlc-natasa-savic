"""Tests for the Rover Handler — ROVER-BE-001.1, ROVER-BE-001.3, ROVER-BE-002.1."""

import json

from src.rover_handler import execute, handle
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


# ---------------------------------------------------------------------------
# ROVER-BE-002.1-S1
# ---------------------------------------------------------------------------


def test_rover_be_002_1_s1_well_formed_payload_routed_and_status_ok_added():
    """ROVER-BE-002.1-S1"""
    # GIVEN the invoke payload is {"roverId": "rover-1", "commands": ["M", "M"]}
    # and get_rover("rover-1", table) returns the stored state
    # and the Movement Service returns {"x": 0, "y": 2, "heading": "N"}

    movement_calls = []
    save_calls = []

    def fake_get_rover(rover_id, table):
        return {
            "PK": "ROVER#rover-1",
            "SK": "STATE",
            "gridId": "grid-1",
            "x": 0,
            "y": 0,
            "heading": "N",
        }

    def fake_apply_commands(state, commands):
        movement_calls.append((state, commands))
        return {"x": 0, "y": 2, "heading": "N"}

    def fake_save_rover(rover_id, grid_id, x, y, heading, table):
        save_calls.append((rover_id, grid_id, x, y, heading))

    payload = {"roverId": "rover-1", "commands": ["M", "M"]}

    # WHEN the Rover Handler processes the payload
    result = execute(
        payload, fake_get_rover, fake_apply_commands, fake_save_rover, table=None
    )

    # THEN the handler calls the Movement Service with the stored state and commands
    assert movement_calls == [({"x": 0, "y": 0, "heading": "N"}, ["M", "M"])]

    # AND the handler calls save_rover with the stored gridId and new values
    assert save_calls == [("rover-1", "grid-1", 0, 2, "N")]

    # AND the returned dict is {"x": 0, "y": 2, "heading": "N", "status": "OK"}
    assert result == {"x": 0, "y": 2, "heading": "N", "status": "OK"}


# ---------------------------------------------------------------------------
# ROVER-BE-002.1-S2
# ---------------------------------------------------------------------------


def test_rover_be_002_1_s2_rover_not_found_returns_error_no_save():
    """ROVER-BE-002.1-S2"""
    # GIVEN the invoke payload is {"roverId": "rover-99", "commands": ["M"]}
    # and get_rover("rover-99", table) returns None

    put_calls = []

    def fake_get_rover(rover_id, table):
        return None

    def fake_apply_commands(state, commands):  # pragma: no cover
        raise AssertionError("apply_commands should not be called")

    def fake_save_rover(rover_id, grid_id, x, y, heading, table):
        put_calls.append((rover_id,))

    payload = {"roverId": "rover-99", "commands": ["M"]}

    # WHEN the Rover Handler processes the payload
    result = execute(
        payload, fake_get_rover, fake_apply_commands, fake_save_rover, table=None
    )

    # THEN the returned dict is {"error": "Rover rover-99 not found"}
    assert result == {"error": "Rover rover-99 not found"}

    # AND no put_item call is made
    assert put_calls == []
