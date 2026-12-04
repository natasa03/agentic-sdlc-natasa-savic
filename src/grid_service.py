"""Grid Service — wires the Grid Handler to a concrete table."""

from functools import partial

from src.grid_handler import handle
from src.grid_repository import save_grid


def build_handler(table):
    """Return a one-argument handler bound to *table*."""
    bound_save_grid = partial(save_grid, table=table)

    def handler(event):
        return handle(event, bound_save_grid)

    return handler
