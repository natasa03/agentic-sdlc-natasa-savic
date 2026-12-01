# 3. System Scope and Context

## 3.1 System Scope

The **Mars Rover Control Service** is the system under design. It is responsible for:

- Receiving and validating command strings from authenticated operators.
- Moving a rover across a rectangular grid according to those commands.
- Enforcing grid boundaries and stopping before obstacles.
- Persisting rover state and grid configuration.
- Publishing domain events after each command sequence.

Everything outside this boundary — identity management, operator tooling, any future mission-control dashboard — is out of scope.

## 3.2 Context Diagram

The diagram below shows the system's two external relationships: the human operator who drives it and the Cognito identity provider that authenticates them.

![System Context](diagrams/c4-context.svg)

## 3.3 External Interfaces

### Mission Operator → Mars Rover Control Service

| Attribute  | Detail                                                                 |
|------------|------------------------------------------------------------------------|
| Protocol   | HTTPS / REST (JSON)                                                    |
| Auth       | Bearer JWT issued by Cognito, verified by API Gateway                  |
| Operations | `POST /rovers/{roverId}/commands` — submit a command string; returns final position and heading |
|            | `GET /rovers/{roverId}` — read current position and heading            |
|            | `PUT /rovers/{roverId}` — place a rover on a grid (grid ID, start position, heading) |
|            | `PUT /grids/{gridId}` — declare or update a grid (dimensions, obstacles) |

### Mars Rover Control Service → AWS Cognito

| Attribute  | Detail                                                                 |
|------------|------------------------------------------------------------------------|
| Protocol   | OAuth2 / JWT (JWKS endpoint)                                           |
| Direction  | The service (via API Gateway Cognito Authoriser) validates tokens      |
| Data       | No rover data leaves the system boundary toward Cognito                |

## 3.4 What the System Does Not Do

- It does not render maps or visualise the grid.
- It does not manage user accounts or issue tokens — Cognito owns that.
- It does not support multiple rovers on the same grid simultaneously (MVP scope).
- It does not integrate with any real spacecraft or telemetry system.
