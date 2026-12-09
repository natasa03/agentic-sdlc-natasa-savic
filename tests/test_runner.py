"""DEMO-BE-001.2: step-by-step command runner over post_commands."""

import json

import pytest

from src.app import build_app
from src.command_validator import ValidationError, validate_commands
from src.in_memory_table import InMemoryTable
from src.runner import run_steps


def test_demo_be_001_2_s1_step_runner_happy_path():
    """DEMO-BE-001.2-S1: one-letter post per command, grid state after each step."""
    # GIVEN a 5x5 grid and rover 0,0,N created through the build_app handlers
    app = build_app(InMemoryTable())
    app["put_grid"](
        {
            "pathParameters": {"gridId": "grid-1"},
            "body": json.dumps({"width": 5, "height": 5, "obstacles": []}),
        }
    )
    app["put_rover"](
        {
            "pathParameters": {"roverId": "rover-1"},
            "body": json.dumps({"gridId": "grid-1", "x": 0, "y": 0, "heading": "N"}),
        }
    )

    validate_calls = []

    def spy_validate(command_string):
        validate_calls.append(command_string)
        return validate_commands(command_string)

    post_calls = []
    post_responses = []

    def spy_post(event):
        post_calls.append(json.loads(event["body"])["commands"])
        response = app["post_commands"](event)
        post_responses.append(response)
        return response

    # WHEN the runner validates "MMRM" and sends each letter to post_commands
    states = run_steps(
        rover_id="rover-1",
        command_string="MMRM",
        post_commands=spy_post,
        validate_commands=spy_validate,
    )

    # THEN validate_commands is called once with "MMRM" and does not raise
    assert validate_calls == ["MMRM"]

    # THEN post_commands is called 4 times with one-letter strings in order
    assert post_calls == ["M", "M", "R", "M"]

    # THEN the 4th response body is the final position with status OK
    assert json.loads(post_responses[3]["body"]) == {
        "status": "OK",
        "x": 1,
        "y": 2,
        "heading": "E",
    }

    # THEN the runner returns the state after each step
    assert states == [(0, 1, "N"), (0, 2, "N"), (0, 2, "E"), (1, 2, "E")]


def test_demo_be_001_2_s2_stops_at_obstacle():
    """DEMO-BE-001.2-S2: run stops at the first BLOCKED with reason obstacle."""
    # GIVEN a 5x5 grid with an obstacle at 0,2 and rover 0,0,N
    app = build_app(InMemoryTable())
    app["put_grid"](
        {
            "pathParameters": {"gridId": "grid-1"},
            "body": json.dumps(
                {"width": 5, "height": 5, "obstacles": [{"x": 0, "y": 2}]}
            ),
        }
    )
    app["put_rover"](
        {
            "pathParameters": {"roverId": "rover-1"},
            "body": json.dumps({"gridId": "grid-1", "x": 0, "y": 0, "heading": "N"}),
        }
    )

    post_calls = []

    def spy_post(event):
        post_calls.append(json.loads(event["body"])["commands"])
        return app["post_commands"](event)

    # WHEN the runner executes "MMM" one letter at a time
    states = run_steps(
        rover_id="rover-1",
        command_string="MMM",
        post_commands=spy_post,
    )

    # THEN post_commands is called exactly 2 times ("M", "M")
    assert post_calls == ["M", "M"]

    # THEN the 2nd call's body is BLOCKED with reason obstacle at (0, 1)
    assert states[1] == (0, 1, "N")

    # THEN the runner returns 2 states and a stop reason "obstacle"
    assert len(states) == 2
    assert states.stop_reason == "obstacle"


def test_demo_be_001_2_s3_stops_at_boundary():
    """DEMO-BE-001.2-S3: run stops at the boundary with reason boundary."""
    # GIVEN a 5x5 grid, rover at 0,4 heading N
    app = build_app(InMemoryTable())
    app["put_grid"](
        {
            "pathParameters": {"gridId": "grid-1"},
            "body": json.dumps({"width": 5, "height": 5, "obstacles": []}),
        }
    )
    app["put_rover"](
        {
            "pathParameters": {"roverId": "rover-1"},
            "body": json.dumps({"gridId": "grid-1", "x": 0, "y": 4, "heading": "N"}),
        }
    )

    post_calls = []
    last_response_body = {}

    def spy_post(event):
        post_calls.append(json.loads(event["body"])["commands"])
        response = app["post_commands"](event)
        last_response_body.update(json.loads(response["body"]))
        return response

    # WHEN the runner executes "MM" one letter at a time
    states = run_steps(
        rover_id="rover-1",
        command_string="MM",
        post_commands=spy_post,
    )

    # THEN post_commands is called exactly 1 time, with "M"
    assert post_calls == ["M"]

    # THEN the call's body is BLOCKED with reason boundary, rover stays at (0, 4)
    assert last_response_body == {
        "x": 0,
        "y": 4,
        "heading": "N",
        "status": "BLOCKED",
        "reason": "boundary",
    }

    # THEN the runner returns 1 state and the stop reason "boundary"
    assert len(states) == 1
    assert states[0] == (0, 4, "N")
    assert states.stop_reason == "boundary"


def test_demo_be_001_2_s4_invalid_character_rejected_before_any_post():
    """DEMO-BE-001.2-S4: invalid character rejected before any post."""
    # GIVEN a 5x5 grid, rover 0,0,N
    app = build_app(InMemoryTable())
    app["put_grid"](
        {
            "pathParameters": {"gridId": "grid-1"},
            "body": json.dumps({"width": 5, "height": 5, "obstacles": []}),
        }
    )
    app["put_rover"](
        {
            "pathParameters": {"roverId": "rover-1"},
            "body": json.dumps({"gridId": "grid-1", "x": 0, "y": 0, "heading": "N"}),
        }
    )

    post_calls = []

    def spy_post(event):
        post_calls.append(json.loads(event["body"])["commands"])
        return app["post_commands"](event)

    # GIVEN the command string "MXM"
    command_string = "MXM"

    # WHEN the runner validates the string with validate_commands before executing
    with pytest.raises(ValidationError) as exc_info:
        run_steps(
            rover_id="rover-1",
            command_string=command_string,
            post_commands=spy_post,
        )

    # THEN ValidationError is raised with message "Invalid command 'X' at position 2"
    assert str(exc_info.value) == "Invalid command 'X' at position 2"

    # THEN post_commands is never called
    assert post_calls == []

    # THEN rover state is unchanged (still 0,0,N):
    # a single M from (0,0,N) must land at (0,1,N)
    confirm_resp = app["post_commands"](
        {
            "pathParameters": {"roverId": "rover-1"},
            "body": json.dumps({"commands": "M"}),
        }
    )
    confirm_body = json.loads(confirm_resp["body"])
    assert confirm_body["x"] == 0
    assert confirm_body["y"] == 1
    assert confirm_body["heading"] == "N"
