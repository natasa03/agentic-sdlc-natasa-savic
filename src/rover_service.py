"""Rover Service — wires the Rover Handler to a concrete table."""

from functools import partial

from src.rover_handler import handle
from src.rover_repository import save_rover


def build_handler(table):
    """Return a one-argument handler bound to *table*."""
    bound_save_rover = partial(save_rover, table=table)

    def handler(event):
        return handle(event, bound_save_rover)

    return handler
