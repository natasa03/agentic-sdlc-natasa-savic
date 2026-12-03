"""End-to-end tests for AUTH-STORY-001: every request requires a valid token."""

import json

from src.app import build_app
from src.in_memory_table import InMemoryTable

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
    events = {
        "put_grid": {
            "headers": {},
            "pathParameters": {"gridId": "grid-1"},
            "body": json.dumps({"width": 5, "height": 5, "obstacles": []}),
        },
        "put_rover": {
            "headers": {},
            "pathParameters": {"roverId": "rover-1"},
            "body": json.dumps({"gridId": "grid-1", "x": 0, "y": 0, "heading": "N"}),
        },
        "post_commands": {
            "headers": {},
            "pathParameters": {"roverId": "rover-1"},
            "body": json.dumps({"commands": "M"}),
        },
    }
    responses = {name: app[name](event) for name, event in events.items()}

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
    events = {
        "put_grid": {
            "headers": {"Authorization": "Bearer invalid-token"},
            "pathParameters": {"gridId": "grid-1"},
            "body": json.dumps({"width": 5, "height": 5, "obstacles": []}),
        },
        "put_rover": {
            "headers": {"Authorization": "Bearer invalid-token"},
            "pathParameters": {"roverId": "rover-1"},
            "body": json.dumps({"gridId": "grid-1", "x": 0, "y": 0, "heading": "N"}),
        },
        "post_commands": {
            "headers": {"Authorization": "Bearer invalid-token"},
            "pathParameters": {"roverId": "rover-1"},
            "body": json.dumps({"commands": "M"}),
        },
    }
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
