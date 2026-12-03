"""Grid Repository — reads and writes grid records to a table."""


def save_grid(grid_id, width, height, obstacles, table):
    table.put_item(
        {"PK": f"GRID#{grid_id}", "SK": "CONFIG", "width": width, "height": height}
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
