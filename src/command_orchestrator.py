"""Command Orchestrator — invokes Rover Lambda and returns the result."""

from collections.abc import Callable


def orchestrate(
    rover_id: str,
    commands: list[str],
    invoke_rover: Callable[[str, list[str]], dict],
) -> dict:
    return invoke_rover(rover_id, commands)
