"""Tests for the Command Orchestrator (COMMAND-BE-001.4)."""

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
