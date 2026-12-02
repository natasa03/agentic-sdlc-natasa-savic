"""Command Handler — entry point for POST /rovers/{roverId}/commands."""

import json


def handle(event, orchestrate):
    rover_id = event["pathParameters"]["roverId"]
    body = json.loads(event["body"])
    commands = body["commands"]
    orchestrate(rover_id, commands)
