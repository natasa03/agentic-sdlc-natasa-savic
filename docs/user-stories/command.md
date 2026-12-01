# Command Domain — User Stories

**Architecture references:** Chapter 4 §4.2–4.3, Chapter 5 §5.1–5.2, Chapter 6 §6.1–6.3, Chapter 7 §7.2–7.4, Chapter 8 §8.2–8.4.

## Assumptions

1. **Coordinate origin** — The architecture does not define which corner of the grid is `(0, 0)`. Assumed: `(0, 0)` is the bottom-left corner, `x` increases eastward, `y` increases northward.
2. **Heading string values** — The architecture does not define the accepted string representations for headings. Assumed: `"N"`, `"E"`, `"S"`, `"W"`.
3. **`commands` request field name** — The architecture specifies the endpoint `POST /rovers/{roverId}/commands` and describes the payload as a "command string" (Chapter 3 §3.3) but does not name the JSON body field. Assumed: `{ "commands": "<string>" }`.
4. **Rover-not-found 404 body** — Chapter 8 §8.2 gives the template `{ "error": "Rover <id> not found" }`. Assumed: the literal `<id>` is replaced with the actual `roverId` from the path.

---

## COMMAND-STORY-001: Submit a command string and receive the rover's final position

**AS A** mission operator
**I WANT** to submit a string of commands to a rover via `POST /rovers/{roverId}/commands`
**SO THAT** I receive the rover's final position and heading in a single HTTP response

*Requirements: R-01. Architecture: Chapter 3 §3.3, Chapter 4 §4.3, Chapter 5 §5.2, Chapter 6 §6.1–6.3, Chapter 8 §8.2.*

---

### SCENARIO 1: Happy path — all commands execute and rover reaches final position

**Scenario ID:** COMMAND-STORY-001-S1
**Architecture:** Chapter 6 §6.1

**GIVEN**
* A valid JWT is present in the `Authorization` header
* Grid `grid-1` exists in DynamoDB with `width: 5`, `height: 5` and no obstacles
* Rover `rover-1` exists in DynamoDB at position `(0, 0)` heading `"N"` on grid `grid-1`
* The request body is `{ "commands": "MMRM" }`

**WHEN**
* `POST /rovers/rover-1/commands` is called

**THEN**
* The response status is `200 OK`
* The response body is `{ "x": 1, "y": 2, "heading": "E", "status": "OK" }`
* DynamoDB item `PK=ROVER#rover-1, SK=STATE` has `x=1`, `y=2`, `heading="E"`

---

### SCENARIO 2: Rover not found — 404 returned before any state is written

**Scenario ID:** COMMAND-STORY-001-S2
**Architecture:** Chapter 8 §8.2, Chapter 8 §8.6

**GIVEN**
* A valid JWT is present in the `Authorization` header
* No rover with id `rover-99` exists in DynamoDB
* The request body is `{ "commands": "M" }`

**WHEN**
* `POST /rovers/rover-99/commands` is called

**THEN**
* The response status is `404 Not Found`
* The response body is `{ "error": "Rover rover-99 not found" }`
* No DynamoDB write occurs

---

### FE sub-stories

FE sub-stories: not applicable — API-only service (Architecture: Chapter 3 §3.3, Chapter 5 §5.1). The architecture defines no user interface; the only external actor is the Mission Operator calling a REST API directly.

---

### BE sub-stories

#### COMMAND-BE-001.1: Command Handler parses the API Gateway event and routes to the orchestrator
Parent: COMMAND-STORY-001. Architecture: Chapter 5 §5.2, Chapter 8 §8.2.

##### SCENARIO 1: Well-formed request is parsed and forwarded

**Scenario ID:** COMMAND-BE-001.1-S1
**Architecture:** Chapter 5 §5.2

**GIVEN**
* An API Gateway proxy event contains path parameter `roverId = "rover-1"` and body `{ "commands": "MML" }`

**WHEN**
* The Command Handler is invoked

**THEN**
* The handler extracts `roverId = "rover-1"` and `commands = "MML"` without error
* The handler calls the Command Orchestrator with those two values

---

#### COMMAND-BE-001.2: Command Parser tokenises the command string into a list of commands
Parent: COMMAND-STORY-001. Architecture: Chapter 5 §5.2.

##### SCENARIO 1: Valid string is tokenised correctly

**Scenario ID:** COMMAND-BE-001.2-S1
**Architecture:** Chapter 5 §5.2

**GIVEN**
* The command string is `"LMRMR"`

**WHEN**
* The Command Parser processes the string

**THEN**
* The result is the list `["L", "M", "R", "M", "R"]` with no error raised

---

#### COMMAND-BE-001.3: Command Validator accepts strings containing only L, R, M
Parent: COMMAND-STORY-001. Architecture: Chapter 5 §5.2, Chapter 8 §8.6.

##### SCENARIO 1: Valid string passes validation

**Scenario ID:** COMMAND-BE-001.3-S1
**Architecture:** Chapter 5 §5.2

**GIVEN**
* The command string is `"LRMMLR"`

**WHEN**
* The Command Validator processes the string

**THEN**
* No `ValidationError` is raised
* The validator returns without error

---

#### COMMAND-BE-001.4: Command Orchestrator invokes Rover Lambda synchronously and returns the result
Parent: COMMAND-STORY-001. Architecture: Chapter 4 §4.3, Chapter 5 §5.2, ADR-004.

##### SCENARIO 1: Rover Lambda returns OK — orchestrator propagates the position

**Scenario ID:** COMMAND-BE-001.4-S1
**Architecture:** Chapter 4 §4.3, ADR-004

**GIVEN**
* The Command Validator has passed the command list `["M", "M"]`
* Rover Lambda is reachable and returns `{ "x": 0, "y": 2, "heading": "N", "status": "OK" }`

**WHEN**
* The Command Orchestrator invokes Rover Lambda with `roverId` and the command list

**THEN**
* The invocation uses `InvocationType: RequestResponse`
* The orchestrator returns `{ "x": 0, "y": 2, "heading": "N", "status": "OK" }` to the handler

##### SCENARIO 2: Rover Lambda returns 404 — orchestrator propagates the 404

**Scenario ID:** COMMAND-BE-001.4-S2
**Architecture:** Chapter 8 §8.2, Chapter 8 §8.6

**GIVEN**
* The Command Validator has passed the command list `["M"]`
* Rover Lambda returns a `404` payload `{ "error": "Rover rover-99 not found" }`

**WHEN**
* The Command Orchestrator invokes Rover Lambda

**THEN**
* The orchestrator surfaces the `404` to the Command Handler
* The Command Handler returns HTTP `404 Not Found` with body `{ "error": "Rover rover-99 not found" }`

##### SCENARIO 3: Rover Lambda invoke fails — orchestrator returns 500

**Scenario ID:** COMMAND-BE-001.4-S3
**Architecture:** Chapter 8 §8.2

**GIVEN**
* The Command Validator has passed the command list `["M"]`
* The Lambda invoke call raises an infrastructure exception

**WHEN**
* The Command Orchestrator attempts to invoke Rover Lambda

**THEN**
* The exception is caught and logged at `ERROR` level
* The Command Handler returns HTTP `500 Internal Server Error` with body `{ "error": "Internal error" }`
* No stack trace appears in the response body

---

### INFRA sub-stories

#### COMMAND-INFRA-001.1: SAM template defines the Command Lambda function with required settings
Parent: COMMAND-STORY-001. Architecture: Chapter 7 §7.2–7.3, ADR-001.

##### SCENARIO 1: SAM template contains the correct Lambda configuration

**Scenario ID:** COMMAND-INFRA-001.1-S1
**Architecture:** Chapter 7 §7.2, Chapter 7 §7.3

**GIVEN**
* The SAM template is the source of truth for all infrastructure

**WHEN**
* The SAM template is inspected

**THEN**
* A resource of type `AWS::Serverless::Function` exists for Command Lambda
* `Runtime` is `python3.12`
* `MemorySize` is `128`
* `Timeout` is `10`
* `Tracing` is `Active`
* Environment variables include `TABLE_NAME`, `EVENT_BUS_NAME`, `POWERTOOLS_SERVICE_NAME`, and `LOG_LEVEL`

---

#### COMMAND-INFRA-001.2: API Gateway route POST /rovers/{roverId}/commands is wired to Command Lambda with Cognito Authoriser
Parent: COMMAND-STORY-001. Architecture: Chapter 5 §5.1, Chapter 7 §7.2, Chapter 8 §8.1, ADR-006.

##### SCENARIO 1: Route and authoriser are present in the SAM template

**Scenario ID:** COMMAND-INFRA-001.2-S1
**Architecture:** Chapter 5 §5.1, Chapter 7 §7.2, Chapter 8 §8.1

**GIVEN**
* The SAM template is the source of truth for all infrastructure

**WHEN**
* The SAM template is inspected

**THEN**
* The `Events` section of Command Lambda includes an `Api` event with `Method: POST` and `Path: /rovers/{roverId}/commands`
* The API Gateway resource has a `CognitoAuthorizer` attached to that route
* The authoriser references the Operators User Pool ARN

---

#### COMMAND-INFRA-001.3: DynamoDB MarsRover table is defined with the correct key schema and billing mode
Parent: COMMAND-STORY-001. Architecture: Chapter 5 §5.5, Chapter 7 §7.2, ADR-002.

##### SCENARIO 1: Table resource is correct in the SAM template

**Scenario ID:** COMMAND-INFRA-001.3-S1
**Architecture:** Chapter 5 §5.5, Chapter 7 §7.2

**GIVEN**
* The SAM template is the source of truth for all infrastructure

**WHEN**
* The SAM template is inspected

**THEN**
* A resource of type `AWS::DynamoDB::Table` (or `AWS::Serverless::SimpleTable`) named `MarsRoverTable` exists
* The primary key is a composite key: `PK` (String, HASH) and `SK` (String, RANGE)
* `BillingMode` is `PAY_PER_REQUEST`
* `PointInTimeRecoverySpecification` has `PointInTimeRecoveryEnabled: true`

---

#### COMMAND-INFRA-001.4: Command Lambda IAM role grants only the permissions it needs
Parent: COMMAND-STORY-001. Architecture: Chapter 7 §7.4.

##### SCENARIO 1: Execution role is least-privilege

**Scenario ID:** COMMAND-INFRA-001.4-S1
**Architecture:** Chapter 7 §7.4

**GIVEN**
* The SAM template defines the Command Lambda execution role (explicit or via SAM policy)

**WHEN**
* The IAM policy attached to that role is inspected

**THEN**
* The role grants `lambda:InvokeFunction` on the Rover Lambda ARN
* The role does not grant any `dynamodb:*` permission
* The role does not grant `events:PutEvents`

---

#### COMMAND-INFRA-001.5: EventBridge events — not applicable
Parent: COMMAND-STORY-001. Architecture: Chapter 4 §4.3, Chapter 5 §5.3.

Command Lambda does not publish or consume EventBridge events. Event publishing is performed by Rover Lambda (Chapter 4 §4.3, Chapter 5 §5.3). No EventBridge resource is needed in this sub-story.

---

#### COMMAND-INFRA-001.6: Structured logging, X-Ray tracing, and CloudWatch alarms for Command Lambda
Parent: COMMAND-STORY-001. Architecture: Chapter 7 §7.3, Chapter 8 §8.3–8.4, ADR-007.

##### SCENARIO 1: X-Ray tracing is active

**Scenario ID:** COMMAND-INFRA-001.6-S1
**Architecture:** Chapter 7 §7.3, Chapter 8 §8.4

**GIVEN**
* The SAM template defines Command Lambda

**WHEN**
* The SAM template is inspected

**THEN**
* `Tracing: Active` is set on the Command Lambda resource

##### SCENARIO 2: CloudWatch error alarm is defined for Command Lambda

**Scenario ID:** COMMAND-INFRA-001.6-S2
**Architecture:** Chapter 8 §8.4

**GIVEN**
* The SAM template defines CloudWatch alarms

**WHEN**
* The SAM template is inspected

**THEN**
* A `AWS::CloudWatch::Alarm` resource exists that monitors the `Errors` metric for Command Lambda
* The alarm threshold is ≥ 1 error in a 1-minute period
* The alarm action targets the Ops SNS topic

##### SCENARIO 3: CloudWatch p99 duration alarm is defined for Command Lambda

**Scenario ID:** COMMAND-INFRA-001.6-S3
**Architecture:** Chapter 8 §8.4

**GIVEN**
* The SAM template defines CloudWatch alarms

**WHEN**
* The SAM template is inspected

**THEN**
* A `AWS::CloudWatch::Alarm` resource exists that monitors the `Duration` p99 metric for Command Lambda
* The alarm threshold is ≥ 8000 ms
* The alarm action targets the Ops SNS topic

##### SCENARIO 4: Structured log entry is written on each invocation

**Scenario ID:** COMMAND-INFRA-001.6-S4
**Architecture:** Chapter 8 §8.3, ADR-007

**GIVEN**
* Command Lambda is invoked with a valid request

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
| COMMAND-STORY-001-S1 | COMMAND-STORY-001 | Ch 6 §6.1 | 200 OK, body `{x:1,y:2,heading:"E",status:"OK"}`, DynamoDB updated |
| COMMAND-STORY-001-S2 | COMMAND-STORY-001 | Ch 8 §8.2, Ch 8 §8.6 | 404, body `{error:"Rover rover-99 not found"}`, no DynamoDB write |
| COMMAND-BE-001.1-S1 | COMMAND-BE-001.1 | Ch 5 §5.2 | Handler extracts roverId and commands, calls orchestrator |
| COMMAND-BE-001.2-S1 | COMMAND-BE-001.2 | Ch 5 §5.2 | Parser returns `["L","M","R","M","R"]` |
| COMMAND-BE-001.3-S1 | COMMAND-BE-001.3 | Ch 5 §5.2 | No ValidationError raised |
| COMMAND-BE-001.4-S1 | COMMAND-BE-001.4 | Ch 4 §4.3, ADR-004 | Orchestrator invokes Rover Lambda (RequestResponse), returns OK position |
| COMMAND-BE-001.4-S2 | COMMAND-BE-001.4 | Ch 8 §8.2, Ch 8 §8.6 | 404 propagated to caller |
| COMMAND-BE-001.4-S3 | COMMAND-BE-001.4 | Ch 8 §8.2 | 500 returned, no stack trace in body, ERROR logged |
| COMMAND-INFRA-001.1-S1 | COMMAND-INFRA-001.1 | Ch 7 §7.2–7.3 | SAM resource has python3.12, 128 MB, 10 s, Tracing:Active, env vars |
| COMMAND-INFRA-001.2-S1 | COMMAND-INFRA-001.2 | Ch 5 §5.1, Ch 7 §7.2, Ch 8 §8.1 | POST route exists with CognitoAuthorizer |
| COMMAND-INFRA-001.3-S1 | COMMAND-INFRA-001.3 | Ch 5 §5.5, Ch 7 §7.2 | DynamoDB table has composite PK/SK, PAY_PER_REQUEST, PITR enabled |
| COMMAND-INFRA-001.4-S1 | COMMAND-INFRA-001.4 | Ch 7 §7.4 | Role has lambda:InvokeFunction on Rover Lambda only; no dynamodb or events permissions |
| COMMAND-INFRA-001.6-S1 | COMMAND-INFRA-001.6 | Ch 7 §7.3, Ch 8 §8.4 | Tracing:Active present in SAM resource |
| COMMAND-INFRA-001.6-S2 | COMMAND-INFRA-001.6 | Ch 8 §8.4 | Errors alarm ≥ 1/min → SNS |
| COMMAND-INFRA-001.6-S3 | COMMAND-INFRA-001.6 | Ch 8 §8.4 | Duration p99 alarm ≥ 8000 ms → SNS |
| COMMAND-INFRA-001.6-S4 | COMMAND-INFRA-001.6 | Ch 8 §8.3, ADR-007 | CloudWatch log entry has all mandatory fields, no JWT claims |
