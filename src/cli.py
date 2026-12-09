"""Interactive ASCII-grid rover demo session.

Entry point: ``python -m src.cli``
"""

import json

from src.app import build_app
from src.grid_view import render
from src.in_memory_table import InMemoryTable

INTRO = "Mars Rover interactive session. Enter an empty line to quit."

_GRID_ID = "grid-1"
_ROVER_ID = "rover-1"


def _ask(read, write, prompt, default):
    """Ask a question; return *default* if the user enters an empty line."""
    answer = read(prompt)
    return answer if answer.strip() else default


def _setup(read, write, app):
    """Prompt for grid and rover parameters; call put_grid and put_rover."""
    width = int(_ask(read, write, "Grid width (default 5): ", "5"))
    height = int(_ask(read, write, "Grid height (default 5): ", "5"))

    obs_input = _ask(read, write, "Obstacles as 'x,y ...' (default none): ", "")
    obstacles = []
    if obs_input.strip():
        for pair in obs_input.strip().split():
            ox, oy = pair.split(",")
            obstacles.append({"x": int(ox), "y": int(oy)})

    rover_input = _ask(read, write, "Rover start as 'x,y,H' (default 0,0,N): ", "0,0,N")
    rx, ry, rh = rover_input.strip().split(",")
    rx, ry = int(rx), int(ry)

    app["put_grid"](
        {
            "pathParameters": {"gridId": _GRID_ID},
            "body": json.dumps(
                {"width": width, "height": height, "obstacles": obstacles}
            ),
        }
    )
    app["put_rover"](
        {
            "pathParameters": {"roverId": _ROVER_ID},
            "body": json.dumps({"gridId": _GRID_ID, "x": rx, "y": ry, "heading": rh}),
        }
    )

    obstacle_tuples = [(o["x"], o["y"]) for o in obstacles]
    grid_str = render(width, height, obstacle_tuples, rx, ry, rh)
    write(grid_str)


def run_session(read=input, write=print, app=None):
    """Run the interactive session; an empty command line ends it."""
    write(INTRO)
    if app is None:
        app = build_app(InMemoryTable())

    _setup(read, write, app)

    read("Commands (empty to quit): ")


if __name__ == "__main__":
    run_session()
