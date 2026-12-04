"""Movement Service tests.

Covers ROVER-BE-002.2, ROVER-BE-002.3, GRID-BE-002.3 and GRID-BE-003.3.
"""

from src.movement_service import apply_commands


def test_rover_be_002_3_s1_move_forward_correct_delta_per_heading():
    """ROVER-BE-002.3-S1: M increments the correct axis for each heading."""
    # GIVEN the move delta table: N→y+1, E→x+1, S→y-1, W→x-1
    # and starting state is x=2, y=2

    # WHEN the Movement Service applies a single ["M"] for each heading in turn

    # THEN from heading="N": x=2, y=3
    assert apply_commands({"x": 2, "y": 2, "heading": "N"}, ["M"]) == {
        "x": 2,
        "y": 3,
        "heading": "N",
    }
    # THEN from heading="E": x=3, y=2
    assert apply_commands({"x": 2, "y": 2, "heading": "E"}, ["M"]) == {
        "x": 3,
        "y": 2,
        "heading": "E",
    }
    # THEN from heading="S": x=2, y=1
    assert apply_commands({"x": 2, "y": 2, "heading": "S"}, ["M"]) == {
        "x": 2,
        "y": 1,
        "heading": "S",
    }
    # THEN from heading="W": x=1, y=2
    assert apply_commands({"x": 2, "y": 2, "heading": "W"}, ["M"]) == {
        "x": 1,
        "y": 2,
        "heading": "W",
    }


def test_rover_be_002_2_s2_turn_right_cycles_n_e_s_w_n():
    """ROVER-BE-002.2-S2: Four R commands cycle heading N→E→S→W→N."""
    # GIVEN the rotation table for R is N→E, E→S, S→W, W→N
    # and current state is x=0, y=0, heading="N"
    state = {"x": 0, "y": 0, "heading": "N"}

    # WHEN the Movement Service applies ["R", "R", "R", "R"]
    after_r1 = apply_commands(state, ["R"])
    after_r2 = apply_commands(after_r1, ["R"])
    after_r3 = apply_commands(after_r2, ["R"])
    after_r4 = apply_commands(after_r3, ["R"])

    # THEN
    # After the first R: heading="E", x=0, y=0
    assert after_r1 == {"x": 0, "y": 0, "heading": "E"}
    # After the second R: heading="S", x=0, y=0
    assert after_r2 == {"x": 0, "y": 0, "heading": "S"}
    # After the third R: heading="W", x=0, y=0
    assert after_r3 == {"x": 0, "y": 0, "heading": "W"}
    # After the fourth R: heading="N", x=0, y=0
    assert after_r4 == {"x": 0, "y": 0, "heading": "N"}


# ---------------------------------------------------------------------------
# GRID-BE-002.3-S1 (boundary side)
# ---------------------------------------------------------------------------


def test_grid_be_002_3_s1_check_move_boundary_block_stops_the_sequence():
    """GRID-BE-002.3-S1: boundary block stops the command sequence."""
    # GIVEN starting state is x=0, y=2, heading="N"
    calls = []

    # AND check_move is an injected callable that returns
    # {"allowed": False, "reason": "boundary"} for position (0, 3)
    # and {"allowed": True} for all others
    def check_move(x, y):
        calls.append((x, y))
        if (x, y) == (0, 3):
            return {"allowed": False, "reason": "boundary"}
        return {"allowed": True}

    # WHEN apply_commands applies ["M", "M"] with the injected check_move
    result = apply_commands(
        {"x": 0, "y": 2, "heading": "N"}, ["M", "M"], check_move=check_move
    )

    # THEN the return value is
    # {"x": 0, "y": 2, "heading": "N", "status": "BLOCKED", "reason": "boundary"}
    assert result == {
        "x": 0,
        "y": 2,
        "heading": "N",
        "status": "BLOCKED",
        "reason": "boundary",
    }
    # AND the second M is never evaluated (check_move saw only (0, 3))
    assert calls == [(0, 3)]


def test_rover_be_002_2_s1_turn_left_cycles_n_w_s_e_n():
    """ROVER-BE-002.2-S1: Four L commands cycle heading N→W→S→E→N."""
    # GIVEN the rotation table for L is N→W, W→S, S→E, E→N
    # and current state is x=0, y=0, heading="N"
    state = {"x": 0, "y": 0, "heading": "N"}

    # WHEN the Movement Service applies ["L", "L", "L", "L"]
    after_l1 = apply_commands(state, ["L"])
    after_l2 = apply_commands(after_l1, ["L"])
    after_l3 = apply_commands(after_l2, ["L"])
    after_l4 = apply_commands(after_l3, ["L"])

    # THEN
    # After the first L: heading="W", x=0, y=0
    assert after_l1 == {"x": 0, "y": 0, "heading": "W"}
    # After the second L: heading="S", x=0, y=0
    assert after_l2 == {"x": 0, "y": 0, "heading": "S"}
    # After the third L: heading="E", x=0, y=0
    assert after_l3 == {"x": 0, "y": 0, "heading": "E"}
    # After the fourth L: heading="N", x=0, y=0
    assert after_l4 == {"x": 0, "y": 0, "heading": "N"}


# ---------------------------------------------------------------------------
# GRID-BE-003.3-S1
# ---------------------------------------------------------------------------


def test_grid_be_003_3_s1_check_move_obstacle_block_stops_the_sequence():
    """GRID-BE-003.3-S1: obstacle block stops the command sequence."""
    # GIVEN starting state is x=0, y=0, heading="N"
    calls = []

    # AND check_move is an injected callable that returns
    # {"allowed": False, "reason": "obstacle"} for position (0, 1)
    # and {"allowed": True} for all others
    def check_move(x, y):
        calls.append((x, y))
        if (x, y) == (0, 1):
            return {"allowed": False, "reason": "obstacle"}
        return {"allowed": True}

    # WHEN apply_commands applies ["M", "M"] with the injected check_move
    result = apply_commands(
        {"x": 0, "y": 0, "heading": "N"}, ["M", "M"], check_move=check_move
    )

    # THEN the return value is
    # {"x": 0, "y": 0, "heading": "N", "status": "BLOCKED", "reason": "obstacle"}
    assert result == {
        "x": 0,
        "y": 0,
        "heading": "N",
        "status": "BLOCKED",
        "reason": "obstacle",
    }
    # AND the second M is never evaluated (check_move saw only (0, 1))
    assert calls == [(0, 1)]
