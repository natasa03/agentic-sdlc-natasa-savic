"""Tests for the Command Orchestrator (COMMAND-BE-001.4)."""

import json
import logging

from src.command_handler import handle
from src.command_orchestrator import orchestrate


def test_command_be_001_4_s1_rover_lambda_returns_ok_orchestrator_propagates_position():
    # GIVEN the Command Validator has passed the command list ["M", "M"]
    # and Rover Lambda is reachable and returns
    # {"x": 0, "y": 2, "heading": "N", "status": "OK"}
    # NOTE: InvocationType RequestResponse is an AWS-specific concern and
    # is not verifiable locally; it is not asserted here.
    rover_id = "rover-1"
    commands = ["M", "M"]
    expected = {"x": 0, "y": 2, "heading": "N", "status": "OK"}
    calls = []

    def fake_invoke_rover(r_id, cmds):
        calls.append((r_id, cmds))
        return expected

    # WHEN the Command Orchestrator invokes Rover Lambda with roverId
    # and the command list
    result = orchestrate(rover_id, commands, fake_invoke_rover)

    # THEN the orchestrator returns {"x": 0, "y": 2, "heading": "N", "status": "OK"}
    # unchanged, and the fake was called once with ("rover-1", ["M", "M"])
    assert result == {"x": 0, "y": 2, "heading": "N", "status": "OK"}
    assert calls == [("rover-1", ["M", "M"])]


def test_command_be_001_4_s2_rover_lambda_returns_404_handler_returns_404():
    """COMMAND-BE-001.4-S2"""
    # ASSUMPTION: invoke_rover returns a flat payload dict with no statusCode key.
    # When the orchestrator sees an "error" key it raises RoverNotFoundError(message).
    # The handler catches RoverNotFoundError and returns HTTP 404.

    # GIVEN the Command Validator has passed the command list ["M"]
    # and Rover Lambda returns the 404 payload {"error": "Rover rover-99 not found"}
    event = {
        "pathParameters": {"roverId": "rover-99"},
        "body": json.dumps({"commands": "M"}),
    }

    def fake_invoke_rover(rover_id, commands):
        # ASSUMPTION: flat payload, no statusCode wrapper
        return {"error": f"Rover {rover_id} not found"}

    def fake_orchestrate(rover_id, commands):
        return orchestrate(rover_id, ["M"], fake_invoke_rover)

    # WHEN the Command Handler is invoked
    response = handle(event, fake_orchestrate)

    # THEN the handler returns HTTP 404 Not Found
    assert response["statusCode"] == 404
    # AND the body is {"error": "Rover rover-99 not found"}
    assert json.loads(response["body"]) == {"error": "Rover rover-99 not found"}


def test_command_be_001_4_s3_invoke_fails_handler_returns_500(caplog):
    """COMMAND-BE-001.4-S3"""
    # GIVEN the Command Validator has passed the command list ["M"]
    # and the Lambda invoke call raises an infrastructure exception
    event = {
        "pathParameters": {"roverId": "rover-1"},
        "body": json.dumps({"commands": "M"}),
    }

    def fake_invoke_rover(rover_id, commands):
        raise RuntimeError("connection timeout")

    def fake_orchestrate(rover_id, commands):
        return orchestrate(rover_id, ["M"], fake_invoke_rover)

    # WHEN the Command Handler processes the error
    with caplog.at_level(logging.ERROR, logger="src.command_orchestrator"):
        response = handle(event, fake_orchestrate)

    # THEN an ERROR-level log record is emitted by the orchestrator's logger
    assert any(
        r.name == "src.command_orchestrator" and r.levelno == logging.ERROR
        for r in caplog.records
    )
    # AND the handler returns HTTP 500 Internal Server Error
    assert response["statusCode"] == 500
    # AND the body is exactly {"error": "Internal error"}
    assert json.loads(response["body"]) == {"error": "Internal error"}
    # AND no stack trace appears in the response body
    assert "Traceback" not in response["body"]
