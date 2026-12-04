# 4. Solution Strategy

## 4.1 Fundamental Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Deployment model | Serverless (AWS Lambda + API Gateway) | Scales to zero; no servers to manage; fits the SAM pipeline |
| State storage | DynamoDB single-table | No connection pooling; on-demand billing; access-pattern-first design |
| Async integration | EventBridge | Carries notification events (`RoverMoved`, `ObstacleDetected`) without coupling contexts to a synchronous call chain |
| Authentication | Cognito JWT verified at API Gateway | Auth concern stays outside application code |
| Decomposition model | Domain-Driven Design — three bounded contexts | Keeps command parsing, movement rules, and grid rules independently changeable |
| Infrastructure as Code | AWS SAM | Required by the course pipeline; native Lambda and API Gateway support |

## 4.2 Bounded Context Decomposition

The system is split into three bounded contexts, each owning its own Lambda(s), domain model, and DynamoDB partition.

```
┌─────────────────────────────────────────────────────────────┐
│                  Mars Rover Control Service                  │
│                                                              │
│  ┌───────────────┐  ┌───────────────┐  ┌────────────────┐  │
│  │   Command BC  │  │   Rover BC    │  │    Grid BC     │  │
│  │               │  │               │  │                │  │
│  │ Parse &       │  │ Movement &    │  │ Boundaries &   │  │
│  │ validate      │→ │ heading state │→ │ obstacles      │  │
│  │ command string│  │               │  │                │  │
│  └───────────────┘  └───────────────┘  └────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

| Bounded Context | Responsibility | Key domain concepts |
|-----------------|----------------|---------------------|
| **Command** | Parse the raw command string; validate each character; reject malformed input | `CommandString`, `Command` (L/R/M), `ValidationError` |
| **Rover** | Apply a sequence of validated commands; track position and heading | `Rover`, `Position`, `Heading`, `RoverMoved` |
| **Grid** | Define the rectangular playing field; record obstacles; answer boundary and collision queries | `Grid`, `Obstacle`, `Boundary`, `ObstacleDetected` |

## 4.3 How the Contexts Collaborate

1. API Gateway authenticates the JWT and routes `POST /rovers/{id}/commands` to the **Command Lambda**.
2. Command Lambda parses and validates the command string, then invokes the **Rover Lambda** synchronously (Lambda invoke).
3. Rover Lambda iterates over each command and asks the **Grid Lambda** (synchronously, via Lambda invoke) whether each intended move is safe.
4. Grid Lambda checks boundaries and obstacle positions and returns an allow/block decision.
5. Rover Lambda applies safe moves, stops on a block, and persists the final state to DynamoDB.
6. Rover Lambda publishes `RoverMoved` to EventBridge on a fully successful run, or `ObstacleDetected` when the rover is blocked by an obstacle. No event is published for a boundary violation. A publish failure is logged but does not propagate — it must not fail the HTTP response.
7. Rover Lambda returns the final position and heading to Command Lambda.
8. Command Lambda returns the final position and heading in the HTTP response to the caller.

## 4.4 Key Quality Attribute Strategies

| Quality Attribute | Strategy |
|-------------------|----------|
| **Correctness** | Grid boundary and obstacle checks are pure functions in the Grid context — no side effects, fully unit-tested |
| **Security** | Cognito Authoriser on API Gateway; Lambda execution roles follow least privilege; secrets in SSM |
| **Maintainability** | Each bounded context is a separate SAM function with its own directory; no shared business logic across contexts |
| **Cost efficiency** | Lambda on-demand + DynamoDB on-demand + EventBridge pay-per-event = zero idle cost |
| **Observability** | Structured JSON logging in every handler; CloudWatch alarms on Lambda errors, Lambda duration and DynamoDB throttles, notifying an SNS topic |

## 4.5 DynamoDB Access Patterns (to be detailed in Chapter 5)

| Access Pattern | Key design |
|----------------|------------|
| Read rover state by rover ID | PK: `ROVER#<roverId>`, SK: `STATE` — includes `gridId`, position, heading |
| Read grid configuration by grid ID | PK: `GRID#<gridId>`, SK: `CONFIG` |
| List obstacles for a grid | PK: `GRID#<gridId>`, SK: `OBSTACLE#<x>#<y>` |
| Write rover state after command sequence | PK: `ROVER#<roverId>`, SK: `STATE` (upsert) — includes `gridId`, position, heading |
