# 6. Runtime View

This chapter describes the three key runtime scenarios as sequence diagrams. Each scenario maps directly to a requirement from Chapter 1.

---

## 6.1 Scenario: Submit Command String — Happy Path (R-01, R-02)

All commands in the string are valid and no obstacle blocks any move. The rover reaches its final position and the HTTP response carries that position.

![Submit Commands — Happy Path](diagrams/seq-submit-commands.svg)

**Key steps:**

1. API Gateway validates the JWT via the Cognito Authoriser before invoking any Lambda.
2. Command Lambda parses and validates the string; a `ValidationError` here short-circuits the flow (see 6.3).
3. Command Lambda invokes Rover Lambda synchronously.
4. For each `M` command, Rover Lambda computes the next position and asks Grid Lambda whether the move is safe. Grid Lambda checks the grid dimensions and the obstacle index in DynamoDB. For `L` and `R` commands, Rover Lambda computes the new heading directly — no Grid Lambda call is made.
5. After all commands are processed, Rover Lambda persists the final state and publishes `RoverMoved` to EventBridge. A publish failure is logged and swallowed — it does not affect the response.
6. The final position and heading propagate back through Command Lambda to the caller as `200 OK`.

---

## 6.2 Scenario: Submit Command String — Obstacle Detected (R-03)

One of the moves would land the rover on an obstacle. The rover stops at the last safe position, the event `ObstacleDetected` is published, and the response signals `BLOCKED`.

![Submit Commands — Obstacle Detected](diagrams/seq-obstacle-detected.svg)

**Key steps:**

1. Steps 1–3 are identical to the happy path.
2. On the move that would hit an obstacle, Grid Lambda returns `{ allowed: false, reason: "obstacle" }`.
3. Rover Lambda stops immediately, persists the last safe position, and publishes `ObstacleDetected`.
4. The response body is `{ x, y, heading, status: "BLOCKED", reason: "obstacle" }` with HTTP status `200 OK`. The rover's persisted state reflects the last safe position.

**Note:** A boundary violation (R-02) follows a different path from an obstacle: Grid Lambda returns `{ allowed: false, reason: "boundary" }`, the rover stops at the last safe position, persists that state, and returns `{ x, y, heading, status: "BLOCKED", reason: "boundary" }`. No event is published for a boundary violation — `ObstacleDetected` is published only when the block reason is `"obstacle"`.

---

## 6.3 Scenario: Submit Command String — Validation Failure (R-07)

The command string contains a character that is not `L`, `R`, or `M`. Command Lambda rejects the request before invoking any other Lambda.

![Submit Commands — Validation Failure](diagrams/seq-invalid-commands.svg)

**Key steps:**

1. API Gateway validates the JWT as normal.
2. Command Lambda's validator raises `ValidationError` on the first illegal character.
3. Command Lambda returns `400 Bad Request` with a descriptive error message identifying the invalid character and its 1-based position in the command string.
4. Rover Lambda, Grid Lambda, and DynamoDB are never invoked.
