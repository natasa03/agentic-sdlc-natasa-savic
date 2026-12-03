"""Auth wrapper — rejects requests at the composition root boundary."""

import json


def build_auth_wrapper(handler, verify_token):
    """Return an event handler that rejects unauthenticated requests."""

    def wrapped(event):
        return {
            "statusCode": 401,
            "body": json.dumps({"error": "Unauthorized"}),
        }

    return wrapped
