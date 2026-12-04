"""Boundary Service tests — GRID-BE-002.1."""

from src.boundary_service import check_boundary


def test_grid_be_002_1_s1_position_inside_grid_is_allowed():
    """GRID-BE-002.1-S1"""
    # GIVEN grid configuration is width=5, height=5
    # AND the position to check is x=2, y=3

    # WHEN check_boundary(x=2, y=3, width=5, height=5) is called
    result = check_boundary(x=2, y=3, width=5, height=5)

    # THEN the return value is {"allowed": True}
    assert result == {"allowed": True}


def test_grid_be_002_1_s2_position_outside_grid_is_blocked():
    """GRID-BE-002.1-S2"""
    # GIVEN grid configuration is width=5, height=5
    # AND the position to check is x=2, y=5 (beyond y upper bound of 4)

    # WHEN check_boundary(x=2, y=5, width=5, height=5) is called
    result = check_boundary(x=2, y=5, width=5, height=5)

    # THEN the return value is {"allowed": False, "reason": "boundary"}
    assert result == {"allowed": False, "reason": "boundary"}
