# 12. Glossary

Terms are listed alphabetically. Each definition is scoped to this system; general AWS or Python terminology is included only where the system gives it a specific meaning.

| Term | Definition |
|------|------------|
| **Bounded context** | A named boundary within which a domain model is consistent and self-contained. This system has three: Command, Grid, and Rover. Each owns its Lambda function(s), domain model, and DynamoDB partition. See Chapter 4 section 4.2. |
| **Command** | A single instruction in a command string: `L`, `R`, or `M`. See Chapter 1 section 1.2 (R-01). |
| **Command BC** | The Command bounded context. Owns the `CommandString`, `Command`, and `ValidationError` domain concepts. Responsible for parsing and validating command strings before invoking Rover Lambda. |
| **Command string** | The raw string of characters submitted by the operator in the request body of `POST /rovers/{roverId}/commands`. Valid characters are `L`, `R`, and `M` only. |
| **Grid** | A rectangular playing field defined by a width and a height. The rover operates within the grid. Positions outside the grid are invalid. See Chapter 3 section 3.1. |
| **Grid BC** | The Grid bounded context. Owns the `Grid`, `Obstacle`, and `Boundary` domain concepts. Responsible for answering boundary and obstacle queries via Grid Lambda. |
| **Heading** | The direction the rover faces. Changed by `L` and `R` commands without moving the rover. See Chapter 4 section 4.2. |
| **JWT** | JSON Web Token. A signed token issued by Amazon Cognito and presented by the operator as a `Bearer` token in the `Authorization` header. Validated by the API Gateway Cognito Authoriser before any Lambda is invoked. |
| **Mission Operator** | The human user who authenticates via Cognito and submits command strings to the API. See Chapter 3 section 3.3. |
| **Obstacle** | A cell on the grid that the rover cannot enter. Stored in DynamoDB under `GRID#<gridId> OBSTACLE#<x>#<y>`. An `M` command that would land the rover on an obstacle is blocked. |
| **ObstacleDetected** | A domain event published to EventBridge when the rover is stopped by an obstacle. Not published for a boundary violation. See Chapter 6 section 6.2; ADR-005. |
| **Operator** | See *Mission Operator*. |
| **Position** | The rover's `(x, y)` location on the grid. Persisted in DynamoDB as part of rover state. See Chapter 4 section 4.2. |
| **Reason** | A field in a `"BLOCKED"` response body. `"obstacle"` means the rover was stopped by an obstacle; `"boundary"` means it would have left the grid. See Chapter 8 section 8.2. |
| **Rover** | The agent that moves across the grid in response to commands. Identified by a `roverId`. Its state (position, heading, grid ID) is persisted in DynamoDB. |
| **Rover BC** | The Rover bounded context. Owns the `Rover`, `Position`, and `Heading` domain concepts. Responsible for applying movement commands and persisting rover state. |
| **RoverMoved** | A domain event published to EventBridge after a fully successful command sequence (no blocking). See Chapter 6 section 6.1; ADR-005. |
| **SAM** | AWS Serverless Application Model. The infrastructure-as-code framework used to define and deploy all AWS resources in this system. See constraint TC-07. |
| **Single-table design** | A DynamoDB modelling pattern in which all entity types share one table, distinguished by key prefixes. Access patterns are designed upfront. See Chapter 5 section 5.5; ADR-002. |
| **Status** | A field in the command response body. `"OK"` means all commands were applied; `"BLOCKED"` means the rover stopped before an obstacle or boundary. |
| **ValidationError** | A domain error raised by the Command Validator when the command string contains a character outside `{L, R, M}`. Causes a `400 Bad Request` response with the offending character and its 1-based position. |
