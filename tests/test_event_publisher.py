"""Unit tests for the Event Publisher (ROVER-STORY-003)."""

import logging

from src.event_publisher import publish_event

# ---------------------------------------------------------------------------
# ROVER-BE-003.1-S1
# ---------------------------------------------------------------------------


def test_rover_be_003_1_s1_publish_called_with_rover_moved_payload():
    """ROVER-BE-003.1-S1: publish is called with the correct payload."""
    # GIVEN execute returns a result with status="OK", x=0, y=2,
    # heading="N", roverId="rover-1" and publish is a recording callable
    result = {
        "roverId": "rover-1",
        "x": 0,
        "y": 2,
        "heading": "N",
        "status": "OK",
    }
    published = []
    publish = published.append

    # WHEN the Event Publisher runs after a successful sequence
    publish_event(result, publish)

    # THEN publish is called once with the RoverMoved payload
    assert len(published) == 1
    assert published[0] == {
        "event": "RoverMoved",
        "roverId": "rover-1",
        "x": 0,
        "y": 2,
        "heading": "N",
    }


# ---------------------------------------------------------------------------
# ROVER-BE-003.2-S1
# ---------------------------------------------------------------------------


def test_rover_be_003_2_s1_obstacle_block_publishes_obstacle_detected():
    """ROVER-BE-003.2-S1: an obstacle block publishes ObstacleDetected."""
    # GIVEN the movement result has status="BLOCKED", reason="obstacle",
    # x=0, y=0, heading="N" and the blocked position (attempted move
    # target) is x=0, y=1
    result = {
        "roverId": "rover-1",
        "x": 0,
        "y": 0,
        "heading": "N",
        "status": "BLOCKED",
        "reason": "obstacle",
        "blockedAt": {"x": 0, "y": 1},
    }
    published = []
    publish = published.append

    # WHEN the Event Publisher runs
    publish_event(result, publish)

    # THEN publish is called once with the ObstacleDetected payload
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
# ROVER-BE-003.2-S2
# ---------------------------------------------------------------------------


def test_rover_be_003_2_s2_boundary_block_publishes_nothing():
    """ROVER-BE-003.2-S2: a boundary block does not trigger any publish."""
    # GIVEN the movement result has status="BLOCKED", reason="boundary"
    # and publish is a recording callable
    result = {
        "roverId": "rover-1",
        "x": 0,
        "y": 2,
        "heading": "N",
        "status": "BLOCKED",
        "reason": "boundary",
    }
    published = []
    publish = published.append

    # WHEN the Event Publisher runs
    publish_event(result, publish)

    # THEN publish is never called
    assert published == []


# ---------------------------------------------------------------------------
# ROVER-BE-003.3-S1
# ---------------------------------------------------------------------------


def test_rover_be_003_3_s1_publish_exception_swallowed(caplog):
    """ROVER-BE-003.3-S1: a publish failure is swallowed and logged."""
    # GIVEN the movement result has status="OK", x=0, y=1, heading="N"
    # and publish raises RuntimeError("EventBridge unavailable")
    result = {
        "roverId": "rover-1",
        "x": 0,
        "y": 1,
        "heading": "N",
        "status": "OK",
    }

    def publish(event):
        raise RuntimeError("EventBridge unavailable")

    # WHEN the Event Publisher runs
    with caplog.at_level(logging.ERROR, logger="src.event_publisher"):
        returned = publish_event(result, publish)

    # THEN no exception propagates from the Event Publisher
    # AND the movement result is returned unchanged
    assert returned == {
        "roverId": "rover-1",
        "x": 0,
        "y": 1,
        "heading": "N",
        "status": "OK",
    }

    # AND the failure is logged at ERROR level by this module's logger
    assert len(caplog.records) == 1
    record = caplog.records[0]
    assert record.levelno == logging.ERROR
    assert record.name == "src.event_publisher"
