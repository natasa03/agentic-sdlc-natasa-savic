"""End-to-end tests for COMMAND-STORY-002: invalid command string rejected."""

import json

from src.app import build_app
from src.in_memory_table import InMemoryTable

# ---------------------------------------------------------------------------
# COMMAND-STORY-002-S1
# ---------------------------------------------------------------------------


def test_command_story_002_s1_invalid_char_mid_string_rejected():
    """COMMAND-STORY-002-S1"""
    # GIVEN a valid JWT is present in the Authorization header —
    # JWT validation is performed by API Gateway and is not verifiable locally.

    # AND grid-1 exists in the table with width=5, height=5, no obstacles
    # AND rover-1 exists at x=0, y=0, heading="N" on grid-1
    table = InMemoryTable()
    app = build_app(table)

    grid_response = app["put_grid"](
        {
            "pathParameters": {"gridId": "grid-1"},
            "body": json.dumps({"width": 5, "height": 5, "obstacles": []}),
        }
    )
    assert grid_response["statusCode"] == 200

    rover_response = app["put_rover"](
        {
            "pathParameters": {"roverId": "rover-1"},
            "body": json.dumps({"gridId": "grid-1", "x": 0, "y": 0, "heading": "N"}),
        }
    )
    assert rover_response["statusCode"] == 200

    # AND the request body is {"commands": "MXRM"}
    # WHEN POST /rovers/rover-1/commands is called
    response = app["post_commands"](
        {
            "pathParameters": {"roverId": "rover-1"},
            "body": json.dumps({"commands": "MXRM"}),
        }
    )

    # THEN the response status is 400 Bad Request
    assert response["statusCode"] == 400

    # AND the response body is {"error": "Invalid command 'X' at position 2"}
    assert json.loads(response["body"]) == {
        "error": "Invalid command 'X' at position 2"
    }

    # AND no write occurred: the stored ROVER#rover-1 STATE item
    # is still at its starting x, y and heading
    state = table.get_item("ROVER#rover-1", "STATE")
    assert state["x"] == 0
    assert state["y"] == 0
    assert state["heading"] == "N"


# ---------------------------------------------------------------------------
# COMMAND-STORY-002-S2
# ---------------------------------------------------------------------------


def test_command_story_002_s2_single_invalid_char_at_position_1_rejected():
    """COMMAND-STORY-002-S2"""
    # GIVEN a valid JWT is present in the Authorization header —
    # JWT validation is performed by API Gateway and is not verifiable locally.

    # AND rover-1 exists in the table at a known position on grid-1
    table = InMemoryTable()
    app = build_app(table)

    grid_response = app["put_grid"](
        {
            "pathParameters": {"gridId": "grid-1"},
            "body": json.dumps({"width": 5, "height": 5, "obstacles": []}),
        }
    )
    assert grid_response["statusCode"] == 200

    rover_response = app["put_rover"](
        {
            "pathParameters": {"roverId": "rover-1"},
            "body": json.dumps({"gridId": "grid-1", "x": 0, "y": 0, "heading": "N"}),
        }
    )
    assert rover_response["statusCode"] == 200

    # AND the request body is {"commands": "X"}
    # WHEN POST /rovers/rover-1/commands is called
    response = app["post_commands"](
        {
            "pathParameters": {"roverId": "rover-1"},
            "body": json.dumps({"commands": "X"}),
        }
    )

    # THEN the response status is 400 Bad Request
    assert response["statusCode"] == 400

    # AND the response body is {"error": "Invalid command 'X' at position 1"}
    assert json.loads(response["body"]) == {
        "error": "Invalid command 'X' at position 1"
    }

    # AND no write occurred: the stored ROVER#rover-1 STATE item
    # is still at its starting x, y and heading
    state = table.get_item("ROVER#rover-1", "STATE")
    assert state["x"] == 0
    assert state["y"] == 0
    assert state["heading"] == "N"
