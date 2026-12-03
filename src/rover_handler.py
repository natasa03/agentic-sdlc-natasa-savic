"""Rover Handler — entry point for PUT /rovers/{roverId} and invoke execute."""

import json

from src.rover_repository import RoverWriteError


def handle(event, save_rover):
    rover_id = event["pathParameters"]["roverId"]
    body = json.loads(event["body"])
    try:
        save_rover(rover_id, body["gridId"], body["x"], body["y"], body["heading"])
    except RoverWriteError:
        return {"statusCode": 500, "body": json.dumps({"error": "Internal error"})}
    return {"statusCode": 200, "body": json.dumps({})}


def execute(payload, get_rover, apply_commands, save_rover, table):
    """Execute a command list against a rover's stored state.

    Args:
        payload: dict with keys "roverId" and "commands".
        get_rover: callable(rover_id, table) -> item dict or None.
        apply_commands: callable(state, commands) -> new state dict.
        save_rover: callable(rover_id, grid_id, x, y, heading, table).
        table: the backing store passed through to get_rover and save_rover.

    Returns:
        dict with x, y, heading, status="OK", or {"error": "..."}.
    """
    rover_id = payload["roverId"]
    commands = payload["commands"]

    item = get_rover(rover_id, table)
    if item is None:
        return {"error": f"Rover {rover_id} not found"}

    state = {"x": item["x"], "y": item["y"], "heading": item["heading"]}
    new_state = apply_commands(state, commands)

    save_rover(
        rover_id,
        item["gridId"],
        new_state["x"],
        new_state["y"],
        new_state["heading"],
        table,
    )

    return {**new_state, "status": "OK"}
