"""Runnable demo — exercises the full grid → rover → commands flow."""

import json

from src.app import build_app
from src.in_memory_table import InMemoryTable


def run_demo(write=print):
    """Run the kata end-to-end and emit four lines through *write*."""
    table = InMemoryTable()
    app = build_app(table)

    # Declare grid-1 (5x5, no obstacles)
    grid_id = "grid-1"
    width, height = 5, 5
    app["put_grid"](
        {
            "pathParameters": {"gridId": grid_id},
            "body": json.dumps({"width": width, "height": height, "obstacles": []}),
        }
    )
    write(f"Grid {grid_id} created ({width}x{height})")

    # Place rover-1
    rover_id = "rover-1"
    start_x, start_y, start_heading = 0, 0, "N"
    app["put_rover"](
        {
            "pathParameters": {"roverId": rover_id},
            "body": json.dumps(
                {
                    "gridId": grid_id,
                    "x": start_x,
                    "y": start_y,
                    "heading": start_heading,
                }
            ),
        }
    )
    write(f"Rover {rover_id} placed at ({start_x}, {start_y}) facing {start_heading}")

    # Execute commands
    command_string = "MMRM"
    result = app["post_commands"](
        {
            "pathParameters": {"roverId": rover_id},
            "body": json.dumps({"commands": command_string}),
        }
    )
    write(f"Commands {command_string} executed")

    body = json.loads(result["body"])
    write(
        f"Rover {rover_id} is now at ({body['x']}, {body['y']}) "
        f"facing {body['heading']} (status {body['status']})"
    )


if __name__ == "__main__":
    run_demo()
