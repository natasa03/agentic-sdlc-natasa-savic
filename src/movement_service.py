"""Movement Service — pure function for applying rover commands."""

_TURN_LEFT = {"N": "W", "W": "S", "S": "E", "E": "N"}
_TURN_RIGHT = {"N": "E", "E": "S", "S": "W", "W": "N"}
_MOVE_DELTA = {"N": (0, 1), "E": (1, 0), "S": (0, -1), "W": (-1, 0)}


def apply_commands(state, commands):
    """Apply a list of L/R/M commands to a rover state dict.

    Args:
        state: dict with keys x, y, heading.
        commands: list of "L", "R", or "M".

    Returns:
        New state dict with updated x, y, heading.
    """
    x = state["x"]
    y = state["y"]
    heading = state["heading"]

    for cmd in commands:
        if cmd == "L":
            heading = _TURN_LEFT[heading]
        elif cmd == "R":
            heading = _TURN_RIGHT[heading]
        elif cmd == "M":
            dx, dy = _MOVE_DELTA[heading]
            x += dx
            y += dy

    return {"x": x, "y": y, "heading": heading}
