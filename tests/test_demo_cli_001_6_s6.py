"""DEMO-STORY-001-S6: invalid command character is reported, rover stays put."""

import json

from src.app import build_app
from src.cli import run_session
from src.in_memory_table import InMemoryTable

EMPTY = ". . . . ."


def _grid(*rows):
    """Join grid rows (top row first) into the text that render() produces."""
    return "\n".join(rows)


def _spy_post(app):
    """Record every `commands` value sent to post_commands; return that list."""
    calls = []
    real_post = app["post_commands"]

    def spy(event):
        calls.append(json.loads(event["body"])["commands"])
        return real_post(event)

    app["post_commands"] = spy
    return calls


def test_demo_story_001_s6_invalid_letter_reported_rover_unmoved_session_goes_on():
    """DEMO-STORY-001-S6: 'MXM' is rejected whole, then a valid 'M' still runs."""
    # GIVEN a 5x5 grid, rover at 0,0 heading N, and a recorded post_commands
    app = build_app(InMemoryTable())
    calls = _spy_post(app)
    answers = iter(["", "", "", "", "MXM", "M", ""])
    output = []

    # WHEN the presenter enters "MXM" and then the valid string "M"
    run_session(
        read=lambda _prompt="": next(answers),
        write=output.append,
        app=app,
    )

    # THEN a short message names the letter and its position, after the setup grid
    assert output[1] == _grid(EMPTY, EMPTY, EMPTY, EMPTY, "^ . . . .")
    assert output[2] == "Invalid command 'X' at position 2"

    # THEN nothing was sent for "MXM": the only post is the later valid "M"
    assert calls == ["M"]

    # THEN the session went on and the rover moved only once, from 0,0 to 0,1
    assert output[3:] == ["", _grid(EMPTY, EMPTY, EMPTY, "^ . . . .", EMPTY)]
