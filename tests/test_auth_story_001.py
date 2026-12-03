"""End-to-end tests for AUTH-STORY-001: every request requires a valid token."""

import json

from src.app import build_app
from src.in_memory_table import InMemoryTable


def _events(headers):
    """Return the three handler events, each carrying *headers*."""
    return {
        "put_grid": {
            "headers": headers,
            "pathParameters": {"gridId": "grid-1"},
            "body": json.dumps({"width": 5, "height": 5, "obstacles": []}),
        },
        "put_rover": {
            "headers": headers,
            "pathParameters": {"roverId": "rover-1"},
            "body": json.dumps({"gridId": "grid-1", "x": 0, "y": 0, "heading": "N"}),
        },
        "post_commands": {
            "headers": headers,
            "pathParameters": {"roverId": "rover-1"},
            "body": json.dumps({"commands": "M"}),
        },
    }


# ---------------------------------------------------------------------------
# AUTH-STORY-001-S1
# ---------------------------------------------------------------------------


def test_auth_story_001_s1_missing_authorization_header_returns_401_for_all_handlers():
    """AUTH-STORY-001-S1"""
    # GIVEN the event contains no Authorization key in event["headers"]
    # AND verify_token is an injected callable that has not been called
    table = InMemoryTable()
    verifier_calls = []

    def verify_token(token):
        verifier_calls.append(token)
        return True

    app = build_app(table, verify_token=verify_token)

    # WHEN each of the three handlers from build_app is invoked
    responses = {name: app[name](event) for name, event in _events({}).items()}

    # THEN the response status is 401 Unauthorized
    # AND the response body is {"error": "Unauthorized"} for each handler
    for response in responses.values():
        assert response["statusCode"] == 401
        assert json.loads(response["body"]) == {"error": "Unauthorized"}

    # AND verify_token is never called
    assert verifier_calls == []

    # AND nothing was written to the table
    assert table.items == {}


# ---------------------------------------------------------------------------
# AUTH-STORY-001-S2
# ---------------------------------------------------------------------------


def test_auth_story_001_s2_invalid_token_returns_401_for_all_handlers():
    """AUTH-STORY-001-S2"""
    # GIVEN the event has Authorization: Bearer invalid-token
    # in event["headers"]
    # AND the injected verify_token("invalid-token") returns False
    table = InMemoryTable()
    verifier_calls = []

    def verify_token(token):
        verifier_calls.append(token)
        return False

    app = build_app(table, verify_token=verify_token)

    # WHEN any of the three handlers from build_app is invoked
    events = _events({"Authorization": "Bearer invalid-token"})
    responses = {name: app[name](event) for name, event in events.items()}

    # THEN the response status is 401 Unauthorized
    # AND the response body is {"error": "Unauthorized"} for each handler
    for response in responses.values():
        assert response["statusCode"] == 401
        assert json.loads(response["body"]) == {"error": "Unauthorized"}

    # AND verify_token is called for each request with "invalid-token"
    assert verifier_calls == ["invalid-token", "invalid-token", "invalid-token"]

    # AND nothing was written to the table
    assert table.items == {}


# ---------------------------------------------------------------------------
# AUTH-STORY-001-S3
# ---------------------------------------------------------------------------


def test_auth_story_001_s3_valid_token_proceeds_and_returns_final_position():
    """AUTH-STORY-001-S3"""
    # GIVEN the event has Authorization: Bearer valid-token
    # in event["headers"]
    # AND the injected verify_token("valid-token") returns True
    # AND rover-1 exists in the table at x=0, y=0, heading="N" on grid-1
    # AND the event body is {"commands": "M"}
    table = InMemoryTable()
    verifier_calls = []

    def verify_token(token):
        verifier_calls.append(token)
        return True

    app = build_app(table, verify_token=verify_token)
    events = _events({"Authorization": "Bearer valid-token"})

    grid_response = app["put_grid"](events["put_grid"])
    assert grid_response["statusCode"] == 200

    rover_response = app["put_rover"](events["put_rover"])
    assert rover_response["statusCode"] == 200

    # WHEN the post_commands handler from build_app is invoked
    response = app["post_commands"](events["post_commands"])

    # THEN the response status is 200 OK
    assert response["statusCode"] == 200

    # AND the response body contains
    # {"x": 0, "y": 1, "heading": "N", "status": "OK"}
    assert json.loads(response["body"]) == {
        "x": 0,
        "y": 1,
        "heading": "N",
        "status": "OK",
    }

    # AND the stored rover state has x=0, y=1, heading="N"
    state = table.get_item("ROVER#rover-1", "STATE")
    assert state["x"] == 0
    assert state["y"] == 1
    assert state["heading"] == "N"

    # AND verify_token is called once per request with "valid-token"
    assert verifier_calls == ["valid-token", "valid-token", "valid-token"]
