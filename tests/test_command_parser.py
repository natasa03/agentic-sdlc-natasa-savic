"""Tests for the Command Parser (COMMAND-BE-001.2)."""

from src.command_parser import parse_commands


def test_command_be_001_2_s1_valid_string_is_tokenised_correctly():
    # GIVEN the command string is "LMRMR"
    command_string = "LMRMR"

    # WHEN the Command Parser processes the string
    result = parse_commands(command_string)

    # THEN the result is the list ["L", "M", "R", "M", "R"] with no error raised
    assert result == ["L", "M", "R", "M", "R"]
    # AND the result is a list
    assert isinstance(result, list)
