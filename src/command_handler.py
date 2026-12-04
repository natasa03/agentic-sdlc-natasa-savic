"""Command Handler — entry point for POST /rovers/{roverId}/commands."""

import json

from src.command_orchestrator import RoverInvokeError, RoverNotFoundError
from src.command_validator import ValidationError


def handle(event, orchestrate):
    rover_id = event["pathParameters"]["roverId"]
    body = json.loads(event["body"])
    commands = body["commands"]

    try:
        result = orchestrate(rover_id, commands)
    except ValidationError as exc:
        return {
            "statusCode": 400,
            "body": json.dumps({"error": str(exc)}),
        }
    except RoverNotFoundError as exc:
        return {
            "statusCode": 404,
            "body": json.dumps({"error": str(exc)}),
        }
    except RoverInvokeError:
        return {
            "statusCode": 500,
            "body": json.dumps({"error": "Internal error"}),
        }

    return {
        "statusCode": 200,
        "body": json.dumps(result),
    }
