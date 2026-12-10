"""DEMO-STORY-001-S5: command strings run one letter at a time with a grid per step."""

import json

from src.app import build_app
from src.cli import run_session
from src.in_memory_table import InMemoryTable

EMPTY = ". . . . ."


def _grid(*rows):
    """Join grid rows (top row first) into the text that render() produces."""
    return "\n".join(rows)


def _run(command_string, obstacles="", rover_start="", app=None):
    """Run a session: default grid size, given answers, one command string, quit."""
    app = app or build_app(InMemoryTable())
    answers = iter(["", "", obstacles, rover_start, command_string, ""])
    output = []
    run_session(
        read=lambda _prompt="": next(answers),
        write=output.append,
        app=app,
    )
    return output


def _spy_post(app):
    """Record every `commands` value sent to post_commands; return that list."""
    calls = []
    real_post = app["post_commands"]

    def spy(event):
        calls.append(json.loads(event["body"])["commands"])
        return real_post(event)

    app["post_commands"] = spy
    return calls


def test_demo_story_001_s5_grid_is_printed_after_each_letter_of_mmrm():
    """DEMO-STORY-001-S5: 'MMRM' prints the exact grid after every step."""
    # GIVEN a 5x5 grid, no obstacles, rover at 0,0 heading N
    # WHEN the presenter enters "MMRM"
    output = _run("MMRM")

    # THEN the setup grid comes first
    assert output[1] == _grid(EMPTY, EMPTY, EMPTY, EMPTY, "^ . . . .")

    # THEN each of the 4 letters prints a blank line and then its grid
    assert output[2:] == [
        "",
        _grid(EMPTY, EMPTY, EMPTY, "^ . . . .", EMPTY),
        "",
        _grid(EMPTY, EMPTY, "^ . . . .", EMPTY, EMPTY),
        "",
        _grid(EMPTY, EMPTY, "> . . . .", EMPTY, EMPTY),
        "",
        _grid(EMPTY, EMPTY, ". > . . .", EMPTY, EMPTY),
    ]


def test_demo_story_001_s5_each_letter_is_sent_as_a_one_letter_command():
    """DEMO-STORY-001-S5: post_commands receives 'M', 'M', 'R', 'M' in order."""
    # GIVEN a real app whose post_commands is recorded
    app = build_app(InMemoryTable())
    calls = _spy_post(app)

    # WHEN the presenter enters "MMRM"
    _run("MMRM", app=app)

    # THEN post_commands got four one-letter strings, never the whole string
    assert calls == ["M", "M", "R", "M"]


def test_demo_story_001_s5_run_stops_at_obstacle_with_reason():
    """DEMO-STORY-001-S5: obstacle at 0,2 stops 'MMM' after the second M."""
    # GIVEN a 5x5 grid with an obstacle at 0,2 entered during setup, rover at 0,0,N
    app = build_app(InMemoryTable())
    calls = _spy_post(app)

    # WHEN the presenter enters "MMM"
    output = _run("MMM", obstacles="0,2", app=app)

    # THEN the third M is never sent
    assert calls == ["M", "M"]

    # THEN the setup grid shows the obstacle
    assert output[1] == _grid(EMPTY, EMPTY, "# . . . .", EMPTY, "^ . . . .")

    # THEN the rover stays at 0,1 after the blocked step, and the reason is printed
    after_first_m = _grid(EMPTY, EMPTY, "# . . . .", "^ . . . .", EMPTY)
    assert output[2:] == [
        "",
        after_first_m,
        "",
        after_first_m,
        "Blocked: obstacle",
    ]


def test_demo_story_001_s5_run_stops_at_boundary_with_reason():
    """DEMO-STORY-001-S5: rover at 0,4,N stops 'MM' at the boundary."""
    # GIVEN a 5x5 grid, rover started at 0,4 heading N
    app = build_app(InMemoryTable())
    calls = _spy_post(app)

    # WHEN the presenter enters "MM"
    output = _run("MM", rover_start="0,4,N", app=app)

    # THEN the second M is never sent
    assert calls == ["M"]

    # THEN the rover stays at 0,4 and the reason is printed
    top_row_rover = _grid("^ . . . .", EMPTY, EMPTY, EMPTY, EMPTY)
    assert output[1] == top_row_rover
    assert output[2:] == ["", top_row_rover, "Blocked: boundary"]
