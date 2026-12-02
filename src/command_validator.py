"""Command Validator: validates a command string contains only allowed characters."""


class ValidationError(Exception):
    """Raised when the command string contains a character outside {L, R, M}."""


def validate_commands(command_string: str) -> None:
    """Accept a command string. No validation logic yet."""
