"""Grid Handler tests.

Covers GRID-BE-001.1, GRID-BE-001.4, GRID-BE-002.2 and GRID-BE-003.2.
"""

import json

from src.boundary_service import check_boundary
from src.grid_handler import check_move, handle
from src.grid_repository import GridWriteError


def test_grid_be_001_1_s1_well_formed_request_is_parsed_and_forwarded():
    """GRID-BE-001.1-S1"""
    # GIVEN an API Gateway proxy event with gridId="grid-1" and body
    # {"width": 5, "height": 5, "obstacles": [{"x": 2, "y": 3}]}
    event = {
        "pathParameters": {"gridId": "grid-1"},
        "body": json.dumps({"width": 5, "height": 5, "obstacles": [{"x": 2, "y": 3}]}),
    }
    calls = []

    def recording_save_grid(grid_id, width, height, obstacles):
        calls.append((grid_id, width, height, obstacles))

    # WHEN the Grid Handler is invoked
    handle(event, recording_save_grid)

    # THEN the handler extracts gridId="grid-1", width=5, height=5,
    # obstacles=[{"x": 2, "y": 3}] and calls save_grid with those values
    assert calls == [("grid-1", 5, 5, [{"x": 2, "y": 3}])]


# ---------------------------------------------------------------------------
# GRID-BE-001.4-S1 (handler side)
# ---------------------------------------------------------------------------


def test_grid_be_001_4_s1_handler_returns_500_without_stack_trace():
    """GRID-BE-001.4-S1 (handler side)"""
    # GIVEN an API Gateway proxy event with gridId="grid-1" and body
    # {"width": 5, "height": 5, "obstacles": [{"x": 2, "y": 3}]}, and
    # save_grid raises GridWriteError (simulating a DynamoDB failure)
    event = {
        "pathParameters": {"gridId": "grid-1"},
        "body": json.dumps({"width": 5, "height": 5, "obstacles": [{"x": 2, "y": 3}]}),
    }

    def failing_save_grid(grid_id, width, height, obstacles):
        raise GridWriteError("Failed to write grid")

    # WHEN the Grid Handler processes the error
    result = handle(event, failing_save_grid)

    # THEN the Grid Handler returns HTTP 500 Internal Server Error with body
    # {"error": "Internal error"}
    assert result["statusCode"] == 500
    assert json.loads(result["body"]) == {"error": "Internal error"}
    # AND no stack trace appears in the response body
    assert "Traceback" not in result["body"]


# ---------------------------------------------------------------------------
# GRID-BE-002.2-S1
# ---------------------------------------------------------------------------


def test_grid_be_002_2_s1_move_check_in_bounds_position_returns_allowed():
    """GRID-BE-002.2-S1"""

    # GIVEN the table contains PK=GRID#grid-1, SK=CONFIG with width=5, height=5
    def fake_get_grid(grid_id):
        if grid_id == "grid-1":
            return {"PK": "GRID#grid-1", "SK": "CONFIG", "width": 5, "height": 5}
        return None

    # AND the invoke payload is {"gridId": "grid-1", "x": 2, "y": 3}
    payload = {"gridId": "grid-1", "x": 2, "y": 3}

    # WHEN the Grid Handler processes the payload
    result = check_move(payload, fake_get_grid, check_boundary)

    # THEN the return value is {"allowed": True}
    assert result == {"allowed": True}


# ---------------------------------------------------------------------------
# GRID-BE-002.2-S2
# ---------------------------------------------------------------------------


def test_grid_be_002_2_s2_move_check_out_of_bounds_position_returns_blocked():
    """GRID-BE-002.2-S2"""

    # GIVEN the table contains PK=GRID#grid-1, SK=CONFIG with width=5,
    # height=5 and no obstacle items
    def fake_get_grid(grid_id):
        if grid_id == "grid-1":
            return {"PK": "GRID#grid-1", "SK": "CONFIG", "width": 5, "height": 5}
        return None

    # AND the invoke payload is {"gridId": "grid-1", "x": 2, "y": 5}
    payload = {"gridId": "grid-1", "x": 2, "y": 5}

    # WHEN the Grid Handler processes the payload
    result = check_move(payload, fake_get_grid, check_boundary)

    # THEN the return value is {"allowed": False, "reason": "boundary"}
    assert result == {"allowed": False, "reason": "boundary"}


# ---------------------------------------------------------------------------
# GRID-BE-003.2-S1
# ---------------------------------------------------------------------------


def test_grid_be_003_2_s1_boundary_passes_obstacle_found_returns_blocked():
    """GRID-BE-003.2-S1"""

    # GIVEN the table contains PK=GRID#grid-1, SK=CONFIG with width=5,
    # height=5
    def fake_get_grid(grid_id):
        if grid_id == "grid-1":
            return {"PK": "GRID#grid-1", "SK": "CONFIG", "width": 5, "height": 5}
        return None

    # AND the table contains PK=GRID#grid-1, SK=OBSTACLE#2#2 with x=2, y=2
    def fake_check_obstacle(grid_id, x, y):
        if (grid_id, x, y) == ("grid-1", 2, 2):
            return {"allowed": False, "reason": "obstacle"}
        return {"allowed": True}

    # AND the invoke payload is {"gridId": "grid-1", "x": 2, "y": 2}
    payload = {"gridId": "grid-1", "x": 2, "y": 2}

    # WHEN the Grid Handler processes the payload
    result = check_move(payload, fake_get_grid, check_boundary, fake_check_obstacle)

    # THEN the return value is {"allowed": False, "reason": "obstacle"}
    assert result == {"allowed": False, "reason": "obstacle"}


# ---------------------------------------------------------------------------
# GRID-BE-003.2-S2
# ---------------------------------------------------------------------------


def test_grid_be_003_2_s2_boundary_fails_obstacle_check_not_run():
    """GRID-BE-003.2-S2"""

    # GIVEN the table contains PK=GRID#grid-1, SK=CONFIG with width=5,
    # height=5
    def fake_get_grid(grid_id):
        if grid_id == "grid-1":
            return {"PK": "GRID#grid-1", "SK": "CONFIG", "width": 5, "height": 5}
        return None

    # AND a recording check_obstacle that returns {"allowed": True}
    calls = []

    def recording_check_obstacle(grid_id, x, y):
        calls.append((grid_id, x, y))
        return {"allowed": True}

    # AND the invoke payload is {"gridId": "grid-1", "x": 5, "y": 0}
    # (out of bounds)
    payload = {"gridId": "grid-1", "x": 5, "y": 0}

    # WHEN the Grid Handler processes the payload
    result = check_move(
        payload, fake_get_grid, check_boundary, recording_check_obstacle
    )

    # THEN the return value is {"allowed": False, "reason": "boundary"}
    assert result == {"allowed": False, "reason": "boundary"}

    # AND no GetItem for an OBSTACLE# key is issued (check_obstacle
    # was never called)
    assert calls == []
