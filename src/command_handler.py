"""Command Handler — entry point for POST /rovers/{roverId}/commands."""

import json

from src.command_orchestrator import RoverNotFoundError


def handle(event, orchestrate):
    rover_id = event["pathParameters"]["roverId"]
    body = json.loads(event["body"])
    commands = body["commands"]

    try:
        orchestrate(rover_id, commands)
    except RoverNotFoundError as exc:
        return {
            "statusCode": 404,
            "body": json.dumps({"error": str(exc)}),
        }
