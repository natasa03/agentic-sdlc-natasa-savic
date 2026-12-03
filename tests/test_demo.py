"""Demo script test — src/demo.py run_demo()."""

from src.demo import run_demo


def test_demo_writes_four_lines_from_real_responses():
    """run_demo produces 4 lines derived from real handler responses."""
    # GIVEN a list to capture output
    lines = []

    # WHEN run_demo is called with list.append as the write callable
    run_demo(write=lines.append)

    # THEN exactly these 4 lines are written, in order
    assert lines == [
        "Grid grid-1 created (5x5)",
        "Rover rover-1 placed at (0, 0) facing N",
        "Commands MMRM executed",
        "Rover rover-1 is now at (1, 2) facing E (status OK)",
    ]
