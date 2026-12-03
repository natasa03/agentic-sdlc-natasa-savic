"""Rover Service — wires the Rover Handler to a concrete table."""

from functools import partial

from src.movement_service import apply_commands
from src.rover_handler import execute, handle
from src.rover_repository import get_rover, save_rover


def build_handler(table):
    """Return a one-argument handler bound to *table*."""
    bound_save_rover = partial(save_rover, table=table)

    def handler(event):
        return handle(event, bound_save_rover)

    return handler


def build_invoke_rover(table):
    """Return invoke_rover(rover_id, commands) -> dict, bound to *table*."""

    def invoke_rover(rover_id, commands):
        payload = {"roverId": rover_id, "commands": commands}
        return execute(payload, get_rover, apply_commands, save_rover, table=table)

    return invoke_rover
