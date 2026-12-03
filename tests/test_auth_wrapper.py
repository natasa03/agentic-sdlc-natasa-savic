"""Auth wrapper tests — src/auth_wrapper.py build_auth_wrapper()."""

import json

from src.auth_wrapper import build_auth_wrapper


def test_auth_be_001_1_s1_missing_authorization_header_returns_401():
    """AUTH-BE-001.1-S1"""
    # GIVEN the event has no Authorization key in event["headers"]
    # AND verify_token is a recording callable
    verifier_calls = []

    def verify_token(token):
        verifier_calls.append(token)
        return True

    def downstream(event):
        return {"statusCode": 200, "body": "{}"}

    wrapper = build_auth_wrapper(downstream, verify_token)

    # WHEN the auth wrapper processes the event
    response = wrapper({"headers": {}})

    # THEN the returned dict has statusCode=401
    assert response["statusCode"] == 401

    # AND the body is {"error": "Unauthorized"}
    assert json.loads(response["body"]) == {"error": "Unauthorized"}

    # AND verify_token is never called
    assert verifier_calls == []


def test_auth_be_001_2_s1_verifier_false_returns_401_without_calling_downstream():
    """AUTH-BE-001.2-S1"""
    # GIVEN the event has Authorization: Bearer bad-token in event["headers"]
    # AND verify_token("bad-token") returns False
    # AND the downstream handler is a recording callable
    verifier_calls = []

    def verify_token(token):
        verifier_calls.append(token)
        return False

    downstream_calls = []

    def downstream(event):
        downstream_calls.append(event)
        return {"statusCode": 200, "body": "{}"}

    wrapper = build_auth_wrapper(downstream, verify_token)

    # WHEN the auth wrapper processes the event
    response = wrapper({"headers": {"Authorization": "Bearer bad-token"}})

    # THEN the returned dict has statusCode=401
    assert response["statusCode"] == 401

    # AND the body is {"error": "Unauthorized"}
    assert json.loads(response["body"]) == {"error": "Unauthorized"}

    # AND the downstream handler is never called
    assert downstream_calls == []
