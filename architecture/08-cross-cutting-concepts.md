# 8. Cross-cutting Concepts

This chapter describes the concerns that apply uniformly across all three bounded contexts and all Lambda functions.

---

## 8.1 Authentication and Authorisation

**Authentication** is handled entirely by API Gateway (TC-06). Every inbound request must carry a `Bearer` JWT in the `Authorization` header. API Gateway's Cognito Authoriser validates the token against the Operators User Pool's JWKS endpoint before invoking any Lambda. A request with a missing, expired, or invalid token is rejected with `401 Unauthorized` by API Gateway — no Lambda code is involved.

**Authorisation** at MVP is binary: a valid JWT grants access to all operations. Fine-grained authorisation (e.g. per-rover or per-operator scoping) is deferred to a future iteration.

**Lambda execution identity** follows least privilege (see Chapter 7 section 7.4). Each Lambda's IAM execution role grants only the specific actions it needs; no role has `*` permissions.

---

## 8.2 Error Handling

All Lambda handlers follow the same error-handling contract.

### Response codes

| Situation | HTTP status | Body |
|-----------|-------------|------|
| Successful command execution | `200 OK` | `{ x, y, heading, status: "OK" }` |
| Rover blocked (obstacle or boundary) | `200 OK` | `{ x, y, heading, status: "BLOCKED", reason: "obstacle" \| "boundary" }` |
| Invalid command string | `400 Bad Request` | `{ error: "Invalid command '<char>' at position <n>" }` (1-based) |
| Missing or invalid JWT | `401 Unauthorized` | Returned by API Gateway, not by Lambda |
| Rover or grid not found | `404 Not Found` | `{ error: "Rover <id> not found" }` |
| Unhandled internal error | `500 Internal Server Error` | `{ error: "Internal error" }` — no stack trace in response |

### Error propagation rules

- **Domain errors** (validation failure, rover or grid not found) are caught at the handler boundary and translated to the appropriate HTTP response (`400` or `404`). They must never surface as unhandled exceptions.
- **Infrastructure errors** (DynamoDB timeout, Lambda invoke failure) are caught, logged with full context, and returned as `500`. The original exception is never forwarded to the caller.
- **EventBridge publish failures** are caught, logged at `WARNING` level, and swallowed. They must not cause the HTTP response to fail (see Chapter 4 section 4.3, step 6).
- **Internal payload errors** in Rover Lambda or Grid Lambda (malformed payload from a calling Lambda) are treated as programming errors and returned as `500` to the caller, not `400`, since the caller is always another Lambda, not the end user.
- **Unhandled exceptions** that escape the handler are caught by the Lambda runtime, which returns a generic `500`. CloudWatch Logs and X-Ray capture the full trace.

---

## 8.3 Logging

All Lambda functions use structured JSON logging via [AWS Lambda Powertools for Python](https://docs.powertools.aws.dev/lambda/python/).

### Log format

Every log entry is a JSON object. The mandatory fields are:

| Field | Source | Example |
|-------|--------|---------|
| `timestamp` | Powertools | `"2024-03-15T12:00:00.000Z"` |
| `level` | Powertools | `"INFO"` |
| `service` | `POWERTOOLS_SERVICE_NAME` env var | `"command-lambda"` |
| `cold_start` | Powertools | `true` |
| `function_request_id` | Lambda context | `"abc-123"` |
| `message` | Application | `"Command string validated"` |
| `rover_id` | Application | `"rover-42"` |

Additional fields (e.g. `grid_id`, `command_count`, `blocked_at`) are appended per handler.

### Log levels

| Level | Usage |
|-------|-------|
| `DEBUG` | Per-command step detail (enabled in `staging`, disabled in `prod`) |
| `INFO` | Request received, validation passed, state persisted, event published |
| `WARNING` | EventBridge publish failure (swallowed); unexpected but non-fatal condition |
| `ERROR` | Infrastructure error caught and translated to `500`; unhandled exception |

### Sensitive data

Rover positions and grid dimensions are not sensitive. JWT claims are **never** logged. DynamoDB item contents are logged only at `DEBUG` level.

---

## 8.4 Observability

### Tracing

AWS X-Ray is enabled on all Lambda functions (`Tracing: Active` in the SAM template). X-Ray traces cover the full synchronous call chain: API Gateway → Command Lambda → Rover Lambda → Grid Lambda, plus DynamoDB and EventBridge segments.

### Metrics and alarms

The following CloudWatch alarms are defined in the SAM template:

| Alarm | Metric | Threshold | Action |
|-------|--------|-----------|--------|
| Lambda errors | `Errors` per function | ≥ 1 in 1 minute | SNS notification |
| Lambda duration | `Duration` p99 per function | ≥ 8 000 ms | SNS notification |
| DynamoDB throttles | `ThrottledRequests` on `MarsRover` table | ≥ 1 in 1 minute | SNS notification |

---

## 8.5 Configuration Management

Runtime configuration is passed to Lambda functions through environment variables set in the SAM template (see Chapter 7 section 7.3). The following variables are set on every function:

| Variable | Value | Purpose |
|----------|-------|---------|
| `TABLE_NAME` | `!Ref MarsRoverTable` | DynamoDB table name |
| `EVENT_BUS_NAME` | `!Ref MarsRoverEventBus` | EventBridge bus name |
| `POWERTOOLS_SERVICE_NAME` | Function name | Appears in every log entry |
| `LOG_LEVEL` | `INFO` (prod) / `DEBUG` (staging) | Controls log verbosity |

No hard-coded resource names or ARNs appear in application code. If a secret is needed in a future iteration, it is stored in SSM Parameter Store under `/mars-rover/*` and read at cold start (OC-04); it is never stored in an environment variable.

---

## 8.6 Input Validation

All input validation is centralised in the **Command BC** (Command Lambda). No other Lambda performs validation of the command string. Each Lambda does, however, validate its own invocation payload:

- **Rover Lambda** verifies that `roverId` and `commands` are present and that the rover exists in DynamoDB before processing. A missing rover is a domain error; Command Lambda translates the `404` response from Rover Lambda into a `404 Not Found` to the caller.
- **Grid Lambda** verifies that `gridId`, `x`, and `y` are present and of the correct type before querying DynamoDB.

A malformed internal payload (e.g. a missing required field sent by the calling Lambda) is a programming error, not a user error. Rover Lambda and Grid Lambda return `500` for a malformed payload, since their callers are always other Lambdas, never the end user.

---

## 8.7 Testing

Each bounded context has its own pytest test suite, co-located with the Lambda source under `tests/unit/<context>/`. Tests do not cross context boundaries.

**Command BC** tests cover the parser (tokenisation) and the validator (every character in and outside `{L, R, M}`, 1-based error positions).

**Rover BC** tests cover the Movement Service: heading changes for `L` and `R`, position changes for `M`, and the stop-on-block behaviour when Grid Client returns `allowed: false`.

**Grid BC** tests cover the Boundary Service and Obstacle Service as pure functions (see Chapter 4 section 4.4). No DynamoDB or Lambda call is made in these tests; the services receive plain Python values and return a decision.

The pre-commit hooks (lint, format) and the full pytest suite run in the CI pipeline's Verify stage before `sam build` is allowed to proceed (see Chapter 7 section 7.5). A test failure blocks the deployment.
