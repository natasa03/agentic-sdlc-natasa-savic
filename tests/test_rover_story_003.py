"""End-to-end tests for ROVER-STORY-003: movement events are published."""

import json
import logging

from src.app import build_app
from src.in_memory_table import InMemoryTable

# ---------------------------------------------------------------------------
# ROVER-STORY-003-S1
# ---------------------------------------------------------------------------


def test_rover_story_003_s1_success_publishes_rover_moved():
    """ROVER-STORY-003-S1"""
    # GIVEN a valid JWT is present in the Authorization header —
    # JWT validation is performed by API Gateway and is not verifiable locally.

    # AND grid-1 is 5x5 with no obstacles
    # AND rover-1 exists at x=0, y=0, heading="N" on grid-1
    table = InMemoryTable()
    published = []
    app = build_app(table, publish=published.append)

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

    # AND all moves are allowed by the check built from the stored grid
    # AND the invoke payload is {"roverId": "rover-1", "commands": ["M", "M"]}
    # submitted as the command string "MM" via the commands endpoint
    # AND publish is an injected recording callable

    # WHEN the Rover Lambda executes the command sequence
    response = app["post_commands"](
        {
            "pathParameters": {"roverId": "rover-1"},
            "body": json.dumps({"commands": "MM"}),
        }
    )

    # THEN the returned payload is
    # {"x": 0, "y": 2, "heading": "N", "status": "OK"}
    assert response["statusCode"] == 200
    assert json.loads(response["body"]) == {
        "x": 0,
        "y": 2,
        "heading": "N",
        "status": "OK",
    }

    # AND the table item PK=ROVER#rover-1, SK=STATE has x=0, y=2, heading="N"
    state = table.get_item("ROVER#rover-1", "STATE")
    assert state["x"] == 0
    assert state["y"] == 2
    assert state["heading"] == "N"

    # AND publish is called once with the RoverMoved payload
    assert len(published) == 1
    assert published[0] == {
        "event": "RoverMoved",
        "roverId": "rover-1",
        "x": 0,
        "y": 2,
        "heading": "N",
    }


# ---------------------------------------------------------------------------
# ROVER-STORY-003-S2
# ---------------------------------------------------------------------------


def test_rover_story_003_s2_obstacle_block_publishes_obstacle_detected():
    """ROVER-STORY-003-S2"""
    # GIVEN a valid JWT is present in the Authorization header —
    # JWT validation is performed by API Gateway and is not verifiable locally.

    # AND grid-1 has width=5, height=5 with obstacle at (0, 1)
    # AND rover-1 exists at x=0, y=0, heading="N" on grid-1
    table = InMemoryTable()
    published = []
    app = build_app(table, publish=published.append)

    grid_response = app["put_grid"](
        {
            "pathParameters": {"gridId": "grid-1"},
            "body": json.dumps(
                {"width": 5, "height": 5, "obstacles": [{"x": 0, "y": 1}]}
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

    # AND the check built from the stored grid returns
    # {"allowed": False, "reason": "obstacle"} for (0, 1)
    # AND the invoke payload is {"roverId": "rover-1", "commands": ["M"]}
    # submitted as the command string "M" via the commands endpoint
    # AND publish is an injected recording callable

    # WHEN the Rover Lambda executes the command sequence
    response = app["post_commands"](
        {
            "pathParameters": {"roverId": "rover-1"},
            "body": json.dumps({"commands": "M"}),
        }
    )

    # THEN the returned payload is
    # {"x": 0, "y": 0, "heading": "N", "status": "BLOCKED", "reason": "obstacle"}
    assert response["statusCode"] == 200
    assert json.loads(response["body"]) == {
        "x": 0,
        "y": 0,
        "heading": "N",
        "status": "BLOCKED",
        "reason": "obstacle",
    }

    # AND the table item PK=ROVER#rover-1, SK=STATE has x=0, y=0, heading="N"
    state = table.get_item("ROVER#rover-1", "STATE")
    assert state["x"] == 0
    assert state["y"] == 0
    assert state["heading"] == "N"

    # AND publish is called once with the ObstacleDetected payload
    assert len(published) == 1
    assert published[0] == {
        "event": "ObstacleDetected",
        "roverId": "rover-1",
        "x": 0,
        "y": 0,
        "heading": "N",
        "blockedAt": {"x": 0, "y": 1},
    }


# ---------------------------------------------------------------------------
# ROVER-STORY-003-S3
# ---------------------------------------------------------------------------


def test_rover_story_003_s3_publish_failure_response_unchanged(caplog):
    """ROVER-STORY-003-S3"""
    # GIVEN a valid JWT is present in the Authorization header —
    # JWT validation is performed by API Gateway and is not verifiable locally.

    # AND grid-1 is 5x5 with no obstacles
    # AND rover-1 exists at x=0, y=0, heading="N" on grid-1
    table = InMemoryTable()

    def failing_publish(event):
        raise RuntimeError("EventBridge unavailable")

    app = build_app(table, publish=failing_publish)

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

    # AND all moves are allowed by the check built from the stored grid
    # AND the invoke payload is {"roverId": "rover-1", "commands": ["M"]}
    # submitted as the command string "M" via the commands endpoint
    # AND publish is an injected callable that raises an exception

    # WHEN the Rover Lambda executes the command sequence
    with caplog.at_level(logging.ERROR, logger="src.event_publisher"):
        response = app["post_commands"](
            {
                "pathParameters": {"roverId": "rover-1"},
                "body": json.dumps({"commands": "M"}),
            }
        )

    # THEN the exception from publish is not re-raised
    # AND the returned payload is {"x": 0, "y": 1, "heading": "N", "status": "OK"}
    assert response["statusCode"] == 200
    assert json.loads(response["body"]) == {
        "x": 0,
        "y": 1,
        "heading": "N",
        "status": "OK",
    }

    # AND the table item PK=ROVER#rover-1, SK=STATE has x=0, y=1, heading="N"
    state = table.get_item("ROVER#rover-1", "STATE")
    assert state["x"] == 0
    assert state["y"] == 1
    assert state["heading"] == "N"

    # AND the failure is logged at ERROR level by the Event Publisher
    assert len(caplog.records) == 1
    record = caplog.records[0]
    assert record.levelno == logging.ERROR
    assert record.name == "src.event_publisher"
