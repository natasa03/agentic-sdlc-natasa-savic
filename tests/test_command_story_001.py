"""End-to-end tests for COMMAND-STORY-001."""

import json

from src.command_service import build_handler
from src.in_memory_table import InMemoryTable
from src.rover_service import build_invoke_rover

# ---------------------------------------------------------------------------
# COMMAND-STORY-001-S1
# ---------------------------------------------------------------------------


def test_command_story_001_s1_happy_path_rover_reaches_final_position():
    """COMMAND-STORY-001-S1"""
    # GIVEN a valid JWT is present in the Authorization header —
    # JWT validation is performed by API Gateway and is not verifiable locally.

    # AND rover-1 exists at (0, 0) heading "N" on grid-1 with no obstacles —
    # seeded directly into InMemoryTable as the STATE item.
    table = InMemoryTable()
    table.put_item(
        {
            "PK": "ROVER#rover-1",
            "SK": "STATE",
            "gridId": "grid-1",
            "x": 0,
            "y": 0,
            "heading": "N",
        }
    )
    invoke_rover = build_invoke_rover(table)
    handler = build_handler(invoke_rover)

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

    # AND the table item PK=ROVER#rover-1, SK=STATE has x=1, y=2, heading="E"
    final = table.items[("ROVER#rover-1", "STATE")]
    assert final["x"] == 1
    assert final["y"] == 2
    assert final["heading"] == "E"


# ---------------------------------------------------------------------------
# COMMAND-STORY-001-S2
# ---------------------------------------------------------------------------


def test_command_story_001_s2_rover_not_found_returns_404_and_writes_nothing():
    """COMMAND-STORY-001-S2"""
    # GIVEN a valid JWT is present in the Authorization header —
    # JWT validation is performed by API Gateway and is not verifiable locally.

    # AND no rover with id rover-99 exists —
    # the table starts empty.
    table = InMemoryTable()
    invoke_rover = build_invoke_rover(table)
    handler = build_handler(invoke_rover)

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

    # AND no item with PK=ROVER#rover-99 exists in the table after the call
    assert ("ROVER#rover-99", "STATE") not in table.items
