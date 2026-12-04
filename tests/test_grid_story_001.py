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


# ---------------------------------------------------------------------------
# GRID-STORY-001-S3
# ---------------------------------------------------------------------------


def test_grid_story_001_s3_existing_grid_config_overwritten_and_obstacle_upserted():
    """GRID-STORY-001-S3"""
    # GIVEN a valid JWT is present in the Authorization header —
    # JWT validation is performed by API Gateway and is not verifiable locally.

    # AND grid "grid-1" already exists with width=5, height=5 and obstacle
    # at (2, 3) — seeded directly into the InMemoryTable to represent the
    # pre-existing DynamoDB state.
    table = InMemoryTable()
    table.put_item({"PK": "GRID#grid-1", "SK": "CONFIG", "width": 5, "height": 5})
    table.put_item({"PK": "GRID#grid-1", "SK": "OBSTACLE#2#3", "x": 2, "y": 3})
    handler = build_handler(table)

    event = {
        "pathParameters": {"gridId": "grid-1"},
        "body": json.dumps({"width": 8, "height": 8, "obstacles": [{"x": 1, "y": 1}]}),
    }

    # WHEN PUT /grids/grid-1 is called
    response = handler(event)

    # THEN the response status is 200 OK
    assert response["statusCode"] == 200

    # AND DynamoDB item PK=GRID#grid-1, SK=CONFIG has width=8, height=8
    # (old values width=5, height=5 are overwritten)
    assert table.items[("GRID#grid-1", "CONFIG")] == {
        "PK": "GRID#grid-1",
        "SK": "CONFIG",
        "width": 8,
        "height": 8,
    }

    # AND DynamoDB item PK=GRID#grid-1, SK=OBSTACLE#1#1 exists
    assert table.items[("GRID#grid-1", "OBSTACLE#1#1")] == {
        "PK": "GRID#grid-1",
        "SK": "OBSTACLE#1#1",
        "x": 1,
        "y": 1,
    }

    # AND PK=GRID#grid-1, SK=OBSTACLE#2#3 is NOT asserted to be removed
    # (Assumption 4: obstacles absent from the new body are left in place)
