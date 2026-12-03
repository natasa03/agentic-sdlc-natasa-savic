"""Tests for the Command Validator (COMMAND-BE-001.3)."""

import pytest

from src.command_validator import ValidationError, validate_commands


def test_command_be_001_3_s1_valid_string_passes_validation():
    # GIVEN the command string is "LRMMLR"
    command_string = "LRMMLR"

    # WHEN the Command Validator processes the string
    # THEN no ValidationError is raised
    try:
        result = validate_commands(command_string)
    except ValidationError:
        pytest.fail("ValidationError was raised for a valid command string")

    # AND the validator returns without error (return value is None)
    assert result is None


def test_command_be_002_1_s1_first_invalid_character_raises_with_position():
    # GIVEN the command string is "MXRM"
    command_string = "MXRM"

    # WHEN validate_commands processes the string
    # THEN a ValidationError is raised with 1-based position
    with pytest.raises(ValidationError) as excinfo:
        validate_commands(command_string)

    assert str(excinfo.value) == "Invalid command 'X' at position 2"
