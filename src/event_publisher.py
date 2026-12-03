"""Event Publisher — emits movement events after a command sequence."""


def publish_event(result, publish):
    """Publish a movement event for a finished command sequence.

    Args:
        result: the completed movement result dict, carrying roverId,
            x, y, heading and status.
        publish: callable(event_dict) that delivers the event.

    Returns:
        The result dict, unchanged.
    """
    if result["status"] == "BLOCKED" and result["reason"] == "obstacle":
        publish(
            {
                "event": "ObstacleDetected",
                "roverId": result["roverId"],
                "x": result["x"],
                "y": result["y"],
                "heading": result["heading"],
                "blockedAt": result["blockedAt"],
            }
        )
        return result

    if result["status"] == "OK":
        publish(
            {
                "event": "RoverMoved",
                "roverId": result["roverId"],
                "x": result["x"],
                "y": result["y"],
                "heading": result["heading"],
            }
        )

    return result
