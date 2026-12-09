"""DEMO-STORY-001: Interactive ASCII-grid rover demo session."""

import subprocess
import sys
from pathlib import Path

from src.cli import run_session

PROJECT_ROOT = Path(__file__).resolve().parent.parent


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
