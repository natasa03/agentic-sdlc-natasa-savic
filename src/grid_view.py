"""Pure ASCII grid rendering for the local demo (DEMO-BE-001.1)."""

HEADING_CHARS = {"N": "^", "E": ">", "S": "v", "W": "<"}


def render(grid_width, grid_height, obstacles, x, y, heading):
    """Render the grid as lines, top row = highest y (DEMO-BE-001.1-S1)."""
    obstacle_set = {(ox, oy) for ox, oy in obstacles}
    rover_char = HEADING_CHARS[heading]
    lines = []
    for row_y in range(grid_height - 1, -1, -1):
        cells = []
        for col_x in range(grid_width):
            if (col_x, row_y) in obstacle_set:
                cells.append("#")
            elif col_x == x and row_y == y:
                cells.append(rover_char)
            else:
                cells.append(".")
        lines.append(" ".join(cells))
    return "\n".join(lines)
