"""Event Publisher — emits movement events after a command sequence."""

import logging

logger = logging.getLogger(__name__)


def _event_for(result):
    """Return the event dict for a finished run, or None for a boundary."""
    if result["status"] == "BLOCKED" and result["reason"] == "obstacle":
        return {
            "event": "ObstacleDetected",
            "roverId": result["roverId"],
            "x": result["x"],
            "y": result["y"],
            "heading": result["heading"],
            "blockedAt": result["blockedAt"],
        }
    if result["status"] == "OK":
        return {
            "event": "RoverMoved",
            "roverId": result["roverId"],
            "x": result["x"],
            "y": result["y"],
            "heading": result["heading"],
        }
    return None


def publish_event(result, publish):
    """Publish a movement event for a finished command sequence.

    A failure in *publish* is logged and swallowed; the result is
    always returned unchanged.

    Args:
        result: the completed movement result dict, carrying roverId,
            x, y, heading and status.
        publish: callable(event_dict) that delivers the event.

    Returns:
        The result dict, unchanged.
    """
    event = _event_for(result)
    if event is not None:
        try:
            publish(event)
        except Exception:
            logger.error("event publish failed", exc_info=True)
    return result
