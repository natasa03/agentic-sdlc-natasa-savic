"""Tests for the Grid Repository (GRID-BE-001.2, GRID-BE-001.3, GRID-BE-001.4)."""

import logging

import pytest

from src.grid_repository import GridWriteError, save_grid

# ---------------------------------------------------------------------------
# Fake table used by GRID-BE-001.2 and GRID-BE-001.3 tests
# ---------------------------------------------------------------------------


class FakeTable:
    """Records every put_item call in self.items (insertion order)."""

    def __init__(self):
        self.items = []

    def put_item(self, item):
        self.items.append(item)


# ---------------------------------------------------------------------------
# GRID-BE-001.2-S1
# ---------------------------------------------------------------------------


def test_grid_be_001_2_s1_config_item_written_with_correct_key_and_attributes():
    """GRID-BE-001.2-S1"""
    # GIVEN gridId="grid-1", width=5, height=5
    table = FakeTable()

    # WHEN the Grid Repository writes the grid configuration
    save_grid("grid-1", 5, 5, [], table)

    # THEN a PutItem is issued with PK="GRID#grid-1", SK="CONFIG", width=5,
    # height=5 — AND no error is raised (test reaches this line without
    # exception)
    assert table.items == [
        {"PK": "GRID#grid-1", "SK": "CONFIG", "width": 5, "height": 5}
    ]


# ---------------------------------------------------------------------------
# GRID-BE-001.3-S1
# ---------------------------------------------------------------------------


def test_grid_be_001_3_s1_obstacle_item_written_with_correct_key():
    """GRID-BE-001.3-S1"""
    # GIVEN gridId="grid-1" and obstacle {"x": 2, "y": 3}
    table = FakeTable()

    # WHEN the Grid Repository writes the obstacle
    save_grid("grid-1", 5, 5, [{"x": 2, "y": 3}], table)

    # THEN a PutItem is issued with PK="GRID#grid-1", SK="OBSTACLE#2#3",
    # x=2, y=3 — AND no error is raised (test reaches this line without
    # exception)
    assert table.items == [
        {"PK": "GRID#grid-1", "SK": "CONFIG", "width": 5, "height": 5},
        {"PK": "GRID#grid-1", "SK": "OBSTACLE#2#3", "x": 2, "y": 3},
    ]


# ---------------------------------------------------------------------------
# GRID-BE-001.3-S2
# ---------------------------------------------------------------------------


def test_grid_be_001_3_s2_multiple_obstacles_produce_one_put_item_per_obstacle():
    """GRID-BE-001.3-S2"""
    # GIVEN gridId="grid-1" and obstacles [{"x": 1, "y": 1}, {"x": 3, "y": 4}]
    table = FakeTable()

    # WHEN the Grid Repository writes the obstacles
    save_grid("grid-1", 5, 5, [{"x": 1, "y": 1}, {"x": 3, "y": 4}], table)

    # THEN two PutItem calls are made: one for SK="OBSTACLE#1#1" and one for
    # SK="OBSTACLE#3#4" (CONFIG is first, then the two obstacles in order)
    assert table.items == [
        {"PK": "GRID#grid-1", "SK": "CONFIG", "width": 5, "height": 5},
        {"PK": "GRID#grid-1", "SK": "OBSTACLE#1#1", "x": 1, "y": 1},
        {"PK": "GRID#grid-1", "SK": "OBSTACLE#3#4", "x": 3, "y": 4},
    ]


# ---------------------------------------------------------------------------
# GRID-BE-001.4-S1 (repository side)
# ---------------------------------------------------------------------------


class FailingTable:
    """Always raises on put_item to simulate a DynamoDB infrastructure error."""

    def put_item(self, item):
        raise RuntimeError("DynamoDB unavailable")


def test_grid_be_001_4_s1_put_item_failure_logged_at_error(caplog):
    """GRID-BE-001.4-S1 (repository side)"""
    # GIVEN the Grid Repository attempts to write to DynamoDB and the PutItem
    # call raises an infrastructure exception
    table = FailingTable()

    # WHEN save_grid is called
    with (
        caplog.at_level(logging.ERROR, logger="src.grid_repository"),
        pytest.raises(GridWriteError),
    ):
        save_grid("grid-1", 5, 5, [], table)

    # THEN the exception is caught and logged at ERROR level
    assert any(
        r.levelno == logging.ERROR and r.name == "src.grid_repository"
        for r in caplog.records
    )
