"""Movement Service — pure function for applying rover commands."""

_TURN_LEFT = {"N": "W", "W": "S", "S": "E", "E": "N"}
_TURN_RIGHT = {"N": "E", "E": "S", "S": "W", "W": "N"}
_MOVE_DELTA = {"N": (0, 1), "E": (1, 0), "S": (0, -1), "W": (-1, 0)}


def apply_commands(state, commands, check_move=None):
    """Apply a list of L/R/M commands to a rover state dict.

    Args:
        state: dict with keys x, y, heading.
        commands: list of "L", "R", or "M".
        check_move: optional callable(x, y) -> decision dict. When it
            blocks a move, the sequence stops at the last safe position.

    Returns:
        New state dict with updated x, y, heading. When a move is
        blocked, also "status": "BLOCKED" and the decision "reason".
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
            target_x = x + dx
            target_y = y + dy
            if check_move is not None:
                decision = check_move(target_x, target_y)
                if not decision["allowed"]:
                    return {
                        "x": x,
                        "y": y,
                        "heading": heading,
                        "status": "BLOCKED",
                        "reason": decision["reason"],
                    }
            x = target_x
            y = target_y

    return {"x": x, "y": y, "heading": heading}
