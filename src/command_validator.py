"""Command Validator: validates a command string contains only allowed characters."""


class ValidationError(Exception):
    """Raised when the command string contains a character outside {L, R, M}."""


ALLOWED_COMMANDS = "LRM"


def validate_commands(command_string: str) -> None:
    """Raise ValidationError for the first character outside {L, R, M}.

    The position in the message is 1-based, matching the position a user
    counts in the submitted string.
    """
    for position, command in enumerate(command_string, start=1):
        if command not in ALLOWED_COMMANDS:
            raise ValidationError(f"Invalid command '{command}' at position {position}")
