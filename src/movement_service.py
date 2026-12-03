"""Movement Service — pure function for applying rover commands."""

_TURN_LEFT = {"N": "W", "W": "S", "S": "E", "E": "N"}
_TURN_RIGHT = {"N": "E", "E": "S", "S": "W", "W": "N"}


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

    return {"x": x, "y": y, "heading": heading}
