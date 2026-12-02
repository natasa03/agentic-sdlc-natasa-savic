"""Command Service — composes handler, validator, parser and orchestrator."""

from collections.abc import Callable

from src.command_handler import handle
from src.command_orchestrator import orchestrate
from src.command_parser import parse_commands
from src.command_validator import validate_commands


def build_handler(invoke_rover: Callable[[str, list[str]], dict]):
    """Return a handler function wired to the given invoke_rover callable.

    The returned handler(event) validates and parses the command string, then
    delegates to the orchestrator with the parsed command list.
    """

    def orchestrate_fn(rover_id: str, command_string: str) -> dict:
        validate_commands(command_string)
        command_list = parse_commands(command_string)
        return orchestrate(rover_id, command_list, invoke_rover)

    def handler(event: dict) -> dict:
        return handle(event, orchestrate_fn)

    return handler
