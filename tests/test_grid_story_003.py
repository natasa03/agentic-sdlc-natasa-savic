"""End-to-end tests for GRID-STORY-003: rover stops before an obstacle."""

import json

from src.app import build_app
from src.in_memory_table import InMemoryTable

# ---------------------------------------------------------------------------
# GRID-STORY-003-S1
# ---------------------------------------------------------------------------


def test_grid_story_003_s1_move_blocked_by_obstacle_stops_at_last_safe_position():
    """GRID-STORY-003-S1"""
    # GIVEN a valid JWT is present in the Authorization header —
    # JWT validation is performed by API Gateway and is not verifiable locally.

    # AND grid-1 exists with width=5, height=5 and obstacle at (0, 2)
    # AND rover-1 exists at x=0, y=0, heading="N" on grid-1
    table = InMemoryTable()
    app = build_app(table)

    grid_response = app["put_grid"](
        {
            "pathParameters": {"gridId": "grid-1"},
            "body": json.dumps(
                {"width": 5, "height": 5, "obstacles": [{"x": 0, "y": 2}]}
            ),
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

    # AND the invoke payload is {"roverId": "rover-1", "commands": ["M", "M"]}
    # submitted as the command string "MM" via the commands endpoint

    # WHEN the Rover Lambda executes the command sequence
    response = app["post_commands"](
        {
            "pathParameters": {"roverId": "rover-1"},
            "body": json.dumps({"commands": "MM"}),
        }
    )

    # THEN the returned payload is
    # {"x": 0, "y": 1, "heading": "N", "status": "BLOCKED", "reason": "obstacle"}
    assert response["statusCode"] == 200
    assert json.loads(response["body"]) == {
        "x": 0,
        "y": 1,
        "heading": "N",
        "status": "BLOCKED",
        "reason": "obstacle",
    }

    # AND the table item PK=ROVER#rover-1, SK=STATE has x=0, y=1, heading="N"
    state = table.get_item("ROVER#rover-1", "STATE")
    assert state["x"] == 0
    assert state["y"] == 1
    assert state["heading"] == "N"


# ---------------------------------------------------------------------------
# GRID-STORY-003-S2
# ---------------------------------------------------------------------------


def test_grid_story_003_s2_first_move_blocked_by_obstacle_state_unchanged():
    """GRID-STORY-003-S2"""
    # GIVEN a valid JWT is present in the Authorization header —
    # JWT validation is performed by API Gateway and is not verifiable locally.

    # AND grid-1 exists with width=5, height=5 and obstacle at (1, 1)
    # AND rover-1 exists at x=0, y=1, heading="E" on grid-1
    table = InMemoryTable()
    app = build_app(table)

    grid_response = app["put_grid"](
        {
            "pathParameters": {"gridId": "grid-1"},
            "body": json.dumps(
                {"width": 5, "height": 5, "obstacles": [{"x": 1, "y": 1}]}
            ),
        }
    )
    assert grid_response["statusCode"] == 200

    rover_response = app["put_rover"](
        {
            "pathParameters": {"roverId": "rover-1"},
            "body": json.dumps({"gridId": "grid-1", "x": 0, "y": 1, "heading": "E"}),
        }
    )
    assert rover_response["statusCode"] == 200

    # AND the invoke payload is {"roverId": "rover-1", "commands": ["M"]}
    # submitted as the command string "M" via the commands endpoint

    # WHEN the Rover Lambda executes the command sequence
    response = app["post_commands"](
        {
            "pathParameters": {"roverId": "rover-1"},
            "body": json.dumps({"commands": "M"}),
        }
    )

    # THEN the returned payload is
    # {"x": 0, "y": 1, "heading": "E", "status": "BLOCKED", "reason": "obstacle"}
    assert response["statusCode"] == 200
    assert json.loads(response["body"]) == {
        "x": 0,
        "y": 1,
        "heading": "E",
        "status": "BLOCKED",
        "reason": "obstacle",
    }

    # AND the table item PK=ROVER#rover-1, SK=STATE has x=0, y=1, heading="E"
    state = table.get_item("ROVER#rover-1", "STATE")
    assert state["x"] == 0
    assert state["y"] == 1
    assert state["heading"] == "E"
