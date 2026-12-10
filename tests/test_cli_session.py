"""DEMO-STORY-001: Interactive ASCII-grid rover demo session."""

import json
import subprocess
import sys
from pathlib import Path

from src.cli import run_session

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _fake_app():
    """Return an app whose handlers record the events they receive."""
    grid_calls = []
    rover_calls = []

    def put_grid(event):
        grid_calls.append(event)
        return {"statusCode": 200, "body": "{}"}

    def put_rover(event):
        rover_calls.append(event)
        return {"statusCode": 200, "body": "{}"}

    app = {"put_grid": put_grid, "put_rover": put_rover}
    return app, grid_calls, rover_calls


def test_demo_story_001_s1_session_prints_intro_and_exits_cleanly():
    """DEMO-STORY-001-S1: intro printed first; empty line exits with code 0."""
    # GIVEN the session is started and every answer is an empty line
    output = []

    # WHEN run_session runs with injected read and write
    result = run_session(read=lambda _prompt="": "", write=output.append)

    # THEN the intro line is printed before the first question
    assert output[0] == "Mars Rover interactive session. Enter an empty line to quit."

    # THEN the session returns normally without raising
    assert result is None


def test_demo_story_001_s1_process_exits_with_code_0_and_no_stack_trace():
    """DEMO-STORY-001-S1: python -m src.cli exits 0 on empty lines."""
    # GIVEN the module entry point `python -m src.cli`
    # WHEN it is started and empty lines are entered
    completed = subprocess.run(
        [sys.executable, "-m", "src.cli"],
        input="\n" * 10,
        capture_output=True,
        text=True,
        cwd=PROJECT_ROOT,
        timeout=30,
    )

    # THEN the process exits with code 0
    assert completed.returncode == 0

    # THEN the intro is printed and no stack trace appears
    assert "Mars Rover interactive session." in completed.stdout
    assert "Traceback" not in completed.stderr


def test_demo_story_001_s2_setup_uses_chosen_grid_and_rover_start():
    """DEMO-STORY-001-S2: chosen answers reach the handlers and are drawn."""
    # GIVEN answers 5, 5, "1,2", "0,0,N" and then an empty line to quit
    answers = iter(["5", "5", "1,2", "0,0,N", ""])
    output = []
    app, grid_calls, rover_calls = _fake_app()

    # WHEN run_session runs with those answers
    run_session(read=lambda _prompt="": next(answers), write=output.append, app=app)

    # THEN put_grid is called exactly once with the chosen grid
    assert len(grid_calls) == 1
    assert json.loads(grid_calls[0]["body"]) == {
        "width": 5,
        "height": 5,
        "obstacles": [{"x": 1, "y": 2}],
    }

    # THEN put_rover is called exactly once with the chosen start
    assert len(rover_calls) == 1
    assert json.loads(rover_calls[0]["body"]) == {
        "gridId": grid_calls[0]["pathParameters"]["gridId"],
        "x": 0,
        "y": 0,
        "heading": "N",
    }

    # THEN the drawn grid has # at (1,2) and ^ at (0,0), top row y=4
    assert output[1] == "\n".join(
        [
            ". . . . .",
            ". . . . .",
            ". # . . .",
            ". . . . .",
            "^ . . . .",
        ]
    )


def test_demo_story_001_s2_empty_answers_use_defaults():
    """DEMO-STORY-001-S2: empty answers give a 5x5 grid, no obstacles, ^ at 0,0."""
    # GIVEN every setup answer is an empty line
    answers = iter(["", "", "", "", ""])
    output = []
    app, grid_calls, rover_calls = _fake_app()

    # WHEN run_session runs with those answers
    run_session(read=lambda _prompt="": next(answers), write=output.append, app=app)

    # THEN put_grid is called once with the default grid and no obstacles
    assert len(grid_calls) == 1
    assert json.loads(grid_calls[0]["body"]) == {
        "width": 5,
        "height": 5,
        "obstacles": [],
    }

    # THEN put_rover is called once with the default start 0,0,N
    assert len(rover_calls) == 1
    assert json.loads(rover_calls[0]["body"]) == {
        "gridId": grid_calls[0]["pathParameters"]["gridId"],
        "x": 0,
        "y": 0,
        "heading": "N",
    }

    # THEN the drawn grid is 5x5 with no # and ^ at the bottom left
    assert output[1] == "\n".join(
        [
            ". . . . .",
            ". . . . .",
            ". . . . .",
            ". . . . .",
            "^ . . . .",
        ]
    )


PROMPT_WIDTH = "Grid width (default 5): "
PROMPT_HEIGHT = "Grid height (default 5): "
PROMPT_OBSTACLES = "Obstacles as 'x,y ...' (default none): "
PROMPT_ROVER = "Rover start as 'x,y,H' (default 0,0,N): "


def _scripted_session(answers):
    """Run a session; log every question (ASK) and message (SAY) in order."""
    log = []
    pending = iter(answers)

    def read(prompt=""):
        log.append("ASK:" + prompt)
        return next(pending)

    def write(text):
        log.append("SAY:" + text)

    app, grid_calls, rover_calls = _fake_app()
    run_session(read=read, write=write, app=app)
    return log, grid_calls, rover_calls


def test_demo_story_001_s3_width_not_a_number_is_reported_and_asked_again():
    """DEMO-STORY-001-S3: width 'abc' is rejected and the width is asked again."""
    # GIVEN the session is at the width question
    # WHEN the presenter enters "abc" and then "5"
    log, grid_calls, _ = _scripted_session(["abc", "5", "", "", "", ""])

    # THEN a short message names the problem, then the same question is asked again
    assert log[1:4] == [
        "ASK:" + PROMPT_WIDTH,
        "SAY:Invalid value 'abc': must be a whole number. Please try again.",
        "ASK:" + PROMPT_WIDTH,
    ]

    # THEN the next question comes only after the valid answer
    assert log[4] == "ASK:" + PROMPT_HEIGHT

    # THEN the valid width is used and the session did not crash
    assert len(grid_calls) == 1
    assert json.loads(grid_calls[0]["body"])["width"] == 5


def test_demo_story_001_s3_obstacle_outside_grid_is_reported_and_asked_again():
    """DEMO-STORY-001-S3: obstacle '9,9' on a 5x5 grid is rejected and re-asked."""
    # GIVEN a 5x5 grid and the session at the obstacles question
    # WHEN the presenter enters "9,9" and then an empty line
    log, grid_calls, _ = _scripted_session(["", "", "9,9", "", "", ""])

    # THEN a short message names the problem, then the same question is asked again
    assert log[3:7] == [
        "ASK:" + PROMPT_OBSTACLES,
        "SAY:Obstacle '9,9' is out of bounds for a 5x5 grid "
        "(valid range x: 0-4, y: 0-4). Please try again.",
        "ASK:" + PROMPT_OBSTACLES,
        "ASK:" + PROMPT_ROVER,
    ]

    # THEN the invalid obstacle was never sent to the handler
    assert json.loads(grid_calls[0]["body"])["obstacles"] == []


def test_demo_story_001_s3_rover_start_on_obstacle_is_reported_and_asked_again():
    """DEMO-STORY-001-S3: a rover start on an obstacle is rejected and re-asked."""
    # GIVEN a 5x5 grid with an obstacle at 1,2 and the session at the rover question
    # WHEN the presenter enters "1,2,N" and then "0,0,N"
    log, grid_calls, rover_calls = _scripted_session(
        ["", "", "1,2", "1,2,N", "0,0,N", ""]
    )

    # THEN a short message names the problem, then the same question is asked again
    assert log[4:7] == [
        "ASK:" + PROMPT_ROVER,
        "SAY:Position (1,2) is occupied by an obstacle. "
        "Please choose a different start.",
        "ASK:" + PROMPT_ROVER,
    ]

    # THEN only the valid start reaches put_rover
    assert len(rover_calls) == 1
    assert json.loads(rover_calls[0]["body"]) == {
        "gridId": grid_calls[0]["pathParameters"]["gridId"],
        "x": 0,
        "y": 0,
        "heading": "N",
    }


def test_demo_story_001_s3_heading_outside_nesw_is_reported_and_asked_again():
    """DEMO-STORY-001-S3: heading 'X' is rejected and the rover start is re-asked."""
    # GIVEN the session is at the rover start question
    # WHEN the presenter enters "0,0,X" and then "0,0,N"
    log, grid_calls, rover_calls = _scripted_session(["", "", "", "0,0,X", "0,0,N", ""])

    # THEN a short message names the problem, then the same question is asked again
    assert log[4:7] == [
        "ASK:" + PROMPT_ROVER,
        "SAY:Invalid heading 'X': must be one of N, E, S, W. Please try again.",
        "ASK:" + PROMPT_ROVER,
    ]

    # THEN only the valid start reaches put_rover
    assert len(rover_calls) == 1
    assert json.loads(rover_calls[0]["body"])["heading"] == "N"
