"""End-to-end tests for ROVER-STORY-001."""

import json

from src.in_memory_table import InMemoryTable
from src.rover_service import build_handler

# ---------------------------------------------------------------------------
# ROVER-STORY-001-S1
# ---------------------------------------------------------------------------


def test_rover_story_001_s1_rover_is_placed_and_state_is_persisted():
    """ROVER-STORY-001-S1"""
    # GIVEN a valid JWT is present in the Authorization header —
    # JWT validation is performed by API Gateway and is not verifiable locally.

    # AND grid "grid-1" exists in the table with width=5, height=5 —
    # seeded directly to represent the pre-existing state. The rover handler
    # does not read the grid at MVP (rover.md Assumption 5), but the GIVEN
    # state is set up faithfully.
    table = InMemoryTable()
    table.put_item({"PK": "GRID#grid-1", "SK": "CONFIG", "width": 5, "height": 5})
    handler = build_handler(table)

    event = {
        "pathParameters": {"roverId": "rover-1"},
        "body": json.dumps({"gridId": "grid-1", "x": 0, "y": 0, "heading": "N"}),
    }

    # WHEN PUT /rovers/rover-1 is called
    response = handler(event)

    # THEN the response status is 200 OK
    assert response["statusCode"] == 200

    # AND DynamoDB item PK=ROVER#rover-1, SK=STATE has gridId="grid-1",
    # x=0, y=0, heading="N"
    assert table.items[("ROVER#rover-1", "STATE")] == {
        "PK": "ROVER#rover-1",
        "SK": "STATE",
        "gridId": "grid-1",
        "x": 0,
        "y": 0,
        "heading": "N",
    }


# ---------------------------------------------------------------------------
# ROVER-STORY-001-S2
# ---------------------------------------------------------------------------


def test_rover_story_001_s2_rover_placement_overwrites_existing_state():
    """ROVER-STORY-001-S2"""
    # GIVEN a valid JWT is present in the Authorization header —
    # JWT validation is performed by API Gateway and is not verifiable locally.

    # AND grid "grid-1" exists — seeded directly to represent pre-existing
    # state.
    table = InMemoryTable()
    table.put_item({"PK": "GRID#grid-1", "SK": "CONFIG", "width": 5, "height": 5})

    # AND rover "rover-1" already exists at x=2, y=3, heading="E" on grid-1
    # — seeded directly to represent the pre-existing rover state.
    table.put_item(
        {
            "PK": "ROVER#rover-1",
            "SK": "STATE",
            "gridId": "grid-1",
            "x": 2,
            "y": 3,
            "heading": "E",
        }
    )
    handler = build_handler(table)

    event = {
        "pathParameters": {"roverId": "rover-1"},
        "body": json.dumps({"gridId": "grid-1", "x": 1, "y": 1, "heading": "S"}),
    }

    # WHEN PUT /rovers/rover-1 is called
    response = handler(event)

    # THEN the response status is 200 OK
    assert response["statusCode"] == 200

    # AND DynamoDB item PK=ROVER#rover-1, SK=STATE has the new values
    # x=1, y=1, heading="S" — old values x=2, y=3, heading="E" are
    # overwritten
    assert table.items[("ROVER#rover-1", "STATE")] == {
        "PK": "ROVER#rover-1",
        "SK": "STATE",
        "gridId": "grid-1",
        "x": 1,
        "y": 1,
        "heading": "S",
    }
