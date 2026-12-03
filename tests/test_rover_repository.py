"""Tests for the Rover Repository (ROVER-BE-001.2)."""

from src.rover_repository import save_rover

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
