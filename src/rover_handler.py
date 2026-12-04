"""Rover Handler — entry point for PUT /rovers/{roverId} and invoke execute."""

import json

from src.event_publisher import publish_event
from src.rover_repository import RoverWriteError


def handle(event, save_rover):
    rover_id = event["pathParameters"]["roverId"]
    body = json.loads(event["body"])
    try:
        save_rover(rover_id, body["gridId"], body["x"], body["y"], body["heading"])
    except RoverWriteError:
        return {"statusCode": 500, "body": json.dumps({"error": "Internal error"})}
    return {"statusCode": 200, "body": json.dumps({})}


def execute(
    payload,
    get_rover,
    apply_commands,
    save_rover,
    table,
    make_check_move=None,
    publish=None,
):
    """Execute a command list against a rover's stored state.

    Args:
        payload: dict with keys "roverId" and "commands".
        get_rover: callable(rover_id, table) -> item dict or None.
        apply_commands: callable(state, commands) -> new state dict.
        save_rover: callable(rover_id, grid_id, x, y, heading, table).
        table: the backing store passed through to get_rover and save_rover.
        make_check_move: optional callable(grid_id) -> check_move(x, y)
            -> decision dict. When given, each move is checked before it
            is applied.
        publish: optional callable(event_dict). When given, a movement
            event is published after the new state is saved.

    Returns:
        dict with x, y, heading, status="OK" (or "BLOCKED" with a
        reason when a move is blocked), or {"error": "..."}.
    """
    rover_id = payload["roverId"]
    commands = payload["commands"]

    item = get_rover(rover_id, table)
    if item is None:
        return {"error": f"Rover {rover_id} not found"}

    state = {"x": item["x"], "y": item["y"], "heading": item["heading"]}
    blocked_at = None
    if make_check_move is not None:
        check_move = make_check_move(item["gridId"])
        if publish is not None:

            def recording_check(x, y):
                decision = check_move(x, y)
                nonlocal blocked_at
                if not decision["allowed"]:
                    blocked_at = {"x": x, "y": y}
                return decision

            new_state = apply_commands(state, commands, check_move=recording_check)
        else:
            new_state = apply_commands(state, commands, check_move=check_move)
    else:
        new_state = apply_commands(state, commands)

    save_rover(
        rover_id,
        item["gridId"],
        new_state["x"],
        new_state["y"],
        new_state["heading"],
        table,
    )

    response = {"status": "OK", **new_state}

    if publish is not None:
        internal_result = {"roverId": rover_id, **response}
        if response["status"] == "BLOCKED" and blocked_at is not None:
            internal_result["blockedAt"] = blocked_at
        publish_event(internal_result, publish)

    return response
