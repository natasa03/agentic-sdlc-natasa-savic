"""End-to-end tests for GRID-STORY-002: rover stops at the grid boundary."""

import json

from src.app import build_app
from src.in_memory_table import InMemoryTable

# ---------------------------------------------------------------------------
# GRID-STORY-002-S1
# ---------------------------------------------------------------------------


def test_grid_story_002_s1_single_move_blocked_by_boundary():
    """GRID-STORY-002-S1"""
    # GIVEN a valid JWT is present in the Authorization header —
    # JWT validation is performed by API Gateway and is not verifiable locally.

    # AND grid-1 exists with width=5, height=5 and no obstacles
    # AND rover-1 exists at x=2, y=4, heading="N" on grid-1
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
            "body": json.dumps({"gridId": "grid-1", "x": 2, "y": 4, "heading": "N"}),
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
    # {"x": 2, "y": 4, "heading": "N", "status": "BLOCKED", "reason": "boundary"}
    assert response["statusCode"] == 200
    assert json.loads(response["body"]) == {
        "x": 2,
        "y": 4,
        "heading": "N",
        "status": "BLOCKED",
        "reason": "boundary",
    }

    # AND the table item PK=ROVER#rover-1, SK=STATE has x=2, y=4, heading="N"
    state = table.get_item("ROVER#rover-1", "STATE")
    assert state["x"] == 2
    assert state["y"] == 4
    assert state["heading"] == "N"


# ---------------------------------------------------------------------------
# GRID-STORY-002-S2
# ---------------------------------------------------------------------------


def test_grid_story_002_s2_third_move_blocked_rover_stops_after_two():
    """GRID-STORY-002-S2"""
    # GIVEN a valid JWT is present in the Authorization header —
    # JWT validation is performed by API Gateway and is not verifiable locally.

    # AND grid-1 exists with width=3, height=3 and no obstacles
    # AND rover-1 exists at x=0, y=0, heading="N" on grid-1
    table = InMemoryTable()
    app = build_app(table)

    grid_response = app["put_grid"](
        {
            "pathParameters": {"gridId": "grid-1"},
            "body": json.dumps({"width": 3, "height": 3, "obstacles": []}),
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

    # AND the invoke payload is {"roverId": "rover-1", "commands": ["M", "M", "M"]}
    # submitted as the command string "MMM" via the commands endpoint

    # WHEN the Rover Lambda executes the command sequence
    response = app["post_commands"](
        {
            "pathParameters": {"roverId": "rover-1"},
            "body": json.dumps({"commands": "MMM"}),
        }
    )

    # THEN the returned payload is
    # {"x": 0, "y": 2, "heading": "N", "status": "BLOCKED", "reason": "boundary"}
    assert response["statusCode"] == 200
    assert json.loads(response["body"]) == {
        "x": 0,
        "y": 2,
        "heading": "N",
        "status": "BLOCKED",
        "reason": "boundary",
    }

    # AND the table item PK=ROVER#rover-1, SK=STATE has x=0, y=2, heading="N"
    state = table.get_item("ROVER#rover-1", "STATE")
    assert state["x"] == 0
    assert state["y"] == 2
    assert state["heading"] == "N"
