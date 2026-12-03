"""Rover Handler — entry point for PUT /rovers/{roverId}."""

import json


def handle(event, save_rover):
    rover_id = event["pathParameters"]["roverId"]
    body = json.loads(event["body"])
    save_rover(rover_id, body["gridId"], body["x"], body["y"], body["heading"])
