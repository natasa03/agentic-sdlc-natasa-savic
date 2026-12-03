"""Tests for the Grid Repository (GRID-BE-001.2, GRID-BE-001.3, GRID-BE-001.4)."""

from src.grid_repository import save_grid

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
