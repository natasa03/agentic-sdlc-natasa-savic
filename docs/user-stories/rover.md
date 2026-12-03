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

---

## ROVER-STORY-002: Execute a command string on a rover's stored state and persist the new state

**AS A** mission operator
**I WANT** the rover to execute a string of `L`, `R`, and `M` commands against its stored state via the Rover Lambda
**SO THAT** the rover's position and heading are updated correctly and the final state is persisted ready for the next command

*Requirements: R-01. Architecture: Chapter 5 §5.3, Chapter 6 §6.1, Chapter 8 §8.2, Chapter 8 §8.6.*

---

### Assumptions

6. **Invoke payload keys** — The architecture (Chapter 5 §5.2, Chapter 6 §6.1) does not name the JSON fields in the Lambda invoke payload. Assumed: `{ "roverId": "<string>", "commands": ["L"|"R"|"M", ...] }`.
7. **Heading rotation table** — The architecture states that `L` and `R` compute the new heading directly (Chapter 6 §6.1) but does not list the full table. Assumed: `L` rotates counter-clockwise (`N→W→S→E→N`) and `R` rotates clockwise (`N→E→S→W→N`).
8. **Move delta table** — The architecture states that `M` computes the next position (Chapter 6 §6.1) but does not define the deltas. Following Assumption 1 (origin bottom-left, x east, y north): `N → y+1`, `E → x+1`, `S → y−1`, `W → x−1`.
9. **`get_rover` returns item or `None`** — Chapter 5 §5.3 assigns the read responsibility to the Rover Repository but does not define the method signature or the missing-item signal. Assumed: `get_rover(rover_id, table)` returns the stored attribute dict when found and `None` when the item is absent. No new exception class is introduced.
10. **`status: "OK"` added by the Rover Handler** — The architecture defines the success response shape (Chapter 8 §8.2) but does not say which component appends `status`. Assumed: the Rover Handler adds `"status": "OK"` to the Movement Service result before returning.
11. **Boundary and obstacle checks out of scope** — This story covers only the Movement Service's turn and move logic. Grid Lambda is not called in this story; boundary stops and obstacle stops are covered by GRID-STORY-002 and GRID-STORY-003.
12. **`check_move` and `publish` are optional keyword arguments** — `apply_commands` accepts `check_move=None` and `execute` accepts `publish=None`. When `None`, no grid check is performed and no event is published. This keeps all existing calls without those arguments unchanged.

---

### SCENARIO 1: Turn left — heading changes without position change

**Scenario ID:** ROVER-STORY-002-S1
**Architecture:** Chapter 5 §5.3, Chapter 6 §6.1

**GIVEN**
* Rover `rover-1` exists in the table at `x=2`, `y=3`, `heading="N"` on `grid-1`
* The invoke payload is `{ "roverId": "rover-1", "commands": ["L"] }`

**WHEN**
* The Rover Lambda executes the command sequence

**THEN**
* The returned payload is `{ "x": 2, "y": 3, "heading": "W", "status": "OK" }`
* The table item `PK=ROVER#rover-1, SK=STATE` has `x=2`, `y=3`, `heading="W"`

---

### SCENARIO 2: Turn right — heading changes without position change

**Scenario ID:** ROVER-STORY-002-S2
**Architecture:** Chapter 5 §5.3, Chapter 6 §6.1

**GIVEN**
* Rover `rover-1` exists in the table at `x=2`, `y=3`, `heading="N"` on `grid-1`
* The invoke payload is `{ "roverId": "rover-1", "commands": ["R"] }`

**WHEN**
* The Rover Lambda executes the command sequence

**THEN**
* The returned payload is `{ "x": 2, "y": 3, "heading": "E", "status": "OK" }`
* The table item `PK=ROVER#rover-1, SK=STATE` has `x=2`, `y=3`, `heading="E"`

---

### SCENARIO 3: Move forward one cell northward

**Scenario ID:** ROVER-STORY-002-S3
**Architecture:** Chapter 5 §5.3, Chapter 6 §6.1

**GIVEN**
* Rover `rover-1` exists in the table at `x=0`, `y=0`, `heading="N"` on `grid-1`
* The invoke payload is `{ "roverId": "rover-1", "commands": ["M"] }`

**WHEN**
* The Rover Lambda executes the command sequence

**THEN**
* The returned payload is `{ "x": 0, "y": 1, "heading": "N", "status": "OK" }`
* The table item `PK=ROVER#rover-1, SK=STATE` has `x=0`, `y=1`, `heading="N"`

---

### SCENARIO 4: Multi-command sequence MMRM from (0,0) N reaches (1,2) E

**Scenario ID:** ROVER-STORY-002-S4
**Architecture:** Chapter 6 §6.1, Chapter 8 §8.2

**GIVEN**
* Rover `rover-1` exists in the table at `x=0`, `y=0`, `heading="N"` on `grid-1`
* The invoke payload is `{ "roverId": "rover-1", "commands": ["M", "M", "R", "M"] }`

**WHEN**
* The Rover Lambda executes the command sequence

**THEN**
* The returned payload is `{ "x": 1, "y": 2, "heading": "E", "status": "OK" }`
* The table item `PK=ROVER#rover-1, SK=STATE` has `x=1`, `y=2`, `heading="E"`

---

### SCENARIO 5: Rover not found — error payload returned and no write occurs

**Scenario ID:** ROVER-STORY-002-S5
**Architecture:** Chapter 8 §8.2, Chapter 8 §8.6

**GIVEN**
* No item with `PK=ROVER#rover-99, SK=STATE` exists in the table
* The invoke payload is `{ "roverId": "rover-99", "commands": ["M"] }`

**WHEN**
* The Rover Lambda executes the command sequence

**THEN**
* The returned payload is `{ "error": "Rover rover-99 not found" }`
* No item with `PK=ROVER#rover-99` exists in the table after the call

---

### SCENARIO 6: Move west and south after turns — LMLM from (2,2) N reaches (1,1) S

**Scenario ID:** ROVER-STORY-002-S6
**Architecture:** Chapter 5 §5.3, Chapter 6 §6.1

**GIVEN**
* Rover `rover-1` exists in the table at `x=2`, `y=2`, `heading="N"` on `grid-1`
* The invoke payload is `{ "roverId": "rover-1", "commands": ["L", "M", "L", "M"] }`

**WHEN**
* The Rover Lambda executes the command sequence

**THEN**
* The returned payload is `{ "x": 1, "y": 1, "heading": "S", "status": "OK" }`
* The table item `PK=ROVER#rover-1, SK=STATE` has `x=1`, `y=1`, `heading="S"`

---

### FE sub-stories

FE sub-stories: not applicable — API-only service (Architecture: Chapter 3 §3.3, Chapter 5 §5.1). The architecture defines no user interface; the only external actor is the Mission Operator calling a REST API directly.

---

### BE sub-stories

#### ROVER-BE-002.1: Rover Handler routes the execute-commands invoke payload to the Movement Service
Parent: ROVER-STORY-002. Architecture: Chapter 5 §5.3, Chapter 8 §8.2.

##### SCENARIO 1: Well-formed payload is routed and success result gets status "OK"

**Scenario ID:** ROVER-BE-002.1-S1
**Architecture:** Chapter 5 §5.3

**GIVEN**
* The invoke payload is `{ "roverId": "rover-1", "commands": ["M", "M"] }`
* `get_rover("rover-1", table)` returns `{ "gridId": "grid-1", "x": 0, "y": 0, "heading": "N" }`
* The Movement Service returns `{ "x": 0, "y": 2, "heading": "N" }`

**WHEN**
* The Rover Handler processes the payload

**THEN**
* The handler calls the Movement Service with the stored state `{ "x": 0, "y": 0, "heading": "N" }` and `commands=["M", "M"]`
* The handler calls `save_rover("rover-1", "grid-1", x=0, y=2, heading="N")`
* The returned dict is `{ "x": 0, "y": 2, "heading": "N", "status": "OK" }`

##### SCENARIO 2: Rover not found — handler returns error payload

**Scenario ID:** ROVER-BE-002.1-S2
**Architecture:** Chapter 8 §8.2, Chapter 8 §8.6

**GIVEN**
* The invoke payload is `{ "roverId": "rover-99", "commands": ["M"] }`
* `get_rover("rover-99", table)` returns `None`

**WHEN**
* The Rover Handler processes the payload

**THEN**
* The returned dict is `{ "error": "Rover rover-99 not found" }`
* No `put_item` call is made on the table

---

#### ROVER-BE-002.2: Movement Service applies L and R commands as pure heading rotations
Parent: ROVER-STORY-002. Architecture: Chapter 5 §5.3, Chapter 6 §6.1.

##### SCENARIO 1: Turn left cycles N→W→S→E→N

**Scenario ID:** ROVER-BE-002.2-S1
**Architecture:** Chapter 6 §6.1

**GIVEN**
* The rotation table for `L` is: `N→W`, `W→S`, `S→E`, `E→N`
* Current state is `x=0`, `y=0`, `heading="N"`

**WHEN**
* The Movement Service applies `["L", "L", "L", "L"]`

**THEN**
* After the first `L`: `heading="W"`, `x=0`, `y=0`
* After the second `L`: `heading="S"`, `x=0`, `y=0`
* After the third `L`: `heading="E"`, `x=0`, `y=0`
* After the fourth `L`: `heading="N"`, `x=0`, `y=0`

##### SCENARIO 2: Turn right cycles N→E→S→W→N

**Scenario ID:** ROVER-BE-002.2-S2
**Architecture:** Chapter 6 §6.1

**GIVEN**
* The rotation table for `R` is: `N→E`, `E→S`, `S→W`, `W→N`
* Current state is `x=0`, `y=0`, `heading="N"`

**WHEN**
* The Movement Service applies `["R", "R", "R", "R"]`

**THEN**
* After the first `R`: `heading="E"`, `x=0`, `y=0`
* After the second `R`: `heading="S"`, `x=0`, `y=0`
* After the third `R`: `heading="W"`, `x=0`, `y=0`
* After the fourth `R`: `heading="N"`, `x=0`, `y=0`

---

#### ROVER-BE-002.3: Movement Service applies M command with correct delta per heading
Parent: ROVER-STORY-002. Architecture: Chapter 5 §5.3, Chapter 6 §6.1.

##### SCENARIO 1: Move forward increments the correct axis for each heading

**Scenario ID:** ROVER-BE-002.3-S1
**Architecture:** Chapter 6 §6.1

**GIVEN**
* The move delta table is: `N → y+1`, `E → x+1`, `S → y−1`, `W → x−1`
* Starting state is `x=2`, `y=2`

**WHEN**
* The Movement Service applies a single `["M"]` for each of the four headings in turn: `"N"`, `"E"`, `"S"`, `"W"`

**THEN**
* From `heading="N"`: result is `x=2`, `y=3`
* From `heading="E"`: result is `x=3`, `y=2`
* From `heading="S"`: result is `x=2`, `y=1`
* From `heading="W"`: result is `x=1`, `y=2`

---

#### ROVER-BE-002.4: Rover Repository reads the STATE item by rover ID
Parent: ROVER-STORY-002. Architecture: Chapter 5 §5.3, Chapter 5 §5.5.

##### SCENARIO 1: Existing rover STATE item is returned as an attribute dict

**Scenario ID:** ROVER-BE-002.4-S1
**Architecture:** Chapter 5 §5.5

**GIVEN**
* The table contains item `PK=ROVER#rover-1, SK=STATE` with `gridId="grid-1"`, `x=0`, `y=0`, `heading="N"`

**WHEN**
* `get_rover("rover-1", table)` is called

**THEN**
* The return value is `{ "PK": "ROVER#rover-1", "SK": "STATE", "gridId": "grid-1", "x": 0, "y": 0, "heading": "N" }`

##### SCENARIO 2: Missing rover returns None

**Scenario ID:** ROVER-BE-002.4-S2
**Architecture:** Chapter 5 §5.5, Chapter 8 §8.6

**GIVEN**
* No item with `PK=ROVER#rover-99, SK=STATE` exists in the table

**WHEN**
* `get_rover("rover-99", table)` is called

**THEN**
* The return value is `None`
* No exception is raised

---

### INFRA sub-stories

#### ROVER-INFRA-002.1: Dockerfile builds successfully on python:3.12-slim
Parent: ROVER-STORY-002. Source: `Dockerfile`.

##### SCENARIO 1: Docker build exits with code 0

**Scenario ID:** ROVER-INFRA-002.1-S1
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

#### ROVER-INFRA-002.2: Test suite runs inside the container and exits with code 0
Parent: ROVER-STORY-002. Source: `Dockerfile`, `scripts/hooks/docker-test.sh`.

##### SCENARIO 1: pytest passes inside the container

**Scenario ID:** ROVER-INFRA-002.2-S1
**Source:** `Dockerfile`, `scripts/hooks/docker-test.sh`

**GIVEN**
* The image `kata-tests` has been built successfully (ROVER-INFRA-002.1-S1 passes)

**WHEN**
* `docker run --rm kata-tests` is executed

**THEN**
* pytest runs inside the container
* The container exits with code `0`
* The pytest output reports zero failures and zero errors

---

#### ROVER-INFRA-002.3: Dependencies from requirements.txt are installed with pip --no-cache-dir and pytest is importable
Parent: ROVER-STORY-002. Source: `Dockerfile`, `requirements.txt`.

##### SCENARIO 1: pytest is importable after the build

**Scenario ID:** ROVER-INFRA-002.3-S1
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

#### ROVER-INFRA-002.4: Project structure supports pytest discovery without extra arguments
Parent: ROVER-STORY-002. Source: `src/`, `tests/`.

##### SCENARIO 1: pytest discovers tests without extra configuration flags

**Scenario ID:** ROVER-INFRA-002.4-S1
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
| ROVER-STORY-002-S1 | ROVER-STORY-002 | Ch 5 §5.3, Ch 6 §6.1 | Payload `{x:2,y:3,heading:"W",status:"OK"}`; STATE updated heading="W" |
| ROVER-STORY-002-S2 | ROVER-STORY-002 | Ch 5 §5.3, Ch 6 §6.1 | Payload `{x:2,y:3,heading:"E",status:"OK"}`; STATE updated heading="E" |
| ROVER-STORY-002-S3 | ROVER-STORY-002 | Ch 5 §5.3, Ch 6 §6.1 | Payload `{x:0,y:1,heading:"N",status:"OK"}`; STATE updated y=1 |
| ROVER-STORY-002-S4 | ROVER-STORY-002 | Ch 6 §6.1, Ch 8 §8.2 | Payload `{x:1,y:2,heading:"E",status:"OK"}`; STATE updated x=1,y=2,heading="E" |
| ROVER-STORY-002-S5 | ROVER-STORY-002 | Ch 8 §8.2, Ch 8 §8.6 | Payload `{"error":"Rover rover-99 not found"}`; no ROVER#rover-99 item written |
| ROVER-STORY-002-S6 | ROVER-STORY-002 | Ch 5 §5.3, Ch 6 §6.1 | Payload `{x:1,y:1,heading:"S",status:"OK"}`; STATE updated x=1,y=1,heading="S" |
| ROVER-BE-002.1-S1 | ROVER-BE-002.1 | Ch 5 §5.3 | Handler calls Movement Service with stored state and commands; calls save_rover with gridId; returns dict with status="OK" |
| ROVER-BE-002.1-S2 | ROVER-BE-002.1 | Ch 8 §8.2, Ch 8 §8.6 | Returns `{"error":"Rover rover-99 not found"}`; no put_item called |
| ROVER-BE-002.2-S1 | ROVER-BE-002.2 | Ch 6 §6.1 | Four L commands cycle heading N→W→S→E→N; x,y unchanged |
| ROVER-BE-002.2-S2 | ROVER-BE-002.2 | Ch 6 §6.1 | Four R commands cycle heading N→E→S→W→N; x,y unchanged |
| ROVER-BE-002.3-S1 | ROVER-BE-002.3 | Ch 6 §6.1 | M from N/E/S/W yields y+1/x+1/y−1/x−1 respectively |
| ROVER-BE-002.4-S1 | ROVER-BE-002.4 | Ch 5 §5.5 | Returns full attribute dict for existing rover |
| ROVER-BE-002.4-S2 | ROVER-BE-002.4 | Ch 5 §5.5, Ch 8 §8.6 | Returns None for missing rover; no exception raised |
| ROVER-INFRA-002.1-S1 | ROVER-INFRA-002.1 | `Dockerfile` | `docker build -t kata-tests .` exits code 0 |
| ROVER-INFRA-002.2-S1 | ROVER-INFRA-002.2 | `Dockerfile`, `scripts/hooks/docker-test.sh` | `docker run --rm kata-tests` runs pytest, exits code 0, zero failures |
| ROVER-INFRA-002.3-S1 | ROVER-INFRA-002.3 | `Dockerfile`, `requirements.txt` | `import pytest` exits code 0, no ModuleNotFoundError |
| ROVER-INFRA-002.4-S1 | ROVER-INFRA-002.4 | `src/`, `tests/` | pytest collects ≥ 1 test, no collection error, exits code 0 |

---

## ROVER-STORY-003: RoverMoved event published after a successful command sequence

**AS A** mission operator
**I WANT** a `RoverMoved` event to be published after every fully successful command sequence, and an `ObstacleDetected` event when the rover is blocked by an obstacle
**SO THAT** downstream consumers are notified of rover activity without the HTTP response being affected by a publish failure

*Requirements: R-06. Architecture: Chapter 4 §4.3 step 6, Chapter 5 §5.3, Chapter 6 §6.1–6.2, ADR-005.*

---

### SCENARIO 1: Fully successful sequence — RoverMoved event published

**Scenario ID:** ROVER-STORY-003-S1
**Architecture:** Chapter 6 §6.1, ADR-005

**GIVEN**
* Rover `rover-1` exists at `x=0`, `y=0`, `heading="N"` on `grid-1`
* Grid `grid-1` is `5×5` with no obstacles
* All moves are allowed by the injected `check_move`
* The invoke payload is `{ "roverId": "rover-1", "commands": ["M", "M"] }`
* `publish` is an injected recording callable

**WHEN**
* The Rover Lambda executes the command sequence

**THEN**
* The returned payload is `{ "x": 0, "y": 2, "heading": "N", "status": "OK" }`
* `publish` is called once with `{ "event": "RoverMoved", "roverId": "rover-1", "x": 0, "y": 2, "heading": "N" }`

---

### SCENARIO 2: Rover blocked by obstacle — ObstacleDetected event published

**Scenario ID:** ROVER-STORY-003-S2
**Architecture:** Chapter 6 §6.2, ADR-005

**GIVEN**
* Rover `rover-1` exists at `x=0`, `y=0`, `heading="N"` on `grid-1`
* Grid `grid-1` has obstacle at `(0, 1)`
* `check_move` returns `{ "allowed": False, "reason": "obstacle" }` for `(0, 1)`
* The invoke payload is `{ "roverId": "rover-1", "commands": ["M"] }`
* `publish` is an injected recording callable

**WHEN**
* The Rover Lambda executes the command sequence

**THEN**
* The returned payload is `{ "x": 0, "y": 0, "heading": "N", "status": "BLOCKED", "reason": "obstacle" }`
* `publish` is called once with `{ "event": "ObstacleDetected", "roverId": "rover-1", "x": 0, "y": 0, "heading": "N", "blockedAt": { "x": 0, "y": 1 } }`

---

### SCENARIO 3: Publish failure swallowed — response unchanged

**Scenario ID:** ROVER-STORY-003-S3
**Architecture:** ADR-005, Chapter 4 §4.3 step 6

**GIVEN**
* Rover `rover-1` exists at `x=0`, `y=0`, `heading="N"` on `grid-1`
* All moves are allowed by the injected `check_move`
* The invoke payload is `{ "roverId": "rover-1", "commands": ["M"] }`
* `publish` is an injected callable that raises an exception

**WHEN**
* The Rover Lambda executes the command sequence

**THEN**
* The exception from `publish` is not re-raised
* The returned payload is `{ "x": 0, "y": 1, "heading": "N", "status": "OK" }`

---

### FE sub-stories

FE sub-stories: not applicable — API-only service (Architecture: Chapter 3 §3.3, Chapter 5 §5.1). The architecture defines no user interface; the only external actor is the Mission Operator calling a REST API directly.

---

### BE sub-stories

#### ROVER-BE-003.1: Event Publisher calls publish with the RoverMoved payload on a full success run
Parent: ROVER-STORY-003. Architecture: Chapter 5 §5.3, Chapter 6 §6.1, ADR-005.

##### SCENARIO 1: publish called with correct RoverMoved payload

**Scenario ID:** ROVER-BE-003.1-S1
**Architecture:** Chapter 5 §5.3, ADR-005

**GIVEN**
* `execute` returns a result with `status="OK"`, `x=0`, `y=2`, `heading="N"`, `roverId="rover-1"`
* `publish` is a recording callable

**WHEN**
* The Event Publisher runs after a successful sequence

**THEN**
* `publish` is called with `{ "event": "RoverMoved", "roverId": "rover-1", "x": 0, "y": 2, "heading": "N" }`

---

#### ROVER-BE-003.2: Event Publisher calls publish with the ObstacleDetected payload on an obstacle block; no publish on a boundary block
Parent: ROVER-STORY-003. Architecture: Chapter 5 §5.3, Chapter 6 §6.2, ADR-005.

##### SCENARIO 1: Obstacle block triggers ObstacleDetected with nested blockedAt

**Scenario ID:** ROVER-BE-003.2-S1
**Architecture:** Chapter 6 §6.2, ADR-005

**GIVEN**
* The movement result has `status="BLOCKED"`, `reason="obstacle"`, `x=0`, `y=0`, `heading="N"`
* The blocked position (attempted move target) is `x=0`, `y=1`
* `publish` is a recording callable

**WHEN**
* The Event Publisher runs

**THEN**
* `publish` is called with `{ "event": "ObstacleDetected", "roverId": "rover-1", "x": 0, "y": 0, "heading": "N", "blockedAt": { "x": 0, "y": 1 } }`

##### SCENARIO 2: Boundary block does not trigger any publish

**Scenario ID:** ROVER-BE-003.2-S2
**Architecture:** Chapter 6 §6.2, ADR-005

**GIVEN**
* The movement result has `status="BLOCKED"`, `reason="boundary"`
* `publish` is a recording callable

**WHEN**
* The Event Publisher runs

**THEN**
* `publish` is never called

---

#### ROVER-BE-003.3: Event Publisher swallows a publish exception and does not affect the return value
Parent: ROVER-STORY-003. Architecture: ADR-005, Chapter 4 §4.3 step 6.

##### SCENARIO 1: publish exception caught and swallowed

**Scenario ID:** ROVER-BE-003.3-S1
**Architecture:** ADR-005

**GIVEN**
* The movement result has `status="OK"`, `x=0`, `y=1`, `heading="N"`
* `publish` raises `RuntimeError("EventBridge unavailable")`

**WHEN**
* The Event Publisher runs

**THEN**
* No exception propagates from the Event Publisher
* The movement result `{ "x": 0, "y": 1, "heading": "N", "status": "OK" }` is returned unchanged

---

### INFRA sub-stories

#### ROVER-INFRA-003.1: Dockerfile builds successfully on python:3.12-slim
Parent: ROVER-STORY-003. Source: `Dockerfile`.

##### SCENARIO 1: Docker build exits with code 0

**Scenario ID:** ROVER-INFRA-003.1-S1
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

#### ROVER-INFRA-003.2: Test suite runs inside the container and exits with code 0
Parent: ROVER-STORY-003. Source: `Dockerfile`, `scripts/hooks/docker-test.sh`.

##### SCENARIO 1: pytest passes inside the container

**Scenario ID:** ROVER-INFRA-003.2-S1
**Source:** `Dockerfile`, `scripts/hooks/docker-test.sh`

**GIVEN**
* The image `kata-tests` has been built successfully (ROVER-INFRA-003.1-S1 passes)

**WHEN**
* `docker run --rm kata-tests` is executed

**THEN**
* pytest runs inside the container
* The container exits with code `0`
* The pytest output reports zero failures and zero errors

---

#### ROVER-INFRA-003.3: Dependencies from requirements.txt are installed with pip --no-cache-dir and pytest is importable
Parent: ROVER-STORY-003. Source: `Dockerfile`, `requirements.txt`.

##### SCENARIO 1: pytest is importable after the build

**Scenario ID:** ROVER-INFRA-003.3-S1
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

#### ROVER-INFRA-003.4: Project structure supports pytest discovery without extra arguments
Parent: ROVER-STORY-003. Source: `src/`, `tests/`.

##### SCENARIO 1: pytest discovers tests without extra configuration flags

**Scenario ID:** ROVER-INFRA-003.4-S1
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
| ROVER-STORY-003-S1 | ROVER-STORY-003 | Ch 6 §6.1, ADR-005 | Payload `{status:"OK"}`; publish called with RoverMoved payload |
| ROVER-STORY-003-S2 | ROVER-STORY-003 | Ch 6 §6.2, ADR-005 | Payload `{status:"BLOCKED",reason:"obstacle"}`; publish called with ObstacleDetected + blockedAt |
| ROVER-STORY-003-S3 | ROVER-STORY-003 | ADR-005, Ch 4 §4.3 | publish raises; exception swallowed; response `{status:"OK"}` unchanged |
| ROVER-BE-003.1-S1 | ROVER-BE-003.1 | Ch 5 §5.3, ADR-005 | publish called with `{event:"RoverMoved",roverId,x,y,heading}` |
| ROVER-BE-003.2-S1 | ROVER-BE-003.2 | Ch 6 §6.2, ADR-005 | publish called with `{event:"ObstacleDetected",…,blockedAt:{x,y}}` |
| ROVER-BE-003.2-S2 | ROVER-BE-003.2 | Ch 6 §6.2, ADR-005 | publish never called on boundary block |
| ROVER-BE-003.3-S1 | ROVER-BE-003.3 | ADR-005 | publish exception swallowed; result unchanged |
| ROVER-INFRA-003.1-S1 | ROVER-INFRA-003.1 | `Dockerfile` | `docker build -t kata-tests .` exits code 0 |
| ROVER-INFRA-003.2-S1 | ROVER-INFRA-003.2 | `Dockerfile`, `scripts/hooks/docker-test.sh` | `docker run --rm kata-tests` runs pytest, exits code 0, zero failures |
| ROVER-INFRA-003.3-S1 | ROVER-INFRA-003.3 | `Dockerfile`, `requirements.txt` | `import pytest` exits code 0, no ModuleNotFoundError |
| ROVER-INFRA-003.4-S1 | ROVER-INFRA-003.4 | `src/`, `tests/` | pytest collects ≥ 1 test, no collection error, exits code 0 |
