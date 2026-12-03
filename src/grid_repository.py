"""Grid Repository — reads and writes grid records in DynamoDB."""


def save_grid(grid_id, width, height, obstacles, table):
    table.put_item(
        {"PK": f"GRID#{grid_id}", "SK": "CONFIG", "width": width, "height": height}
    )
