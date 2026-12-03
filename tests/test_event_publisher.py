"""Unit tests for the Event Publisher (ROVER-STORY-003)."""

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
