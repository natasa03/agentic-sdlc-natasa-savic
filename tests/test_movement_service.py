"""Movement Service tests — ROVER-BE-002.2, ROVER-BE-002.3."""

from src.movement_service import apply_commands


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
