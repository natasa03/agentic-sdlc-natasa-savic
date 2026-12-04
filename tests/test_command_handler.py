"""Tests for the Command Handler (COMMAND-BE-001.1)."""

import json

from src.command_handler import handle
from src.command_validator import ValidationError


def test_command_be_001_1_s1_well_formed_request_is_parsed_and_forwarded():
    # GIVEN an API Gateway proxy event with roverId="rover-1"
    # and body {"commands": "MML"}
    event = {
        "pathParameters": {"roverId": "rover-1"},
        "body": json.dumps({"commands": "MML"}),
    }
    calls = []

    def recording_orchestrate(rover_id, commands):
        calls.append((rover_id, commands))

    # WHEN the Command Handler is invoked
    handle(event, recording_orchestrate)

    # THEN the orchestrator is called once with ("rover-1", "MML")
    assert calls == [("rover-1", "MML")]


def test_command_be_002_2_s1_validation_error_produces_400_response():
    # GIVEN the orchestrate function raises a ValidationError
    def raising_orchestrate(rover_id, commands):
        raise ValidationError("Invalid command 'X' at position 2")

    event = {
        "pathParameters": {"roverId": "rover-1"},
        "body": json.dumps({"commands": "MXRM"}),
    }

    # WHEN the Command Handler processes the event
    response = handle(event, raising_orchestrate)

    # THEN the response is 400 with the validator's error body
    assert response["statusCode"] == 400
    assert json.loads(response["body"]) == {
        "error": "Invalid command 'X' at position 2"
    }
