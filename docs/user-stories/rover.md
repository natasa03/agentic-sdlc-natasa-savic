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

#### ROVER-INFRA-001.1: Dockerfile builds successfully on python:3.12-slim
Parent: ROVER-STORY-001. Source: `Dockerfile`.

##### SCENARIO 1: Docker build exits with code 0

**Scenario ID:** ROVER-INFRA-001.1-S1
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

#### ROVER-INFRA-001.2: Test suite runs inside the container and exits with code 0
Parent: ROVER-STORY-001. Source: `Dockerfile`, `scripts/hooks/docker-test.sh`.

##### SCENARIO 1: pytest passes inside the container

**Scenario ID:** ROVER-INFRA-001.2-S1
**Source:** `Dockerfile`, `scripts/hooks/docker-test.sh`

**GIVEN**
* The image `kata-tests` has been built successfully (ROVER-INFRA-001.1-S1 passes)

**WHEN**
* `docker run --rm kata-tests` is executed

**THEN**
* pytest runs inside the container
* The container exits with code `0`
* The pytest output reports zero failures and zero errors

---

#### ROVER-INFRA-001.3: Dependencies from requirements.txt are installed with pip --no-cache-dir and pytest is importable
Parent: ROVER-STORY-001. Source: `Dockerfile`, `requirements.txt`.

##### SCENARIO 1: pytest is importable after the build

**Scenario ID:** ROVER-INFRA-001.3-S1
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

#### ROVER-INFRA-001.4: Project structure supports pytest discovery without extra arguments
Parent: ROVER-STORY-001. Source: `src/`, `tests/`.

##### SCENARIO 1: pytest discovers tests without extra configuration flags

**Scenario ID:** ROVER-INFRA-001.4-S1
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
| ROVER-STORY-001-S1 | ROVER-STORY-001 | Ch 5 §5.5 | 200 OK; ROVER#rover-1/STATE written with gridId, x=0, y=0, heading="N" |
| ROVER-STORY-001-S2 | ROVER-STORY-001 | Ch 5 §5.5 | 200 OK; ROVER#rover-1/STATE overwritten with x=1, y=1, heading="S" |
| ROVER-BE-001.1-S1 | ROVER-BE-001.1 | Ch 5 §5.3 | Handler extracts roverId, gridId, x, y, heading; calls Rover Repository |
| ROVER-BE-001.2-S1 | ROVER-BE-001.2 | Ch 5 §5.5 | PutItem with PK=ROVER#rover-1, SK=STATE, gridId, x=0, y=0, heading="N" |
| ROVER-BE-001.3-S1 | ROVER-BE-001.3 | Ch 8 §8.2 | 500 returned, ERROR logged, no stack trace in body |
| ROVER-INFRA-001.1-S1 | ROVER-INFRA-001.1 | `Dockerfile` | `docker build -t kata-tests .` exits code 0 |
| ROVER-INFRA-001.2-S1 | ROVER-INFRA-001.2 | `Dockerfile`, `scripts/hooks/docker-test.sh` | `docker run --rm kata-tests` runs pytest, exits code 0, zero failures |
| ROVER-INFRA-001.3-S1 | ROVER-INFRA-001.3 | `Dockerfile`, `requirements.txt` | `import pytest` exits code 0, no ModuleNotFoundError |
| ROVER-INFRA-001.4-S1 | ROVER-INFRA-001.4 | `src/`, `tests/` | pytest collects ≥ 1 test, no collection error, exits code 0 |
