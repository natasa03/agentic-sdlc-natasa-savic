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

#### COMMAND-INFRA-001.1: Dockerfile builds successfully on python:3.12-slim
Parent: COMMAND-STORY-001. Source: `Dockerfile`.

##### SCENARIO 1: Docker build exits with code 0

**Scenario ID:** COMMAND-INFRA-001.1-S1
**Source:** `Dockerfile`

**GIVEN**
* The repository root contains a valid `Dockerfile` based on the `python:3.12-slim` image
* The working directory is the repository root

**WHEN**
* `docker build -t kata-tests .` is executed

**THEN**
* The command exits with code `0`
* No build step produces an error message

---

#### COMMAND-INFRA-001.2: Test suite runs inside the container and exits with code 0
Parent: COMMAND-STORY-001. Source: `Dockerfile`, `scripts/hooks/docker-test.sh`.

##### SCENARIO 1: pytest passes inside the container

**Scenario ID:** COMMAND-INFRA-001.2-S1
**Source:** `Dockerfile`, `scripts/hooks/docker-test.sh`

**GIVEN**
* The image `kata-tests` has been built successfully (COMMAND-INFRA-001.1-S1 passes)

**WHEN**
* `docker run --rm kata-tests` is executed

**THEN**
* pytest runs inside the container
* The container exits with code `0`
* The pytest output reports zero failures and zero errors

---

#### COMMAND-INFRA-001.3: Dependencies from requirements.txt are installed with pip --no-cache-dir and pytest is importable
Parent: COMMAND-STORY-001. Source: `Dockerfile`, `requirements.txt`.

##### SCENARIO 1: pytest is importable after the build

**Scenario ID:** COMMAND-INFRA-001.3-S1
**Source:** `Dockerfile`, `requirements.txt`

**GIVEN**
* `requirements.txt` lists all runtime and test dependencies including `pytest`
* The `Dockerfile` installs them with `pip install --no-cache-dir -r requirements.txt`

**WHEN**
* `docker run --rm kata-tests python -c "import pytest"` is executed

**THEN**
* The command exits with code `0`
* No `ModuleNotFoundError` is produced

---

#### COMMAND-INFRA-001.4: Project structure supports pytest discovery without extra arguments
Parent: COMMAND-STORY-001. Source: `src/`, `tests/`.

##### SCENARIO 1: pytest discovers tests without extra configuration flags

**Scenario ID:** COMMAND-INFRA-001.4-S1
**Source:** `src/`, `tests/`

**GIVEN**
* Implementation modules live under `src/`
* Test files matching `test_*.py` live under `tests/`
* No `-p`, `--rootdir`, or other discovery flags are passed

**WHEN**
* `docker run --rm kata-tests` runs pytest with no extra arguments

**THEN**
* pytest collects at least one test item
* No "no tests ran" or "collection error" appears in the output
* The process exits with code `0`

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
| COMMAND-INFRA-001.1-S1 | COMMAND-INFRA-001.1 | `Dockerfile` | `docker build -t kata-tests .` exits code 0 |
| COMMAND-INFRA-001.2-S1 | COMMAND-INFRA-001.2 | `Dockerfile`, `scripts/hooks/docker-test.sh` | `docker run --rm kata-tests` runs pytest, exits code 0, zero failures |
| COMMAND-INFRA-001.3-S1 | COMMAND-INFRA-001.3 | `Dockerfile`, `requirements.txt` | `import pytest` exits code 0, no ModuleNotFoundError |
| COMMAND-INFRA-001.4-S1 | COMMAND-INFRA-001.4 | `src/`, `tests/` | pytest collects ≥ 1 test, no collection error, exits code 0 |
