"""End-to-end tests for COMMAND-STORY-001."""

import json

from src.command_service import build_handler

# ---------------------------------------------------------------------------
# In-memory Rover fake
# This fake mimics Rover Lambda and DynamoDB for local verification only.
# It applies L, R, and M commands to the stored state and returns the flat
# payload that the real Rover Lambda would return over a synchronous invoke.
# ---------------------------------------------------------------------------

_TURNS_LEFT = {"N": "W", "W": "S", "S": "E", "E": "N"}
_TURNS_RIGHT = {"N": "E", "E": "S", "S": "W", "W": "N"}
_MOVES = {"N": (0, 1), "E": (1, 0), "S": (0, -1), "W": (-1, 0)}


def make_fake_rover(store: dict):
    """Return an invoke_rover callable backed by the given in-memory store."""

    def invoke_rover(rover_id: str, commands: list[str]) -> dict:
        state = store.get(rover_id)
        if state is None:
            return {"error": f"Rover {rover_id} not found"}
        x, y, heading = state["x"], state["y"], state["heading"]
        for cmd in commands:
            if cmd == "L":
                heading = _TURNS_LEFT[heading]
            elif cmd == "R":
                heading = _TURNS_RIGHT[heading]
            elif cmd == "M":
                dx, dy = _MOVES[heading]
                x, y = x + dx, y + dy
        store[rover_id] = {**state, "x": x, "y": y, "heading": heading}
        return {"x": x, "y": y, "heading": heading, "status": "OK"}

    return invoke_rover


# ---------------------------------------------------------------------------
# COMMAND-STORY-001-S1
# ---------------------------------------------------------------------------


def test_command_story_001_s1_happy_path_rover_reaches_final_position():
    """COMMAND-STORY-001-S1"""
    # GIVEN a valid JWT is present in the Authorization header —
    # JWT validation is performed by API Gateway and is not verifiable locally.

    # AND rover-1 exists at (0, 0) heading "N" on grid-1 with no obstacles —
    # represented here by the in-memory store instead of DynamoDB.
    store = {"rover-1": {"x": 0, "y": 0, "heading": "N", "gridId": "grid-1"}}
    fake_rover = make_fake_rover(store)
    handler = build_handler(fake_rover)

    event = {
        "pathParameters": {"roverId": "rover-1"},
        "body": json.dumps({"commands": "MMRM"}),
    }

    # WHEN POST /rovers/rover-1/commands is called
    response = handler(event)

    # THEN the response status is 200 OK
    assert response["statusCode"] == 200

    # AND the response body is {"x": 1, "y": 2, "heading": "E", "status": "OK"}
    assert json.loads(response["body"]) == {
        "x": 1,
        "y": 2,
        "heading": "E",
        "status": "OK",
    }

    # AND the in-memory store (asserting in place of DynamoDB) has x=1, y=2, heading="E"
    assert store["rover-1"]["x"] == 1
    assert store["rover-1"]["y"] == 2
    assert store["rover-1"]["heading"] == "E"


# ---------------------------------------------------------------------------
# COMMAND-STORY-001-S2
# ---------------------------------------------------------------------------


def test_command_story_001_s2_rover_not_found_returns_404_and_writes_nothing():
    """COMMAND-STORY-001-S2"""
    # GIVEN a valid JWT is present in the Authorization header —
    # JWT validation is performed by API Gateway and is not verifiable locally.

    # AND no rover with id rover-99 exists —
    # represented here by an empty in-memory store instead of DynamoDB.
    store = {}
    store_before = dict(store)
    fake_rover = make_fake_rover(store)
    handler = build_handler(fake_rover)

    event = {
        "pathParameters": {"roverId": "rover-99"},
        "body": json.dumps({"commands": "M"}),
    }

    # WHEN POST /rovers/rover-99/commands is called
    response = handler(event)

    # THEN the response status is 404 Not Found
    assert response["statusCode"] == 404

    # AND the response body is {"error": "Rover rover-99 not found"}
    assert json.loads(response["body"]) == {"error": "Rover rover-99 not found"}

    # AND no DynamoDB write occurred —
    # asserted here as the in-memory store being unchanged from before the call.
    assert store == store_before
