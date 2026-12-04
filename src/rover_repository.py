"""Rover Repository — reads and writes rover records to a table."""

import logging

logger = logging.getLogger(__name__)


class RoverWriteError(Exception):
    """Raised when a write fails during rover state persistence."""


def save_rover(rover_id, grid_id, x, y, heading, table):
    try:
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
    except Exception as exc:
        logger.error("Failed to write rover %s", rover_id, exc_info=True)
        raise RoverWriteError("Failed to write rover") from exc


def get_rover(rover_id, table):
    """Return the STATE item for rover_id, or None if absent."""
    return table.get_item(f"ROVER#{rover_id}", "STATE")
