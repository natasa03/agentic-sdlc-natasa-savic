# Rover Domain — User Stories

**Architecture references:** Chapter 3 §3.3, Chapter 4 §4.2–4.3, Chapter 5 §5.1, §5.3, §5.5, Chapter 7 §7.2–7.4, Chapter 8 §8.2–8.4.

## Assumptions

1. **Coordinate origin** — Shared with the Command and Grid domain assumption: `(0, 0)` is the bottom-left corner, `x` increases eastward, `y` increases northward. The architecture does not define this.
2. **Heading string values** — The architecture does not define the accepted string representations for headings. Assumed: `"N"`, `"E"`, `"S"`, `"W"` (shared with Command domain Assumption 2).
3. **`PUT /rovers/{roverId}` request body field names** — Chapter 3 §3.3 describes the operation as "place a rover on a grid (grid ID, start position, heading)" but does not name the JSON body fields. Assumed: `{ "gridId": "<string>", "x": <int>, "y": <int>, "heading": "<string>" }`.
4. **PUT response status** — The architecture does not define a `201 Created` response. Chapter 8 §8.2 defines `200 OK` for successful command execution. Assumed: `PUT /rovers/{roverId}` also returns `200 OK` for both create and update, consistent with the upsert pattern used for grids (Chapter 5 §5.5).
5. **Gap — no grid, position, or heading validation on rover placement** — `PUT /rovers/{roverId}` stores the `gridId`, `x`, `y`, and `heading` values as given without validating them at MVP. Chapter 5 §5.3 gives the Rover Repository responsibility only for rover state; reading `GRID#` items from Rover Lambda would break ADR-003 (each bounded context owns its own data). The architecture defines no such check. Full validation of referenced grid, start position, and heading is deferred.

---

## ROVER-STORY-001: Place a rover on a grid with a starting position and heading

**AS A** mission operator
**I WANT** to place a rover on a declared grid with a starting position and heading via `PUT /rovers/{roverId}`
**SO THAT** the rover has a known initial state from which commands can be issued

*Requirements: R-05. Architecture: Chapter 3 §3.3, Chapter 4 §4.2, Chapter 5 §5.3, §5.5, Chapter 8 §8.2.*

---

### SCENARIO 1: Rover is placed on an existing grid and state is persisted

**Scenario ID:** ROVER-STORY-001-S1
**Architecture:** Chapter 5 §5.5

**GIVEN**
* A valid JWT is present in the `Authorization` header
* Grid `grid-1` exists in DynamoDB with `width=5`, `height=5`
* The request body is `{ "gridId": "grid-1", "x": 0, "y": 0, "heading": "N" }`

**WHEN**
* `PUT /rovers/rover-1` is called

**THEN**
* The response status is `200 OK`
* DynamoDB item `PK=ROVER#rover-1, SK=STATE` has `gridId="grid-1"`, `x=0`, `y=0`, `heading="N"`

---

### SCENARIO 2: Rover placement is updated — existing state is overwritten

**Scenario ID:** ROVER-STORY-001-S2
**Architecture:** Chapter 5 §5.5

**GIVEN**
* A valid JWT is present in the `Authorization` header
* Grid `grid-1` exists in DynamoDB
* Rover `rover-1` already exists in DynamoDB at `x=2`, `y=3`, `heading="E"` on `grid-1`
* The request body is `{ "gridId": "grid-1", "x": 1, "y": 1, "heading": "S" }`

**WHEN**
* `PUT /rovers/rover-1` is called

**THEN**
* The response status is `200 OK`
* DynamoDB item `PK=ROVER#rover-1, SK=STATE` has `x=1`, `y=1`, `heading="S"`

---

### FE sub-stories

FE sub-stories: not applicable — API-only service (Architecture: Chapter 3 §3.3, Chapter 5 §5.1). The architecture defines no user interface; the only external actor is the Mission Operator calling a REST API directly.

---

### BE sub-stories

#### ROVER-BE-001.1: Rover Handler parses the PUT /rovers/{roverId} event and routes to the Rover Repository
Parent: ROVER-STORY-001. Architecture: Chapter 5 §5.3, Chapter 8 §8.2.

##### SCENARIO 1: Well-formed request is parsed and forwarded

**Scenario ID:** ROVER-BE-001.1-S1
**Architecture:** Chapter 5 §5.3

**GIVEN**
* An API Gateway proxy event contains path parameter `roverId = "rover-1"` and body `{ "gridId": "grid-1", "x": 0, "y": 0, "heading": "N" }`

**WHEN**
* The Rover Handler is invoked

**THEN**
* The handler extracts `roverId = "rover-1"`, `gridId = "grid-1"`, `x = 0`, `y = 0`, `heading = "N"` without error
* The handler calls the Rover Repository with those values

---

#### ROVER-BE-001.2: Rover Repository writes the STATE item to DynamoDB
Parent: ROVER-STORY-001. Architecture: Chapter 5 §5.3, §5.5, ADR-002.

##### SCENARIO 1: STATE item is written with correct key and attributes

**Scenario ID:** ROVER-BE-001.2-S1
**Architecture:** Chapter 5 §5.5

**GIVEN**
* `roverId = "rover-1"`, `gridId = "grid-1"`, `x = 0`, `y = 0`, `heading = "N"`

**WHEN**
* The Rover Repository writes the rover state

**THEN**
* A `PutItem` is issued with `PK = "ROVER#rover-1"`, `SK = "STATE"`, `gridId = "grid-1"`, `x = 0`, `y = 0`, `heading = "N"`
* No error is raised

---

#### ROVER-BE-001.3: Rover Repository handles a DynamoDB infrastructure error
Parent: ROVER-STORY-001. Architecture: Chapter 8 §8.2.

##### SCENARIO 1: DynamoDB PutItem failure returns 500

**Scenario ID:** ROVER-BE-001.3-S1
**Architecture:** Chapter 8 §8.2

**GIVEN**
* The Rover Repository attempts to write the rover STATE item to DynamoDB
* The `PutItem` call raises an infrastructure exception

**WHEN**
* The Rover Handler processes the error

**THEN**
* The exception is caught and logged at `ERROR` level
* The Rover Handler returns HTTP `500 Internal Server Error` with body `{ "error": "Internal error" }`
* No stack trace appears in the response body

---

### INFRA sub-stories

#### ROVER-INFRA-001.1: SAM template defines the Rover Lambda function with required settings
Parent: ROVER-STORY-001. Architecture: Chapter 7 §7.2–7.3, ADR-001.

##### SCENARIO 1: SAM template contains the correct Lambda configuration

**Scenario ID:** ROVER-INFRA-001.1-S1
**Architecture:** Chapter 7 §7.2, Chapter 7 §7.3

**GIVEN**
* The SAM template is the source of truth for all infrastructure

**WHEN**
* The SAM template is inspected

**THEN**
* A resource of type `AWS::Serverless::Function` exists for Rover Lambda
* `Runtime` is `python3.12`
* `MemorySize` is `128`
* `Timeout` is `10`
* `Tracing` is `Active`
* Environment variables include `TABLE_NAME`, `EVENT_BUS_NAME`, `POWERTOOLS_SERVICE_NAME`, and `LOG_LEVEL`

---

#### ROVER-INFRA-001.2: API Gateway route PUT /rovers/{roverId} is wired to Rover Lambda with Cognito Authoriser
Parent: ROVER-STORY-001. Architecture: Chapter 5 §5.1, Chapter 7 §7.2, Chapter 8 §8.1, ADR-006.

##### SCENARIO 1: Route and authoriser are present in the SAM template

**Scenario ID:** ROVER-INFRA-001.2-S1
**Architecture:** Chapter 5 §5.1, Chapter 7 §7.2, Chapter 8 §8.1

**GIVEN**
* The SAM template is the source of truth for all infrastructure

**WHEN**
* The SAM template is inspected

**THEN**
* The `Events` section of Rover Lambda includes an `Api` event with `Method: PUT` and `Path: /rovers/{roverId}`
* The API Gateway resource has a `CognitoAuthorizer` attached to that route
* The authoriser references the Operators User Pool ARN

---

#### ROVER-INFRA-001.3: DynamoDB MarsRover table is defined — reference to COMMAND-INFRA-001.3
Parent: ROVER-STORY-001. Architecture: Chapter 5 §5.5, Chapter 7 §7.2, ADR-002.

The `MarsRoverTable` DynamoDB resource is defined once in the SAM template and verified in COMMAND-INFRA-001.3-S1. Rover Lambda shares the same table under the `ROVER#` key prefix (Chapter 5 §5.5). This sub-story confirms that Rover Lambda's access to the table is correctly wired via the `TABLE_NAME` environment variable.

##### SCENARIO 1: Rover Lambda receives the table name via environment variable

**Scenario ID:** ROVER-INFRA-001.3-S1
**Architecture:** Chapter 5 §5.5, Chapter 7 §7.3, Chapter 8 §8.5

**GIVEN**
* The SAM template defines Rover Lambda

**WHEN**
* The SAM template is inspected

**THEN**
* The `TABLE_NAME` environment variable on Rover Lambda resolves to the same `MarsRoverTable` resource as defined in COMMAND-INFRA-001.3

---

#### ROVER-INFRA-001.4: Rover Lambda IAM role grants only the permissions it needs
Parent: ROVER-STORY-001. Architecture: Chapter 7 §7.4.

##### SCENARIO 1: Execution role is least-privilege

**Scenario ID:** ROVER-INFRA-001.4-S1
**Architecture:** Chapter 7 §7.4

**GIVEN**
* The SAM template defines the Rover Lambda execution role (explicit or via SAM policy)

**WHEN**
* The IAM policy attached to that role is inspected

**THEN**
* The role grants `dynamodb:GetItem` and `dynamodb:PutItem` on the `MarsRoverTable` ARN
* The role grants `lambda:InvokeFunction` on the Grid Lambda ARN
* The role grants `events:PutEvents` on the `mars-rover-events` bus ARN
* The role does not grant any other permissions

---

#### ROVER-INFRA-001.5: EventBridge bus is defined in the SAM template
Parent: ROVER-STORY-001. Architecture: Chapter 4 §4.3, Chapter 5 §5.3, Chapter 7 §7.2, ADR-005.

Although event publishing is not exercised by rover placement itself, the EventBridge bus is a dependency of Rover Lambda's IAM role and environment variable (Chapter 7 §7.3–7.4) and must exist in the SAM template before Rover Lambda can be deployed.

##### SCENARIO 1: EventBridge custom bus is defined in the SAM template

**Scenario ID:** ROVER-INFRA-001.5-S1
**Architecture:** Chapter 7 §7.2, Chapter 4 §4.3

**GIVEN**
* The SAM template is the source of truth for all infrastructure

**WHEN**
* The SAM template is inspected

**THEN**
* A resource of type `AWS::Events::EventBus` named `mars-rover-events` exists
* The `EVENT_BUS_NAME` environment variable on Rover Lambda resolves to that resource

---

#### ROVER-INFRA-001.6: Structured logging, X-Ray tracing, and CloudWatch alarms for Rover Lambda
Parent: ROVER-STORY-001. Architecture: Chapter 7 §7.3, Chapter 8 §8.3–8.4, ADR-007.

##### SCENARIO 1: X-Ray tracing is active

**Scenario ID:** ROVER-INFRA-001.6-S1
**Architecture:** Chapter 7 §7.3, Chapter 8 §8.4

**GIVEN**
* The SAM template defines Rover Lambda

**WHEN**
* The SAM template is inspected

**THEN**
* `Tracing: Active` is set on the Rover Lambda resource

##### SCENARIO 2: CloudWatch error alarm is defined for Rover Lambda

**Scenario ID:** ROVER-INFRA-001.6-S2
**Architecture:** Chapter 8 §8.4

**GIVEN**
* The SAM template defines CloudWatch alarms

**WHEN**
* The SAM template is inspected

**THEN**
* A `AWS::CloudWatch::Alarm` resource exists that monitors the `Errors` metric for Rover Lambda
* The alarm threshold is ≥ 1 error in a 1-minute period
* The alarm action targets the Ops SNS topic

##### SCENARIO 3: CloudWatch p99 duration alarm is defined for Rover Lambda

**Scenario ID:** ROVER-INFRA-001.6-S3
**Architecture:** Chapter 8 §8.4

**GIVEN**
* The SAM template defines CloudWatch alarms

**WHEN**
* The SAM template is inspected

**THEN**
* A `AWS::CloudWatch::Alarm` resource exists that monitors the `Duration` p99 metric for Rover Lambda
* The alarm threshold is ≥ 8000 ms
* The alarm action targets the Ops SNS topic

##### SCENARIO 4: Structured log entry is written on each invocation

**Scenario ID:** ROVER-INFRA-001.6-S4
**Architecture:** Chapter 8 §8.3, ADR-007

**GIVEN**
* Rover Lambda is invoked with a valid request

**WHEN**
* The invocation completes

**THEN**
* CloudWatch Logs contains a JSON log entry with fields `timestamp`, `level`, `service`, `cold_start`, `function_request_id`, `message`, and `rover_id`
* The `service` field equals the value of `POWERTOOLS_SERVICE_NAME`
* No JWT claim fields appear in the log entry

---

### Traceability

| Scenario ID | Parent story | Architecture reference | THEN assertion (short) |
|-------------|--------------|------------------------|------------------------|
| ROVER-STORY-001-S1 | ROVER-STORY-001 | Ch 5 §5.5 | 200 OK; ROVER#rover-1/STATE written with gridId, x=0, y=0, heading="N" |
| ROVER-STORY-001-S2 | ROVER-STORY-001 | Ch 5 §5.5 | 200 OK; ROVER#rover-1/STATE overwritten with x=1, y=1, heading="S" |
| ROVER-BE-001.1-S1 | ROVER-BE-001.1 | Ch 5 §5.3 | Handler extracts roverId, gridId, x, y, heading; calls Rover Repository |
| ROVER-BE-001.2-S1 | ROVER-BE-001.2 | Ch 5 §5.5 | PutItem with PK=ROVER#rover-1, SK=STATE, gridId, x=0, y=0, heading="N" |
| ROVER-BE-001.3-S1 | ROVER-BE-001.3 | Ch 8 §8.2 | 500 returned, ERROR logged, no stack trace in body |
| ROVER-INFRA-001.1-S1 | ROVER-INFRA-001.1 | Ch 7 §7.2–7.3 | SAM resource has python3.12, 128 MB, 10 s, Tracing:Active, env vars |
| ROVER-INFRA-001.2-S1 | ROVER-INFRA-001.2 | Ch 5 §5.1, Ch 7 §7.2, Ch 8 §8.1 | PUT /rovers/{roverId} route exists with CognitoAuthorizer |
| ROVER-INFRA-001.3-S1 | ROVER-INFRA-001.3 | Ch 5 §5.5, Ch 7 §7.3, Ch 8 §8.5 | TABLE_NAME env var resolves to MarsRoverTable |
| ROVER-INFRA-001.4-S1 | ROVER-INFRA-001.4 | Ch 7 §7.4 | Role has GetItem+PutItem on MarsRoverTable, lambda:Invoke on Grid Lambda, events:PutEvents on mars-rover-events |
| ROVER-INFRA-001.5-S1 | ROVER-INFRA-001.5 | Ch 7 §7.2, Ch 4 §4.3 | AWS::Events::EventBus named mars-rover-events exists; EVENT_BUS_NAME resolves to it |
| ROVER-INFRA-001.6-S1 | ROVER-INFRA-001.6 | Ch 7 §7.3, Ch 8 §8.4 | Tracing:Active present in SAM resource |
| ROVER-INFRA-001.6-S2 | ROVER-INFRA-001.6 | Ch 8 §8.4 | Errors alarm ≥ 1/min → SNS |
| ROVER-INFRA-001.6-S3 | ROVER-INFRA-001.6 | Ch 8 §8.4 | Duration p99 alarm ≥ 8000 ms → SNS |
| ROVER-INFRA-001.6-S4 | ROVER-INFRA-001.6 | Ch 8 §8.3, ADR-007 | CloudWatch log entry has all mandatory fields including rover_id, no JWT claims |
