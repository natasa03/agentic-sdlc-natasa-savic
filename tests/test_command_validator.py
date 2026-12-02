"""Tests for the Command Validator (COMMAND-BE-001.3)."""

from src.command_validator import validate_commands


def test_command_be_001_3_s1_valid_string_passes_validation():
    # GIVEN the command string is "LRMMLR"
    command_string = "LRMMLR"

    # WHEN the Command Validator processes the string
    # THEN no ValidationError is raised and the validator returns without error
    validate_commands(command_string)
