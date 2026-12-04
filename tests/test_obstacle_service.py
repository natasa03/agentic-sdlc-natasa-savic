"""Obstacle Service tests — GRID-BE-003.1."""

from src.in_memory_table import InMemoryTable
from src.obstacle_service import check_obstacle

# ---------------------------------------------------------------------------
# GRID-BE-003.1-S1
# ---------------------------------------------------------------------------


def test_grid_be_003_1_s1_position_with_no_obstacle_item_is_allowed():
    """GRID-BE-003.1-S1"""
    # GIVEN the table contains PK=GRID#grid-1, SK=CONFIG with width=5, height=5
    # AND no item exists at PK=GRID#grid-1, SK=OBSTACLE#0#2
    table = InMemoryTable()
    table.put_item({"PK": "GRID#grid-1", "SK": "CONFIG", "width": 5, "height": 5})

    # WHEN check_obstacle(grid_id="grid-1", x=0, y=2, table=table) is called
    result = check_obstacle(grid_id="grid-1", x=0, y=2, table=table)

    # THEN the return value is {"allowed": True}
    assert result == {"allowed": True}


# ---------------------------------------------------------------------------
# GRID-BE-003.1-S2
# ---------------------------------------------------------------------------


def test_grid_be_003_1_s2_position_with_obstacle_item_is_blocked():
    """GRID-BE-003.1-S2"""
    # GIVEN the table contains item PK=GRID#grid-1, SK=OBSTACLE#0#2
    # with x=0, y=2
    table = InMemoryTable()
    table.put_item({"PK": "GRID#grid-1", "SK": "OBSTACLE#0#2", "x": 0, "y": 2})

    # AND the position to check is x=0, y=2

    # WHEN check_obstacle(grid_id="grid-1", x=0, y=2, table=table) is called
    result = check_obstacle(grid_id="grid-1", x=0, y=2, table=table)

    # THEN the return value is {"allowed": False, "reason": "obstacle"}
    assert result == {"allowed": False, "reason": "obstacle"}
