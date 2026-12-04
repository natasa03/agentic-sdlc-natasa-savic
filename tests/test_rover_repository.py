"""Tests for the Rover Repository (ROVER-BE-001.2, ROVER-BE-001.3, ROVER-BE-002.4)."""

import logging

import pytest

from src.rover_repository import RoverWriteError, get_rover, save_rover

# ---------------------------------------------------------------------------
# Fake table used by ROVER-BE-001.2 tests
# ---------------------------------------------------------------------------


class FakeTable:
    """Records every put_item call in self.items (insertion order)."""

    def __init__(self):
        self.items = []

    def put_item(self, item):
        self.items.append(item)


# ---------------------------------------------------------------------------
# ROVER-BE-001.2-S1
# ---------------------------------------------------------------------------


def test_rover_be_001_2_s1_state_item_written_with_correct_key_and_attributes():
    """ROVER-BE-001.2-S1"""
    # GIVEN roverId="rover-1", gridId="grid-1", x=0, y=0, heading="N"
    table = FakeTable()

    # WHEN the Rover Repository writes the rover state
    save_rover("rover-1", "grid-1", 0, 0, "N", table)

    # THEN a PutItem is issued with PK="ROVER#rover-1", SK="STATE",
    # gridId="grid-1", x=0, y=0, heading="N"
    # (PK/SK/attributes from architecture ch 5 §5.5, table row
    # "Write / upsert rover state")
    # AND no error is raised (test reaches this line without exception)
    assert table.items == [
        {
            "PK": "ROVER#rover-1",
            "SK": "STATE",
            "gridId": "grid-1",
            "x": 0,
            "y": 0,
            "heading": "N",
        }
    ]


# ---------------------------------------------------------------------------
# ROVER-BE-001.3-S1 (repository side)
# ---------------------------------------------------------------------------


class FailingTable:
    """Always raises on put_item to simulate an infrastructure error."""

    def put_item(self, item):
        raise RuntimeError("storage unavailable")


def test_rover_be_001_3_s1_put_item_failure_logged_at_error(caplog):
    """ROVER-BE-001.3-S1 (repository side)"""
    # GIVEN the Rover Repository attempts to write the rover STATE item
    # and the PutItem call raises an infrastructure exception
    table = FailingTable()

    # WHEN save_rover is called
    with (
        caplog.at_level(logging.ERROR, logger="src.rover_repository"),
        pytest.raises(RoverWriteError),
    ):
        save_rover("rover-1", "grid-1", 0, 0, "N", table)

    # THEN the exception is caught and logged at ERROR level
    assert any(
        r.levelno == logging.ERROR and r.name == "src.rover_repository"
        for r in caplog.records
    )


# ---------------------------------------------------------------------------
# Fake table used by ROVER-BE-002.4 tests
# ---------------------------------------------------------------------------


class FakeReadTable:
    """Supports get_item(pk, sk) backed by a dict seeded at construction."""

    def __init__(self, items=None):
        self._store = {(item["PK"], item["SK"]): item for item in (items or [])}

    def put_item(self, item):
        self._store[(item["PK"], item["SK"])] = item

    def get_item(self, pk, sk):
        return self._store.get((pk, sk))


# ---------------------------------------------------------------------------
# ROVER-BE-002.4-S1
# ---------------------------------------------------------------------------


def test_rover_be_002_4_s1_existing_rover_state_item_returned_as_attribute_dict():
    """ROVER-BE-002.4-S1"""
    # GIVEN the table contains PK=ROVER#rover-1, SK=STATE with known attributes
    item = {
        "PK": "ROVER#rover-1",
        "SK": "STATE",
        "gridId": "grid-1",
        "x": 0,
        "y": 0,
        "heading": "N",
    }
    table = FakeReadTable(items=[item])

    # WHEN get_rover("rover-1", table) is called
    result = get_rover("rover-1", table)

    # THEN the return value is the full attribute dict
    assert result == {
        "PK": "ROVER#rover-1",
        "SK": "STATE",
        "gridId": "grid-1",
        "x": 0,
        "y": 0,
        "heading": "N",
    }


# ---------------------------------------------------------------------------
# ROVER-BE-002.4-S2
# ---------------------------------------------------------------------------


def test_rover_be_002_4_s2_missing_rover_returns_none():
    """ROVER-BE-002.4-S2"""
    # GIVEN no item with PK=ROVER#rover-99, SK=STATE exists in the table
    table = FakeReadTable(items=[])

    # WHEN get_rover("rover-99", table) is called
    result = get_rover("rover-99", table)

    # THEN the return value is None and no exception is raised
    assert result is None
