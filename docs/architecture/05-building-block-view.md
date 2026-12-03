# 5. Building Block View

## 5.1 Level 1 — Containers

The diagram below shows the five runtime containers inside the Mars Rover Control Service and their relationships to each other and to external systems.

![Container Diagram](diagrams/c4-container.svg)

| Container | Technology | Responsibility |
|-----------|------------|----------------|
| **API Gateway** | AWS REST API | Authenticates the JWT via a Cognito Authoriser; routes each operation to the correct Lambda |
| **Command Lambda** | Python 3.12 | Parses and validates the command string; invokes Rover Lambda synchronously; returns the final position to the caller |
| **Rover Lambda** | Python 3.12 | Applies the validated command sequence; queries Grid Lambda for each move; persists rover state; publishes domain events |
| **Grid Lambda** | Python 3.12 | Answers boundary and obstacle queries; manages grid configuration and obstacle records |
| **DynamoDB** | Single-table, on-demand | Stores rover state and grid configuration under a single table using composite keys |

AWS Cognito and Amazon EventBridge are external systems drawn outside the five containers: Cognito validates JWTs presented to API Gateway, and EventBridge receives `RoverMoved` and `ObstacleDetected` events published by Rover Lambda.

**API routes** — API Gateway distributes the four operations across the three Lambda functions:

| Operation | Lambda |
|-----------|--------|
| `POST /rovers/{roverId}/commands` | Command Lambda |
| `GET /rovers/{roverId}` | Rover Lambda |
| `PUT /rovers/{roverId}` | Rover Lambda |
| `PUT /grids/{gridId}` | Grid Lambda |

## 5.2 Level 2 — Components: Command Lambda

![Command Lambda Components](diagrams/c4-component-command.svg)

| Component | Responsibility |
|-----------|----------------|
| **Command Handler** | Entry point; parses the API Gateway event and returns the HTTP response |
| **Command Parser** | Tokenises the raw string into a list of `Command` values (`L`, `R`, `M`) |
| **Command Validator** | Rejects any character outside `{L, R, M}`; raises `ValidationError` |
| **Command Orchestrator** | Invokes Rover Lambda synchronously with the validated command list |

## 5.3 Level 2 — Components: Rover Lambda

![Rover Lambda Components](diagrams/c4-component-rover.svg)

| Component | Responsibility |
|-----------|----------------|
| **Rover Handler** | Entry point; parses the invoke payload and returns the final position and heading |
| **Movement Service** | Iterates commands; applies turn and move logic; stops when Grid Client returns a block |
| **Grid Client** | Calls Grid Lambda to check whether each proposed move is within bounds and obstacle-free |
| **Rover Repository** | Reads initial rover state and writes final state (position, heading, `gridId`) to DynamoDB |
| **Event Publisher** | Publishes `RoverMoved` on a fully successful run, or `ObstacleDetected` when blocked by an obstacle, to EventBridge before returning. No event is published for a boundary violation. Logs and swallows publish failures |

## 5.4 Level 2 — Components: Grid Lambda

![Grid Lambda Components](diagrams/c4-component-grid.svg)

| Component | Responsibility |
|-----------|----------------|
| **Grid Handler** | Entry point; routes incoming payloads to the appropriate service |
| **Boundary Service** | Checks whether a position falls within the declared grid dimensions |
| **Obstacle Service** | Checks whether a position is occupied by a registered obstacle |
| **Grid Repository** | Reads and writes grid configuration and obstacle records in DynamoDB |

## 5.5 DynamoDB Single-Table Design

**Table name:** `MarsRover`

**Access patterns and key design:**

| Access Pattern | PK | SK | Attributes |
|----------------|----|----|------------|
| Read rover state by rover ID | `ROVER#<roverId>` | `STATE` | `gridId`, `x`, `y`, `heading` |
| Write / upsert rover state | `ROVER#<roverId>` | `STATE` | `gridId`, `x`, `y`, `heading` |
| Read grid configuration by grid ID | `GRID#<gridId>` | `CONFIG` | `width`, `height` |
| Write / upsert grid configuration | `GRID#<gridId>` | `CONFIG` | `width`, `height` |
| List all obstacles for a grid | `GRID#<gridId>` | `OBSTACLE#<x>#<y>` | `x`, `y` |
| Check a single obstacle position | `GRID#<gridId>` | `OBSTACLE#<x>#<y>` | — (existence check) |

**Notes:**
- All reads and writes use the primary key only — no secondary indexes are needed at MVP.
- Obstacle check is a `GetItem` on the exact SK; listing all obstacles for a grid uses a `Query` with `PK = GRID#<gridId>` and `SK begins_with OBSTACLE#`.
- Rover and grid items coexist in the same table; the `ROVER#` / `GRID#` prefix prevents key collisions.
