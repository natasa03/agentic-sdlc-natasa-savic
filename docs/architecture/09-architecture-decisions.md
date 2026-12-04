# 9. Architecture Decisions

## Index

| ADR | Title | Status |
|-----|-------|--------|
| ADR-001 | Python 3.12 serverless stack on AWS (Lambda, DynamoDB, SAM) | Accepted |
| ADR-002 | Single-table DynamoDB design | Accepted |
| ADR-003 | Three bounded contexts: Command, Rover, Grid | Accepted |
| ADR-004 | Synchronous Lambda-to-Lambda orchestration for the command flow | Accepted |
| ADR-005 | Best-effort EventBridge publishing | Accepted |
| ADR-006 | API Gateway Cognito Authoriser for authentication | Accepted |
| ADR-007 | Structured JSON logging via AWS Lambda Powertools | Accepted |

---

## ADR-001: Python 3.12 serverless stack on AWS (Lambda, DynamoDB, SAM)

**Status:** Accepted

**Context:**
The Mars Rover kata needs a runtime, a way to expose the command API and a place to store rover state.
The solution must be cheap to run, easy to test with TDD/BDD and deployable with the CI/CD pipeline built later in this course.

**Decision:**
- Language: Python 3.12
- Compute: AWS Lambda behind Amazon API Gateway (REST)
- Data storage: Amazon DynamoDB, single-table design, on-demand billing
- Infrastructure as Code and deployment: AWS SAM
- Authentication: Amazon Cognito (JWT)

**Rationale:**
- Serverless scales to zero, so an idle kata costs nothing
- Python and pytest make TDD/BDD fast
- SAM deploys everything from one template and fits the Module 4 pipeline
- A single DynamoDB table needs no servers or connection pooling

**Consequences:**
- DynamoDB access patterns must be designed upfront
- Lambda cold starts add some latency
- The team must learn SAM and DynamoDB data modeling

---

## ADR-002: Single-table DynamoDB design

**Status:** Accepted

**Context:**
The service needs to persist rover state (position, heading, grid ID) and grid configuration (dimensions, obstacles). These are accessed by different Lambda functions with distinct access patterns. DynamoDB requires access patterns to be known upfront; running multiple tables would add operational overhead without benefit at this scale.

**Decision:**
Use a single DynamoDB table (`MarsRover`) with a composite primary key (`PK`, `SK`) and a key-prefix convention (`ROVER#`, `GRID#`, `OBSTACLE#`) to separate entity types within the same table.

**Rationale:**
- A single table needs one set of IAM permissions, one CloudFormation resource, and one capacity setting
- The access patterns are simple and well-defined (see Chapter 5 section 5.5); no cross-entity joins are needed
- On-demand billing means zero cost when idle

**Consequences:**
- Access patterns must be documented before the schema is finalised (CV-03)
- All Lambda functions that touch DynamoDB must agree on the key-prefix convention; a mismatch causes silent data errors
- Adding a new access pattern that cannot be served by the primary key requires a secondary index and a schema migration

---

## ADR-003: Three bounded contexts — Command, Rover, Grid

**Status:** Accepted

**Context:**
The kata has three distinct areas of domain responsibility: parsing and validating command strings, applying movement to a rover, and enforcing grid boundaries and obstacles. Without explicit boundaries, these concerns tend to merge into a single Lambda, making the rules hard to test and change independently.

**Decision:**
Split the system into three bounded contexts, each owning its own Lambda function(s), domain model, and DynamoDB partition:
- **Command BC**: parses and validates command strings
- **Rover BC**: tracks position and heading, applies movement
- **Grid BC**: defines the grid, records obstacles, answers boundary and collision queries

**Rationale:**
- Each context can be tested in isolation with pure Python unit tests
- Grid boundary and obstacle checks are pure functions with no side effects (Chapter 4 section 4.4)
- A change to movement rules does not require touching the command parser or the grid model

**Consequences:**
- Cross-context calls add a Lambda invocation hop and its associated latency
- The team must maintain three Lambda functions and SAM definitions
- Domain concepts may appear in more than one context; whether to share them as a library is an implementation decision deferred to development

---

## ADR-004: Synchronous Lambda-to-Lambda orchestration for the command flow

**Status:** Accepted

**Context:**
The `POST /rovers/{roverId}/commands` operation must return the rover's final position in the HTTP response (R-01). The command string must be validated, the rover must be moved, and the grid must be consulted for each `M` command — all within a single request. An asynchronous, event-driven flow would require the caller to poll and would complicate error reporting.

**Decision:**
Use synchronous Lambda-to-Lambda invocation (`InvocationType: RequestResponse`) for the command flow: Command Lambda invokes Rover Lambda, which invokes Grid Lambda for each `M` command. The final position propagates back up the call chain and is returned in the HTTP response.

**Rationale:**
- The caller receives the final position and status (`OK` or `BLOCKED`) in a single HTTP response, satisfying R-01
- Error responses (validation failure, rover not found, infrastructure error) can be translated and returned immediately
- No polling endpoint or callback mechanism is needed at MVP

**Consequences:**
- The total execution time is the sum of all Lambda hops plus DynamoDB reads; this must stay within the 10 s timeout (TC-08)
- A domain error in an inner Lambda (e.g. rover not found) is translated by Command Lambda into the appropriate HTTP response (`404`); an infrastructure error (e.g. DynamoDB timeout) propagates as `500`
- Lambda-to-Lambda coupling means the three contexts are not independently deployable without coordination; EventBridge is used for notifications only, not orchestration

---

## ADR-005: Best-effort EventBridge publishing

**Status:** Accepted

**Context:**
After a successful command sequence, the system should publish `RoverMoved` or `ObstacleDetected` to EventBridge (R-06). The publish happens inside the synchronous call chain, just before Rover Lambda returns. A publish failure must not fail the HTTP response, because the caller's primary need is the final rover position, not the notification event.

**Decision:**
Rover Lambda publishes to EventBridge on a best-effort basis: the `PutEvents` call is made before returning to Command Lambda, but any exception from `PutEvents` is caught, logged at `WARNING` level, and swallowed. The HTTP response is not affected by a publish failure. No event is published for a boundary violation.

**Rationale:**
- R-01 (return final position) has higher priority than R-06 (publish event)
- A Lambda cannot do reliable work after it returns, so the publish must happen before the return
- EventBridge `PutEvents` is highly available; transient failures are rare and acceptable at MVP

**Consequences:**
- A publish failure is silent to the caller; downstream consumers may miss events without knowing it
- There is no retry or dead-letter mechanism for publish failures at MVP; this is accepted technical debt
- If reliable event delivery becomes a requirement, the design must move to a transactional outbox pattern

---

## ADR-006: API Gateway Cognito Authoriser for authentication

**Status:** Accepted

**Context:**
Every API operation must be authenticated (R-04). Authentication logic could live in each Lambda, in a custom Lambda authoriser, or in a managed API Gateway authoriser. Keeping auth in application code duplicates the concern across all handlers and introduces risk of inconsistent enforcement.

**Decision:**
Use an API Gateway Cognito Authoriser attached to all routes. API Gateway validates the JWT against the Operators User Pool's JWKS endpoint before invoking any Lambda. No Lambda contains authentication code.

**Rationale:**
- Authentication is enforced at the entry point before any Lambda is invoked; a missing or invalid token never reaches application code (TC-06)
- The Cognito Authoriser is managed by AWS; there is no authoriser Lambda to maintain
- JWT claims are available to Lambda functions in the event context if fine-grained authorisation is needed later

**Consequences:**
- All routes are protected uniformly; there is no mechanism to expose a public endpoint without removing the authoriser
- Fine-grained authorisation (per-rover or per-operator scoping) requires a custom Lambda authoriser or Cognito groups, deferred to a future iteration
- The Cognito User Pool and App Client must be provisioned and their configuration kept in sync with the API Gateway authoriser setting

---

## ADR-007: Structured JSON logging via AWS Lambda Powertools

**Status:** Accepted

**Context:**
All Lambda functions need consistent, queryable log output. Ad-hoc `print` statements produce unstructured logs that are hard to filter in CloudWatch Logs Insights. The team needs a lightweight logging library that works in Lambda without adding a heavy dependency.

**Decision:**
Use [AWS Lambda Powertools for Python](https://docs.powertools.aws.dev/lambda/python/) for structured JSON logging across all Lambda functions. Every log entry includes mandatory fields (`timestamp`, `level`, `service`, `cold_start`, `function_request_id`). JWT claims are never logged; DynamoDB item contents are logged only at `DEBUG` level.

**Rationale:**
- Powertools is a first-party AWS library maintained for Lambda; it adds no container or server dependency
- Structured JSON makes log entries directly queryable with CloudWatch Logs Insights
- The `POWERTOOLS_SERVICE_NAME` environment variable ties every log entry to its bounded context without code changes

**Consequences:**
- Powertools must be included in each Lambda's dependency list (`requirements.txt`)
- Log verbosity is controlled by the `LOG_LEVEL` environment variable; `DEBUG` must not be enabled in `prod` to avoid logging DynamoDB item contents
- Teams consuming logs must parse JSON; plain-text log consumers need updating
