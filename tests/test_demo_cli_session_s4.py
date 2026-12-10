"""DEMO-STORY-001-S4: grid is drawn with one char per cell, top row = highest y."""


def _fake_app():
    """Return a minimal stub app that records calls and returns 200 OK."""

    def put_grid(event):
        return {"statusCode": 200, "body": "{}"}

    def put_rover(event):
        return {"statusCode": 200, "body": "{}"}

    return {"put_grid": put_grid, "put_rover": put_rover}


def _session_output(heading):
    """Run a session with a 5x5 grid, obstacle at 1,2, rover at 0,0 with *heading*."""
    from src.cli import run_session

    answers = iter(["5", "5", "1,2", f"0,0,{heading}", ""])
    output = []
    run_session(
        read=lambda _prompt="": next(answers),
        write=output.append,
        app=_fake_app(),
    )
    # output[0] is the intro line; output[1] is the drawn grid string
    return output[1]


def test_demo_story_001_s4_grid_has_five_lines_of_five_cells():
    """DEMO-STORY-001-S4: output is 5 lines, each with 5 cells separated by spaces."""
    # GIVEN a 5x5 grid with obstacle at 1,2 and rover at 0,0 heading N
    # WHEN the session draws the grid
    grid_str = _session_output("N")

    # THEN the output is 5 lines
    lines = grid_str.split("\n")
    assert len(lines) == 5

    # THEN each line has exactly 5 cell characters separated by single spaces
    for line in lines:
        cells = line.split(" ")
        assert len(cells) == 5


def test_demo_story_001_s4_top_row_is_y4_bottom_row_is_y0():
    """DEMO-STORY-001-S4: top line represents y=4, bottom line represents y=0."""
    # GIVEN a 5x5 grid with obstacle at 1,2 and rover at 0,0 heading N
    # WHEN the session draws the grid
    grid_str = _session_output("N")
    lines = grid_str.split("\n")

    # THEN the top line (index 0) is y=4: all empty cells
    assert lines[0] == ". . . . ."

    # THEN the bottom line (index 4) is y=0: rover ^ at column 0, rest empty
    assert lines[4] == "^ . . . ."


def test_demo_story_001_s4_obstacle_renders_as_hash_at_1_2():
    """DEMO-STORY-001-S4: obstacle cell at x=1, y=2 renders as #."""
    # GIVEN a 5x5 grid with obstacle at 1,2 and rover at 0,0 heading N
    # WHEN the session draws the grid
    grid_str = _session_output("N")
    lines = grid_str.split("\n")

    # THEN # appears at column x=1 on the line for y=2 (index 2 from the top)
    # Row index 0 → y=4, index 1 → y=3, index 2 → y=2
    row_y2 = lines[2]
    assert row_y2.split(" ")[1] == "#"


def test_demo_story_001_s4_empty_cells_are_dots():
    """DEMO-STORY-001-S4: every cell that is not the rover or obstacle is '.'."""
    # GIVEN a 5x5 grid with obstacle at 1,2 and rover at 0,0 heading N
    # WHEN the session draws the grid
    grid_str = _session_output("N")
    lines = grid_str.split("\n")

    # THEN all non-rover, non-obstacle cells are '.'
    # row y=4 (index 0): all dots
    assert lines[0] == ". . . . ."
    # row y=3 (index 1): all dots
    assert lines[1] == ". . . . ."
    # row y=2 (index 2): obstacle at x=1, rest dots
    assert lines[2] == ". # . . ."
    # row y=1 (index 3): all dots
    assert lines[3] == ". . . . ."


def test_demo_story_001_s4_rover_heading_chars_e_s_w():
    """DEMO-STORY-001-S4: rover at 0,0 renders > for E, v for S, < for W."""
    # GIVEN the same 5x5 grid with obstacle at 1,2, rover at 0,0

    # WHEN heading is E
    grid_e = _session_output("E")
    # THEN the rover cell at x=0, y=0 (bottom-left, index 4 line, cell 0) is '>'
    assert grid_e.split("\n")[4].split(" ")[0] == ">"

    # WHEN heading is S
    grid_s = _session_output("S")
    # THEN the rover cell renders as 'v'
    assert grid_s.split("\n")[4].split(" ")[0] == "v"

    # WHEN heading is W
    grid_w = _session_output("W")
    # THEN the rover cell renders as '<'
    assert grid_w.split("\n")[4].split(" ")[0] == "<"
