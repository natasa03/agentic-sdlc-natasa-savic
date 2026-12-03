"""Rover Repository — reads and writes rover records to a table."""


def save_rover(rover_id, grid_id, x, y, heading, table):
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
