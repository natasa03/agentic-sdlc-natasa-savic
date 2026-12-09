"""DEMO-BE-001.2: step-by-step command runner over post_commands."""

import json

from src.app import build_app
from src.command_validator import validate_commands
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
