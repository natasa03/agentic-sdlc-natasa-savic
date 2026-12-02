"""Command Orchestrator — invokes Rover Lambda and returns the result."""

from collections.abc import Callable


class RoverNotFoundError(Exception):
    """Raised when Rover Lambda returns a payload with an 'error' key (rover not found).

    ASSUMPTION: invoke_rover returns a flat payload dict with no statusCode wrapper.
    A payload containing an 'error' key signals a 404 (rover not found) from Rover
    Lambda.
    """


def orchestrate(
    rover_id: str,
    commands: list[str],
    invoke_rover: Callable[[str, list[str]], dict],
) -> dict:
    result = invoke_rover(rover_id, commands)

    if "error" in result:
        # ASSUMPTION: a payload with an "error" key means Rover Lambda returned
        # a 404 (rover not found). The error message is taken from the payload.
        raise RoverNotFoundError(result["error"])

    return result
