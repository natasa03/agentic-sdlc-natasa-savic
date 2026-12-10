"""DEMO-BE-001.1: pure ASCII grid rendering in src/grid_view.py."""


def test_demo_be_001_1_s2_heading_chars_esw():
    """DEMO-BE-001.1-S2: rover heading characters for E, S and W."""
    from src.grid_view import render

    # GIVEN a 1x1 grid (width 1, height 1), no obstacles, rover at 0,0
    # WHEN render(...) is called with heading="E"
    result_e = render(grid_width=1, grid_height=1, obstacles=[], x=0, y=0, heading="E")

    # THEN the heading "E" call returns a string containing > and no ^
    assert ">" in result_e
    assert "^" not in result_e

    # WHEN render(...) is called with heading="S"
    result_s = render(grid_width=1, grid_height=1, obstacles=[], x=0, y=0, heading="S")

    # THEN the heading "S" call returns a string containing v
    assert "v" in result_s

    # WHEN render(...) is called with heading="W"
    result_w = render(grid_width=1, grid_height=1, obstacles=[], x=0, y=0, heading="W")

    # THEN the heading "W" call returns a string containing <
    assert "<" in result_w


def test_demo_be_001_1_s1_renders_grid_cell_by_cell():
    # GIVEN a 5x5 grid, obstacles [(1, 2)], rover at x=0, y=0, heading N
    from src.grid_view import render

    # WHEN render(grid_width=5, grid_height=5, obstacles=[(1, 2)],
    # x=0, y=0, heading="N") is called
    result = render(
        grid_width=5, grid_height=5, obstacles=[(1, 2)], x=0, y=0, heading="N"
    )

    # THEN the result is a string of 5 lines joined by newlines
    lines = result.split("\n")
    assert len(lines) == 5

    # THEN each line has 5 cell characters separated by single spaces
    for line in lines:
        assert len(line.split(" ")) == 5
        assert len(line) == 9  # 5 cells + 4 single spaces

    # THEN line 1 (index 0) is row y=4 and line 5 is row y=0
    assert lines[0] == ". . . . ."
    assert lines[4] == "^ . . . ."

    # THEN the # is at column x=1 of the line for y=2
    assert lines[2].split(" ")[1] == "#"

    # THEN the ^ is at column x=0 of the line for y=0
    assert lines[4].split(" ")[0] == "^"

    # THEN every other cell is `.`
    assert lines[1] == ". . . . ."
    assert lines[2] == ". # . . ."
    assert lines[3] == ". . . . ."
