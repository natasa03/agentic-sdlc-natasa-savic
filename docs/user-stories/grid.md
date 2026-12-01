# Grid Domain — User Stories

**Architecture references:** Chapter 4 §4.2, Chapter 5 §5.1, §5.4–5.5, Chapter 7 §7.2–7.4, Chapter 8 §8.2–8.4.

## Assumptions

1. **Coordinate origin** — Shared with the Command domain assumption: `(0, 0)` is the bottom-left corner, `x` increases eastward, `y` increases northward. The architecture does not define this.
2. **Grid dimensions field names** — The architecture names the attributes `width` and `height` in Chapter 5 §5.5. Assumed: the request body uses the same names: `{ "width": <int>, "height": <int> }`.
3. **Obstacles request field** — The architecture does not define the shape of the `PUT /grids/{gridId}` request body beyond the DynamoDB key pattern `OBSTACLE#<x>#<y>`. Assumed: obstacles are passed as an array in the request body: `{ "width": <int>, "height": <int>, "obstacles": [{ "x": <int>, "y": <int> }, ...] }`.
4. **`PUT /grids/{gridId}` update semantics** — Chapter 3 §3.3 lists this as "declare or update a grid" and Chapter 5 §5.5 defines the DynamoDB pattern as an upsert. Grid Lambda has only `dynamodb:GetItem` and `dynamodb:PutItem` (Chapter 7 §7.4); it has no `Query` or `DeleteItem` permission. Therefore obstacles not included in the new request body are **not removed** at MVP — a second `PUT` overwrites the CONFIG item and upserts the listed obstacles, leaving any previously written obstacle items in place. Full replacement would require `Query` and `DeleteItem` permissions, which is an architecture change. **Gap:** full obstacle replacement on update is deferred.
5. **Obstacle outside grid boundary** — The architecture defines no validation rule for an obstacle whose coordinates fall outside the declared grid dimensions. `PUT /grids/{gridId}` does not validate obstacle positions at MVP. **Gap:** obstacle boundary validation is not implemented.

---

## GRID-STORY-001: Declare a grid with dimensions and obstacles

**AS A** mission operator
**I WANT** to declare a grid with its width, height, and obstacle positions via `PUT /grids/{gridId}`
**SO THAT** the rover has a bounded playing field and the system knows where obstacles are before any commands are issued

*Requirements: R-05. Architecture: Chapter 3 §3.3, Chapter 4 §4.2, Chapter 5 §5.4–5.5, Chapter 8 §8.2.*

---

### SCENARIO 1: Grid with obstacles is created and all items are persisted

**Scenario ID:** GRID-STORY-001-S1
**Architecture:** Chapter 5 §5.5

**GIVEN**
* A valid JWT is present in the `Authorization` header
* No grid with id `grid-1` exists in DynamoDB
* The request body is `{ "width": 5, "height": 5, "obstacles": [{ "x": 2, "y": 3 }] }`

**WHEN**
* `PUT /grids/grid-1` is called

**THEN**
* The response status is `200 OK`
* DynamoDB item `PK=GRID#grid-1, SK=CONFIG` has `width=5`, `height=5`
* DynamoDB item `PK=GRID#grid-1, SK=OBSTACLE#2#3` exists

---

### SCENARIO 2: Grid with no obstacles is created

**Scenario ID:** GRID-STORY-001-S2
**Architecture:** Chapter 5 §5.5

**GIVEN**
* A valid JWT is present in the `Authorization` header
* The request body is `{ "width": 10, "height": 10, "obstacles": [] }`

**WHEN**
* `PUT /grids/grid-2` is called

**THEN**
* The response status is `200 OK`
* DynamoDB item `PK=GRID#grid-2, SK=CONFIG` has `width=10`, `height=10`
* No `OBSTACLE#` items exist for `PK=GRID#grid-2`

---

### SCENARIO 3: Existing grid is updated — CONFIG is overwritten and listed obstacles are upserted

**Scenario ID:** GRID-STORY-001-S3
**Architecture:** Chapter 3 §3.3, Chapter 5 §5.5, Chapter 7 §7.4

**GIVEN**
* A valid JWT is present in the `Authorization` header
* Grid `grid-1` already exists with `width=5`, `height=5` and obstacle at `(2, 3)`
* The request body is `{ "width": 8, "height": 8, "obstacles": [{ "x": 1, "y": 1 }] }`

**WHEN**
* `PUT /grids/grid-1` is called

**THEN**
* The response status is `200 OK`
* DynamoDB item `PK=GRID#grid-1, SK=CONFIG` has `width=8`, `height=8`
* DynamoDB item `PK=GRID#grid-1, SK=OBSTACLE#1#1` exists
* DynamoDB item `PK=GRID#grid-1, SK=OBSTACLE#2#3` is **not** asserted to be removed (see Assumption 4: obstacles absent from the new body are left in place at MVP)

---

### FE sub-stories

FE sub-stories: not applicable — API-only service (Architecture: Chapter 3 §3.3, Chapter 5 §5.1). The architecture defines no user interface; the only external actor is the Mission Operator calling a REST API directly.

---

### BE sub-stories

#### GRID-BE-001.1: Grid Handler parses the PUT /grids/{gridId} event and routes to the Grid Repository
Parent: GRID-STORY-001. Architecture: Chapter 5 §5.4, Chapter 8 §8.2.

##### SCENARIO 1: Well-formed request is parsed and forwarded

**Scenario ID:** GRID-BE-001.1-S1
**Architecture:** Chapter 5 §5.4

**GIVEN**
* An API Gateway proxy event contains path parameter `gridId = "grid-1"` and body `{ "width": 5, "height": 5, "obstacles": [{ "x": 2, "y": 3 }] }`

**WHEN**
* The Grid Handler is invoked

**THEN**
* The handler extracts `gridId = "grid-1"`, `width = 5`, `height = 5`, and `obstacles = [{ "x": 2, "y": 3 }]` without error
* The handler calls the Grid Repository with those values

---

#### GRID-BE-001.2: Grid Repository writes the CONFIG item to DynamoDB
Parent: GRID-STORY-001. Architecture: Chapter 5 §5.4–5.5, ADR-002.

##### SCENARIO 1: CONFIG item is written with correct key and attributes

**Scenario ID:** GRID-BE-001.2-S1
**Architecture:** Chapter 5 §5.5

**GIVEN**
* `gridId = "grid-1"`, `width = 5`, `height = 5`

**WHEN**
* The Grid Repository writes the grid configuration

**THEN**
* A `PutItem` is issued with `PK = "GRID#grid-1"`, `SK = "CONFIG"`, `width = 5`, `height = 5`
* No error is raised

---

#### GRID-BE-001.3: Grid Repository writes one OBSTACLE item per obstacle
Parent: GRID-STORY-001. Architecture: Chapter 5 §5.4–5.5, ADR-002.

##### SCENARIO 1: Obstacle item is written with correct key

**Scenario ID:** GRID-BE-001.3-S1
**Architecture:** Chapter 5 §5.5

**GIVEN**
* `gridId = "grid-1"` and obstacle `{ "x": 2, "y": 3 }`

**WHEN**
* The Grid Repository writes the obstacle

**THEN**
* A `PutItem` is issued with `PK = "GRID#grid-1"`, `SK = "OBSTACLE#2#3"`, `x = 2`, `y = 3`
* No error is raised

##### SCENARIO 2: Multiple obstacles produce one PutItem per obstacle

**Scenario ID:** GRID-BE-001.3-S2
**Architecture:** Chapter 5 §5.5

**GIVEN**
* `gridId = "grid-1"` and obstacles `[{ "x": 1, "y": 1 }, { "x": 3, "y": 4 }]`

**WHEN**
* The Grid Repository writes the obstacles

**THEN**
* Two `PutItem` calls are made: one for `SK = "OBSTACLE#1#1"` and one for `SK = "OBSTACLE#3#4"`

---

#### GRID-BE-001.4: Grid Repository handles a DynamoDB infrastructure error
Parent: GRID-STORY-001. Architecture: Chapter 8 §8.2.

##### SCENARIO 1: DynamoDB PutItem failure returns 500

**Scenario ID:** GRID-BE-001.4-S1
**Architecture:** Chapter 8 §8.2

**GIVEN**
* The Grid Repository attempts to write to DynamoDB
* The `PutItem` call raises an infrastructure exception

**WHEN**
* The Grid Handler processes the error

**THEN**
* The exception is caught and logged at `ERROR` level
* The Grid Handler returns HTTP `500 Internal Server Error` with body `{ "error": "Internal error" }`
* No stack trace appears in the response body

---

### INFRA sub-stories

#### GRID-INFRA-001.1: SAM template defines the Grid Lambda function with required settings
Parent: GRID-STORY-001. Architecture: Chapter 7 §7.2–7.3, ADR-001.

##### SCENARIO 1: SAM template contains the correct Lambda configuration

**Scenario ID:** GRID-INFRA-001.1-S1
**Architecture:** Chapter 7 §7.2, Chapter 7 §7.3

**GIVEN**
* The SAM template is the source of truth for all infrastructure

**WHEN**
* The SAM template is inspected

**THEN**
* A resource of type `AWS::Serverless::Function` exists for Grid Lambda
* `Runtime` is `python3.12`
* `MemorySize` is `128`
* `Timeout` is `10`
* `Tracing` is `Active`
* Environment variables include `TABLE_NAME`, `EVENT_BUS_NAME`, `POWERTOOLS_SERVICE_NAME`, and `LOG_LEVEL`

---

#### GRID-INFRA-001.2: API Gateway route PUT /grids/{gridId} is wired to Grid Lambda with Cognito Authoriser
Parent: GRID-STORY-001. Architecture: Chapter 5 §5.1, Chapter 7 §7.2, Chapter 8 §8.1, ADR-006.

##### SCENARIO 1: Route and authoriser are present in the SAM template

**Scenario ID:** GRID-INFRA-001.2-S1
**Architecture:** Chapter 5 §5.1, Chapter 7 §7.2, Chapter 8 §8.1

**GIVEN**
* The SAM template is the source of truth for all infrastructure

**WHEN**
* The SAM template is inspected

**THEN**
* The `Events` section of Grid Lambda includes an `Api` event with `Method: PUT` and `Path: /grids/{gridId}`
* The API Gateway resource has a `CognitoAuthorizer` attached to that route
* The authoriser references the Operators User Pool ARN

---

#### GRID-INFRA-001.3: DynamoDB MarsRover table is defined — reference to COMMAND-INFRA-001.3
Parent: GRID-STORY-001. Architecture: Chapter 5 §5.5, Chapter 7 §7.2, ADR-002.

The `MarsRoverTable` DynamoDB resource is defined once in the SAM template and verified in COMMAND-INFRA-001.3-S1. Grid Lambda shares the same table under the `GRID#` key prefix (Chapter 5 §5.5). No duplicate resource definition is required; this sub-story confirms that Grid Lambda's access to the table is correctly wired via the `TABLE_NAME` environment variable.

##### SCENARIO 1: Grid Lambda receives the table name via environment variable

**Scenario ID:** GRID-INFRA-001.3-S1
**Architecture:** Chapter 5 §5.5, Chapter 7 §7.3, Chapter 8 §8.5

**GIVEN**
* The SAM template defines Grid Lambda

**WHEN**
* The SAM template is inspected

**THEN**
* The `TABLE_NAME` environment variable on Grid Lambda resolves to the same `MarsRoverTable` resource as defined in COMMAND-INFRA-001.3

---

#### GRID-INFRA-001.4: Grid Lambda IAM role grants only the permissions it needs
Parent: GRID-STORY-001. Architecture: Chapter 7 §7.4.

##### SCENARIO 1: Execution role is least-privilege

**Scenario ID:** GRID-INFRA-001.4-S1
**Architecture:** Chapter 7 §7.4

**GIVEN**
* The SAM template defines the Grid Lambda execution role (explicit or via SAM policy)

**WHEN**
* The IAM policy attached to that role is inspected

**THEN**
* The role grants `dynamodb:GetItem` and `dynamodb:PutItem` on the `MarsRoverTable` ARN
* The role does not grant `lambda:InvokeFunction` on any function
* The role does not grant `events:PutEvents`

---

#### GRID-INFRA-001.5: EventBridge events — not applicable
Parent: GRID-STORY-001. Architecture: Chapter 4 §4.3, Chapter 5 §5.3.

Grid Lambda does not publish or consume EventBridge events. Event publishing is performed exclusively by Rover Lambda (Chapter 4 §4.3, Chapter 5 §5.3). No EventBridge resource or permission is needed for this story.

---

#### GRID-INFRA-001.6: Structured logging, X-Ray tracing, and CloudWatch alarms for Grid Lambda
Parent: GRID-STORY-001. Architecture: Chapter 7 §7.3, Chapter 8 §8.3–8.4, ADR-007.

##### SCENARIO 1: X-Ray tracing is active

**Scenario ID:** GRID-INFRA-001.6-S1
**Architecture:** Chapter 7 §7.3, Chapter 8 §8.4

**GIVEN**
* The SAM template defines Grid Lambda

**WHEN**
* The SAM template is inspected

**THEN**
* `Tracing: Active` is set on the Grid Lambda resource

##### SCENARIO 2: CloudWatch error alarm is defined for Grid Lambda

**Scenario ID:** GRID-INFRA-001.6-S2
**Architecture:** Chapter 8 §8.4

**GIVEN**
* The SAM template defines CloudWatch alarms

**WHEN**
* The SAM template is inspected

**THEN**
* A `AWS::CloudWatch::Alarm` resource exists that monitors the `Errors` metric for Grid Lambda
* The alarm threshold is ≥ 1 error in a 1-minute period
* The alarm action targets the Ops SNS topic

##### SCENARIO 3: CloudWatch p99 duration alarm is defined for Grid Lambda

**Scenario ID:** GRID-INFRA-001.6-S3
**Architecture:** Chapter 8 §8.4

**GIVEN**
* The SAM template defines CloudWatch alarms

**WHEN**
* The SAM template is inspected

**THEN**
* A `AWS::CloudWatch::Alarm` resource exists that monitors the `Duration` p99 metric for Grid Lambda
* The alarm threshold is ≥ 8000 ms
* The alarm action targets the Ops SNS topic

##### SCENARIO 4: Structured log entry is written on each invocation

**Scenario ID:** GRID-INFRA-001.6-S4
**Architecture:** Chapter 8 §8.3, ADR-007

**GIVEN**
* Grid Lambda is invoked with a valid request

**WHEN**
* The invocation completes

**THEN**
* CloudWatch Logs contains a JSON log entry with fields `timestamp`, `level`, `service`, `cold_start`, `function_request_id`, `message`, and `grid_id`
* The `service` field equals the value of `POWERTOOLS_SERVICE_NAME`
* No JWT claim fields appear in the log entry

---

### Traceability

| Scenario ID | Parent story | Architecture reference | THEN assertion (short) |
|-------------|--------------|------------------------|------------------------|
| GRID-STORY-001-S1 | GRID-STORY-001 | Ch 5 §5.5 | 200 OK; CONFIG and OBSTACLE#2#3 items written to DynamoDB |
| GRID-STORY-001-S2 | GRID-STORY-001 | Ch 5 §5.5 | 200 OK; CONFIG item written; no OBSTACLE items |
| GRID-STORY-001-S3 | GRID-STORY-001 | Ch 3 §3.3, Ch 5 §5.5, Ch 7 §7.4 | 200 OK; CONFIG updated to width=8/height=8; OBSTACLE#1#1 upserted; old obstacles not asserted removed |
| GRID-BE-001.1-S1 | GRID-BE-001.1 | Ch 5 §5.4 | Handler extracts gridId, width, height, obstacles; calls Grid Repository |
| GRID-BE-001.2-S1 | GRID-BE-001.2 | Ch 5 §5.5 | PutItem with PK=GRID#grid-1, SK=CONFIG, width=5, height=5 |
| GRID-BE-001.3-S1 | GRID-BE-001.3 | Ch 5 §5.5 | PutItem with PK=GRID#grid-1, SK=OBSTACLE#2#3, x=2, y=3 |
| GRID-BE-001.3-S2 | GRID-BE-001.3 | Ch 5 §5.5 | Two PutItem calls for OBSTACLE#1#1 and OBSTACLE#3#4 |
| GRID-BE-001.4-S1 | GRID-BE-001.4 | Ch 8 §8.2 | 500 returned, ERROR logged, no stack trace in body |
| GRID-INFRA-001.1-S1 | GRID-INFRA-001.1 | Ch 7 §7.2–7.3 | SAM resource has python3.12, 128 MB, 10 s, Tracing:Active, env vars |
| GRID-INFRA-001.2-S1 | GRID-INFRA-001.2 | Ch 5 §5.1, Ch 7 §7.2, Ch 8 §8.1 | PUT /grids/{gridId} route exists with CognitoAuthorizer |
| GRID-INFRA-001.3-S1 | GRID-INFRA-001.3 | Ch 5 §5.5, Ch 7 §7.3, Ch 8 §8.5 | TABLE_NAME env var resolves to MarsRoverTable |
| GRID-INFRA-001.4-S1 | GRID-INFRA-001.4 | Ch 7 §7.4 | Role has GetItem+PutItem on MarsRoverTable only; no lambda:Invoke or events:PutEvents |
| GRID-INFRA-001.6-S1 | GRID-INFRA-001.6 | Ch 7 §7.3, Ch 8 §8.4 | Tracing:Active present in SAM resource |
| GRID-INFRA-001.6-S2 | GRID-INFRA-001.6 | Ch 8 §8.4 | Errors alarm ≥ 1/min → SNS |
| GRID-INFRA-001.6-S3 | GRID-INFRA-001.6 | Ch 8 §8.4 | Duration p99 alarm ≥ 8000 ms → SNS |
| GRID-INFRA-001.6-S4 | GRID-INFRA-001.6 | Ch 8 §8.3, ADR-007 | CloudWatch log entry has all mandatory fields including grid_id, no JWT claims |
