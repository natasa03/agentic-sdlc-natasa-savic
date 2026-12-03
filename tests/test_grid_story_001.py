"""End-to-end tests for GRID-STORY-001."""

import json

from src.grid_service import build_handler
from src.in_memory_table import InMemoryTable

# ---------------------------------------------------------------------------
# GRID-STORY-001-S1
# ---------------------------------------------------------------------------


def test_grid_story_001_s1_grid_with_obstacle_is_created_and_persisted():
    """GRID-STORY-001-S1"""
    # GIVEN a valid JWT is present in the Authorization header —
    # JWT validation is performed by API Gateway and is not verifiable locally.

    # AND no grid with id "grid-1" exists — represented here by a fresh
    # InMemoryTable instead of DynamoDB.
    table = InMemoryTable()
    handler = build_handler(table)

    event = {
        "pathParameters": {"gridId": "grid-1"},
        "body": json.dumps({"width": 5, "height": 5, "obstacles": [{"x": 2, "y": 3}]}),
    }

    # WHEN PUT /grids/grid-1 is called
    response = handler(event)

    # THEN the response status is 200 OK
    assert response["statusCode"] == 200

    # AND DynamoDB item PK=GRID#grid-1, SK=CONFIG has width=5, height=5
    assert table.items[("GRID#grid-1", "CONFIG")] == {
        "PK": "GRID#grid-1",
        "SK": "CONFIG",
        "width": 5,
        "height": 5,
    }

    # AND DynamoDB item PK=GRID#grid-1, SK=OBSTACLE#2#3 exists
    assert table.items[("GRID#grid-1", "OBSTACLE#2#3")] == {
        "PK": "GRID#grid-1",
        "SK": "OBSTACLE#2#3",
        "x": 2,
        "y": 3,
    }


# ---------------------------------------------------------------------------
# GRID-STORY-001-S2
# ---------------------------------------------------------------------------


def test_grid_story_001_s2_grid_with_no_obstacles_is_created():
    """GRID-STORY-001-S2"""
    # GIVEN a valid JWT is present in the Authorization header —
    # JWT validation is performed by API Gateway and is not verifiable locally.

    # AND the request body has no obstacles
    table = InMemoryTable()
    handler = build_handler(table)

    event = {
        "pathParameters": {"gridId": "grid-2"},
        "body": json.dumps({"width": 10, "height": 10, "obstacles": []}),
    }

    # WHEN PUT /grids/grid-2 is called
    response = handler(event)

    # THEN the response status is 200 OK
    assert response["statusCode"] == 200

    # AND DynamoDB item PK=GRID#grid-2, SK=CONFIG has width=10, height=10
    assert table.items[("GRID#grid-2", "CONFIG")] == {
        "PK": "GRID#grid-2",
        "SK": "CONFIG",
        "width": 10,
        "height": 10,
    }

    # AND no OBSTACLE# items exist for PK=GRID#grid-2
    assert list(table.items) == [("GRID#grid-2", "CONFIG")]
