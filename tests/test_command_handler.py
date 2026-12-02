"""Tests for the Command Handler (COMMAND-BE-001.1)."""

import json

from src.command_handler import handle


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
