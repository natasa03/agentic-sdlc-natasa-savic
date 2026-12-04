"""End-to-end tests for ROVER-STORY-002: execute commands on a rover."""

from src.in_memory_table import InMemoryTable
from src.rover_service import build_invoke_rover


def _seed_rover(table, rover_id, grid_id, x, y, heading):
    table.put_item(
        {
            "PK": f"ROVER#{rover_id}",
            "SK": "STATE",
            "gridId": grid_id,
            "x": x,
            "y": y,
            "heading": heading,
        }
    )


# ---------------------------------------------------------------------------
# ROVER-STORY-002-S1
# ---------------------------------------------------------------------------


def test_rover_story_002_s1_turn_left_heading_changes_state_updated():
    """ROVER-STORY-002-S1"""
    # GIVEN rover-1 exists at x=2, y=3, heading="N" on grid-1
    table = InMemoryTable()
    _seed_rover(table, "rover-1", "grid-1", 2, 3, "N")
    invoke_rover = build_invoke_rover(table)

    # WHEN the invoke payload is {"roverId": "rover-1", "commands": ["L"]}
    result = invoke_rover("rover-1", ["L"])

    # THEN the returned payload is {"x": 2, "y": 3, "heading": "W", "status": "OK"}
    assert result == {"x": 2, "y": 3, "heading": "W", "status": "OK"}

    # AND the table item PK=ROVER#rover-1, SK=STATE has heading="W"
    state = table.get_item("ROVER#rover-1", "STATE")
    assert state["x"] == 2
    assert state["y"] == 3
    assert state["heading"] == "W"


# ---------------------------------------------------------------------------
# ROVER-STORY-002-S2
# ---------------------------------------------------------------------------


def test_rover_story_002_s2_turn_right_heading_changes_state_updated():
    """ROVER-STORY-002-S2"""
    # GIVEN rover-1 exists at x=2, y=3, heading="N" on grid-1
    table = InMemoryTable()
    _seed_rover(table, "rover-1", "grid-1", 2, 3, "N")
    invoke_rover = build_invoke_rover(table)

    # WHEN the invoke payload is {"roverId": "rover-1", "commands": ["R"]}
    result = invoke_rover("rover-1", ["R"])

    # THEN the returned payload is {"x": 2, "y": 3, "heading": "E", "status": "OK"}
    assert result == {"x": 2, "y": 3, "heading": "E", "status": "OK"}

    # AND the table item PK=ROVER#rover-1, SK=STATE has heading="E"
    state = table.get_item("ROVER#rover-1", "STATE")
    assert state["x"] == 2
    assert state["y"] == 3
    assert state["heading"] == "E"


# ---------------------------------------------------------------------------
# ROVER-STORY-002-S3
# ---------------------------------------------------------------------------


def test_rover_story_002_s3_move_north_increments_y():
    """ROVER-STORY-002-S3"""
    # GIVEN rover-1 exists at x=0, y=0, heading="N" on grid-1
    table = InMemoryTable()
    _seed_rover(table, "rover-1", "grid-1", 0, 0, "N")
    invoke_rover = build_invoke_rover(table)

    # WHEN the invoke payload is {"roverId": "rover-1", "commands": ["M"]}
    result = invoke_rover("rover-1", ["M"])

    # THEN the returned payload is {"x": 0, "y": 1, "heading": "N", "status": "OK"}
    assert result == {"x": 0, "y": 1, "heading": "N", "status": "OK"}

    # AND the table item PK=ROVER#rover-1, SK=STATE has y=1
    state = table.get_item("ROVER#rover-1", "STATE")
    assert state["x"] == 0
    assert state["y"] == 1
    assert state["heading"] == "N"


# ---------------------------------------------------------------------------
# ROVER-STORY-002-S4
# ---------------------------------------------------------------------------


def test_rover_story_002_s4_multi_command_mmrm_reaches_1_2_e():
    """ROVER-STORY-002-S4"""
    # GIVEN rover-1 exists at x=0, y=0, heading="N" on grid-1
    table = InMemoryTable()
    _seed_rover(table, "rover-1", "grid-1", 0, 0, "N")
    invoke_rover = build_invoke_rover(table)

    # WHEN the invoke payload is {"roverId": "rover-1", "commands": ["M","M","R","M"]}
    result = invoke_rover("rover-1", ["M", "M", "R", "M"])

    # THEN the returned payload is {"x": 1, "y": 2, "heading": "E", "status": "OK"}
    assert result == {"x": 1, "y": 2, "heading": "E", "status": "OK"}

    # AND the table item PK=ROVER#rover-1, SK=STATE has x=1, y=2, heading="E"
    state = table.get_item("ROVER#rover-1", "STATE")
    assert state["x"] == 1
    assert state["y"] == 2
    assert state["heading"] == "E"


# ---------------------------------------------------------------------------
# ROVER-STORY-002-S5
# ---------------------------------------------------------------------------


def test_rover_story_002_s5_rover_not_found_returns_error_no_write():
    """ROVER-STORY-002-S5"""
    # GIVEN no item with PK=ROVER#rover-99, SK=STATE exists in the table
    table = InMemoryTable()
    invoke_rover = build_invoke_rover(table)

    # WHEN the invoke payload is {"roverId": "rover-99", "commands": ["M"]}
    result = invoke_rover("rover-99", ["M"])

    # THEN the returned payload is {"error": "Rover rover-99 not found"}
    assert result == {"error": "Rover rover-99 not found"}

    # AND no item with PK=ROVER#rover-99 exists in the table after the call
    assert table.get_item("ROVER#rover-99", "STATE") is None


# ---------------------------------------------------------------------------
# ROVER-STORY-002-S6
# ---------------------------------------------------------------------------


def test_rover_story_002_s6_lmlm_from_2_2_n_reaches_1_1_s():
    """ROVER-STORY-002-S6"""
    # GIVEN rover-1 exists at x=2, y=2, heading="N" on grid-1
    table = InMemoryTable()
    _seed_rover(table, "rover-1", "grid-1", 2, 2, "N")
    invoke_rover = build_invoke_rover(table)

    # WHEN the invoke payload is {"roverId": "rover-1", "commands": ["L","M","L","M"]}
    result = invoke_rover("rover-1", ["L", "M", "L", "M"])

    # THEN the returned payload is {"x": 1, "y": 1, "heading": "S", "status": "OK"}
    assert result == {"x": 1, "y": 1, "heading": "S", "status": "OK"}

    # AND the table item PK=ROVER#rover-1, SK=STATE has x=1, y=1, heading="S"
    state = table.get_item("ROVER#rover-1", "STATE")
    assert state["x"] == 1
    assert state["y"] == 1
    assert state["heading"] == "S"
