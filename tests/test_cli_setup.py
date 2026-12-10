"""DEMO-BE-001.3: Session setup through the build_app handlers."""

import json

from src.app import build_app
from src.in_memory_table import InMemoryTable
from src.runner import run_steps


def test_demo_be_001_3_s1_chosen_setup_values_reach_handlers():
    """DEMO-BE-001.3-S1: chosen setup values reach the handlers."""
    # GIVEN app = build_app(InMemoryTable())
    table = InMemoryTable()
    app = build_app(table)

    # WHEN the setup calls put_grid with width=5, height=5, obstacles=[{x:1,y:2}]
    put_grid_response = app["put_grid"](
        {
            "pathParameters": {"gridId": "grid-1"},
            "body": json.dumps(
                {"width": 5, "height": 5, "obstacles": [{"x": 1, "y": 2}]}
            ),
        }
    )

    # AND put_rover with gridId=grid-1, x=0, y=0, heading="N"
    put_rover_response = app["put_rover"](
        {
            "pathParameters": {"roverId": "rover-1"},
            "body": json.dumps({"gridId": "grid-1", "x": 0, "y": 0, "heading": "N"}),
        }
    )

    # THEN both calls return statusCode 200
    assert put_grid_response["statusCode"] == 200
    assert put_rover_response["statusCode"] == 200

    # THEN the chosen grid size and the obstacle are stored
    config = table.get_item("GRID#grid-1", "CONFIG")
    assert (config["width"], config["height"]) == (5, 5)
    obstacle = table.get_item("GRID#grid-1", "OBSTACLE#1#2")
    assert (obstacle["x"], obstacle["y"]) == (1, 2)

    # THEN a following post_commands with "M" proves the stored start state
    post_response = app["post_commands"](
        {
            "pathParameters": {"roverId": "rover-1"},
            "body": json.dumps({"commands": "M"}),
        }
    )
    body = json.loads(post_response["body"])
    assert body == {"x": 0, "y": 1, "heading": "N", "status": "OK"}


def test_demo_be_001_3_s2_defaults_applied_on_empty_answers():
    """DEMO-BE-001.3-S2: defaults are applied on empty answers."""
    # GIVEN app = build_app(InMemoryTable()) and all setup answers are empty lines
    table = InMemoryTable()
    app = build_app(table)

    # WHEN the setup applies the defaults: width=5, height=5, no obstacles, rover 0,0,N
    put_grid_response = app["put_grid"](
        {
            "pathParameters": {"gridId": "grid-1"},
            "body": json.dumps({"width": 5, "height": 5, "obstacles": []}),
        }
    )

    put_rover_response = app["put_rover"](
        {
            "pathParameters": {"roverId": "rover-1"},
            "body": json.dumps({"gridId": "grid-1", "x": 0, "y": 0, "heading": "N"}),
        }
    )

    # THEN both calls return statusCode 200
    assert put_grid_response["statusCode"] == 200
    assert put_rover_response["statusCode"] == 200

    # WHEN a following one-letter-at-a-time execution of "MMMMM" posts 5 times
    post_responses = []

    def recording_post(event):
        response = app["post_commands"](event)
        post_responses.append(json.loads(response["body"]))
        return response

    run_steps(
        rover_id="rover-1",
        command_string="MMMMM",
        post_commands=recording_post,
    )

    # THEN post_commands is called 5 times
    assert len(post_responses) == 5

    # THEN the 4th post returns { "x": 0, "y": 4, "heading": "N", "status": "OK" }
    assert post_responses[3] == {"x": 0, "y": 4, "heading": "N", "status": "OK"}

    # THEN the 5th post returns { "x": 0, "y": 4, "heading": "N",
    #   "status": "BLOCKED", "reason": "boundary" }
    assert post_responses[4] == {
        "x": 0,
        "y": 4,
        "heading": "N",
        "status": "BLOCKED",
        "reason": "boundary",
    }
