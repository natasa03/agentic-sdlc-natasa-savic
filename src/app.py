"""Composition root — builds all three handlers wired to a single table."""

import src.auth_wrapper as auth_wrapper
import src.command_service as command_service
import src.grid_service as grid_service
import src.rover_service as rover_service


def build_app(table, publish=None, verify_token=None):
    """Return a dict of three one-argument handlers bound to *table*.

    Args:
        table: the backing store shared by all handlers.
        publish: optional callable(event_dict). When given, movement
            events are published after a command sequence.
        verify_token: optional callable(token) returning bool. When
            given, every handler rejects requests without a valid
            token; when None, nothing is enforced.

    Keys:
        "put_grid"       — handles PUT /grids/{gridId}
        "put_rover"      — handles PUT /rovers/{roverId}
        "post_commands"  — handles POST /rovers/{roverId}/commands
    """
    invoke_rover = rover_service.build_invoke_rover(table, publish=publish)
    handlers = {
        "put_grid": grid_service.build_handler(table),
        "put_rover": rover_service.build_handler(table),
        "post_commands": command_service.build_handler(invoke_rover),
    }
    if verify_token is None:
        return handlers
    return {
        name: auth_wrapper.build_auth_wrapper(handler, verify_token)
        for name, handler in handlers.items()
    }
