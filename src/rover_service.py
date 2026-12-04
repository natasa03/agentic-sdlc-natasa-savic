"""Rover Service — wires the Rover Handler to a concrete table."""

from functools import partial

from src.boundary_service import check_boundary
from src.grid_handler import check_move
from src.grid_repository import get_grid
from src.movement_service import apply_commands
from src.obstacle_service import check_obstacle
from src.rover_handler import execute, handle
from src.rover_repository import get_rover, save_rover


def _build_make_check_move(table):
    """Return make_check_move(grid_id) -> check(x, y) -> decision dict."""

    def make_check_move(grid_id):
        def check(x, y):
            if get_grid(grid_id, table) is None:
                # The rover's grid is optional for ROVER-STORY-002
                # (Assumption 11): with no stored grid there is no
                # boundary to check, so every move is allowed.
                return {"allowed": True}
            payload = {"gridId": grid_id, "x": x, "y": y}
            return check_move(
                payload,
                partial(get_grid, table=table),
                check_boundary,
                check_obstacle=partial(check_obstacle, table=table),
            )

        return check

    return make_check_move


def build_handler(table):
    """Return a one-argument handler bound to *table*."""
    bound_save_rover = partial(save_rover, table=table)

    def handler(event):
        return handle(event, bound_save_rover)

    return handler


def build_invoke_rover(table, publish=None):
    """Return invoke_rover(rover_id, commands) -> dict, bound to *table*."""

    def invoke_rover(rover_id, commands):
        payload = {"roverId": rover_id, "commands": commands}
        make_check_move = _build_make_check_move(table)
        return execute(
            payload,
            get_rover,
            apply_commands,
            save_rover,
            table=table,
            make_check_move=make_check_move,
            publish=publish,
        )

    return invoke_rover
