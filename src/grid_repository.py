"""Grid Repository — reads and writes grid records to a table."""

import logging

logger = logging.getLogger(__name__)


class GridWriteError(Exception):
    """Raised when a DynamoDB write fails during grid persistence."""


def save_grid(grid_id, width, height, obstacles, table):
    try:
        table.put_item(
            {
                "PK": f"GRID#{grid_id}",
                "SK": "CONFIG",
                "width": width,
                "height": height,
            }
        )
        for o in obstacles:
            table.put_item(
                {
                    "PK": f"GRID#{grid_id}",
                    "SK": f"OBSTACLE#{o['x']}#{o['y']}",
                    "x": o["x"],
                    "y": o["y"],
                }
            )
    except Exception as exc:
        logger.error("Failed to write grid %s", grid_id, exc_info=True)
        raise GridWriteError("Failed to write grid") from exc
