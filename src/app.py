"""Composition root — builds all three handlers wired to a single table."""

import src.command_service as command_service
import src.grid_service as grid_service
import src.rover_service as rover_service


def build_app(table, publish=None):
    """Return a dict of three one-argument handlers bound to *table*.

    Args:
        table: the backing store shared by all handlers.
        publish: optional callable(event_dict). When given, movement
            events are published after a command sequence.

    Keys:
        "put_grid"       — handles PUT /grids/{gridId}
        "put_rover"      — handles PUT /rovers/{roverId}
        "post_commands"  — handles POST /rovers/{roverId}/commands
    """
    invoke_rover = rover_service.build_invoke_rover(table, publish=publish)
    return {
        "put_grid": grid_service.build_handler(table),
        "put_rover": rover_service.build_handler(table),
        "post_commands": command_service.build_handler(invoke_rover),
    }
