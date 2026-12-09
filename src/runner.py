"""Step-by-step command runner — sends one letter at a time to post_commands."""

import json

from src.command_validator import validate_commands as _default_validate


def run_steps(rover_id, command_string, post_commands, validate_commands=None):
    """Validate *command_string* then execute each letter as a separate command.

    Args:
        rover_id: the rover to command.
        command_string: the full command string, e.g. ``"MMRM"``.
        post_commands: callable(event) -> response dict, matching the
            ``post_commands`` handler shape returned by ``build_app``.
        validate_commands: callable(str) -> None that raises
            ``ValidationError`` on bad input. Defaults to the standard
            ``src.command_validator.validate_commands``.

    Returns:
        A list of ``(x, y, heading)`` tuples, one per executed letter.

    Raises:
        ValidationError: if the command string contains an invalid character.
    """
    if validate_commands is None:
        validate_commands = _default_validate

    validate_commands(command_string)

    states = []
    for letter in command_string:
        event = {
            "pathParameters": {"roverId": rover_id},
            "body": json.dumps({"commands": letter}),
        }
        response = post_commands(event)
        body = json.loads(response["body"])
        states.append((body["x"], body["y"], body["heading"]))

    return states
