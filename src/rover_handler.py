"""Rover Handler — entry point for PUT /rovers/{roverId}."""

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
