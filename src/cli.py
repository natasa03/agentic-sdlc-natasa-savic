"""Interactive ASCII-grid rover demo session.

Entry point: ``python -m src.cli``
"""

import json

from src.app import build_app
from src.command_validator import ValidationError
from src.grid_view import render
from src.in_memory_table import InMemoryTable
from src.runner import run_steps

INTRO = "Mars Rover interactive session. Enter an empty line to quit."

_GRID_ID = "grid-1"
_ROVER_ID = "rover-1"
_VALID_HEADINGS = {"N", "E", "S", "W"}


def _ask(read, write, prompt, default):
    """Ask a question; return *default* if the user enters an empty line."""
    answer = read(prompt)
    return answer if answer.strip() else default


def _ask_int(read, write, prompt, default_str):
    """Ask for an integer; retry with an error message if the input is not a number."""
    while True:
        raw = _ask(read, write, prompt, default_str)
        try:
            return int(raw)
        except ValueError:
            write(f"Invalid value '{raw}': must be a whole number. Please try again.")


def _ask_obstacles(read, write, width, height):
    """Ask for obstacles; retry if any coordinate is out of bounds."""
    while True:
        obs_input = _ask(read, write, "Obstacles as 'x,y ...' (default none): ", "")
        obstacles = []
        valid = True
        if obs_input.strip():
            try:
                for pair in obs_input.strip().split():
                    ox, oy = pair.split(",")
                    ox, oy = int(ox), int(oy)
                    if not (0 <= ox < width and 0 <= oy < height):
                        write(
                            f"Obstacle '{pair}' is out of bounds for a "
                            f"{width}x{height} grid "
                            f"(valid range x: 0-{width - 1},"
                            f" y: 0-{height - 1}). Please try again."
                        )
                        valid = False
                        break
                    obstacles.append({"x": ox, "y": oy})
            except ValueError:
                write(
                    f"Invalid obstacle format '{obs_input}':"
                    " use 'x,y' pairs. Please try again."
                )
                valid = False
        if valid:
            return obstacles


def _ask_rover_start(read, write, obstacles):
    """Ask for rover start (x,y,H); retry if on an obstacle or heading is invalid."""
    obstacle_set = {(o["x"], o["y"]) for o in obstacles}
    while True:
        raw = _ask(read, write, "Rover start as 'x,y,H' (default 0,0,N): ", "0,0,N")
        try:
            parts = raw.strip().split(",")
            if len(parts) != 3:
                raise ValueError("expected x,y,H")
            rx, ry, rh = int(parts[0]), int(parts[1]), parts[2].strip().upper()
        except ValueError:
            write(
                f"Invalid format '{raw}': use 'x,y,H' where x and y are numbers "
                "and H is N/E/S/W. Please try again."
            )
            continue
        if rh not in _VALID_HEADINGS:
            write(
                f"Invalid heading '{rh}': must be one of N, E, S, W. Please try again."
            )
            continue
        if (rx, ry) in obstacle_set:
            write(
                f"Position ({rx},{ry}) is occupied by an obstacle."
                " Please choose a different start."
            )
            continue
        return rx, ry, rh


def _setup(read, write, app):
    """Prompt for grid and rover parameters; call put_grid and put_rover.

    Returns:
        (width, height, obstacles) so the caller can render grids in the
        command loop.
    """
    width = _ask_int(read, write, "Grid width (default 5): ", "5")
    height = _ask_int(read, write, "Grid height (default 5): ", "5")

    obstacles = _ask_obstacles(read, write, width, height)

    rx, ry, rh = _ask_rover_start(read, write, obstacles)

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

    return width, height, obstacles


def _run_commands(read, write, app, width, height, obstacles):
    """Loop on command input; execute each string one letter at a time."""
    obstacle_tuples = [(o["x"], o["y"]) for o in obstacles]

    while True:
        raw = read("Commands (empty to quit): ")
        if not raw.strip():
            break
        try:
            steps = run_steps(
                rover_id=_ROVER_ID,
                command_string=raw.strip(),
                post_commands=app["post_commands"],
            )
        except ValidationError as exc:
            write(str(exc))
            continue

        for x, y, heading in steps:
            write("")
            write(render(width, height, obstacle_tuples, x, y, heading))

        if steps.stop_reason is not None:
            write(f"Blocked: {steps.stop_reason}")


def run_session(read=input, write=print, app=None):
    """Run the interactive session; an empty command line ends it."""
    write(INTRO)
    if app is None:
        app = build_app(InMemoryTable())

    width, height, obstacles = _setup(read, write, app)
    _run_commands(read, write, app, width, height, obstacles)


if __name__ == "__main__":
    run_session()
