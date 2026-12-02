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

#### GRID-INFRA-001.1: Dockerfile builds successfully on python:3.12-slim
Parent: GRID-STORY-001. Source: `Dockerfile`.

##### SCENARIO 1: Docker build exits with code 0

**Scenario ID:** GRID-INFRA-001.1-S1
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

#### GRID-INFRA-001.2: Test suite runs inside the container and exits with code 0
Parent: GRID-STORY-001. Source: `Dockerfile`, `scripts/hooks/docker-test.sh`.

##### SCENARIO 1: pytest passes inside the container

**Scenario ID:** GRID-INFRA-001.2-S1
**Source:** `Dockerfile`, `scripts/hooks/docker-test.sh`

**GIVEN**
* The image `kata-tests` has been built successfully (GRID-INFRA-001.1-S1 passes)

**WHEN**
* `docker run --rm kata-tests` is executed

**THEN**
* pytest runs inside the container
* The container exits with code `0`
* The pytest output reports zero failures and zero errors

---

#### GRID-INFRA-001.3: Dependencies from requirements.txt are installed with pip --no-cache-dir and pytest is importable
Parent: GRID-STORY-001. Source: `Dockerfile`, `requirements.txt`.

##### SCENARIO 1: pytest is importable after the build

**Scenario ID:** GRID-INFRA-001.3-S1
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

#### GRID-INFRA-001.4: Project structure supports pytest discovery without extra arguments
Parent: GRID-STORY-001. Source: `src/`, `tests/`.

##### SCENARIO 1: pytest discovers tests without extra configuration flags

**Scenario ID:** GRID-INFRA-001.4-S1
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
| GRID-STORY-001-S1 | GRID-STORY-001 | Ch 5 §5.5 | 200 OK; CONFIG and OBSTACLE#2#3 items written to DynamoDB |
| GRID-STORY-001-S2 | GRID-STORY-001 | Ch 5 §5.5 | 200 OK; CONFIG item written; no OBSTACLE items |
| GRID-STORY-001-S3 | GRID-STORY-001 | Ch 3 §3.3, Ch 5 §5.5, Ch 7 §7.4 | 200 OK; CONFIG updated to width=8/height=8; OBSTACLE#1#1 upserted; old obstacles not asserted removed |
| GRID-BE-001.1-S1 | GRID-BE-001.1 | Ch 5 §5.4 | Handler extracts gridId, width, height, obstacles; calls Grid Repository |
| GRID-BE-001.2-S1 | GRID-BE-001.2 | Ch 5 §5.5 | PutItem with PK=GRID#grid-1, SK=CONFIG, width=5, height=5 |
| GRID-BE-001.3-S1 | GRID-BE-001.3 | Ch 5 §5.5 | PutItem with PK=GRID#grid-1, SK=OBSTACLE#2#3, x=2, y=3 |
| GRID-BE-001.3-S2 | GRID-BE-001.3 | Ch 5 §5.5 | Two PutItem calls for OBSTACLE#1#1 and OBSTACLE#3#4 |
| GRID-BE-001.4-S1 | GRID-BE-001.4 | Ch 8 §8.2 | 500 returned, ERROR logged, no stack trace in body |
| GRID-INFRA-001.1-S1 | GRID-INFRA-001.1 | `Dockerfile` | `docker build -t kata-tests .` exits code 0 |
| GRID-INFRA-001.2-S1 | GRID-INFRA-001.2 | `Dockerfile`, `scripts/hooks/docker-test.sh` | `docker run --rm kata-tests` runs pytest, exits code 0, zero failures |
| GRID-INFRA-001.3-S1 | GRID-INFRA-001.3 | `Dockerfile`, `requirements.txt` | `import pytest` exits code 0, no ModuleNotFoundError |
| GRID-INFRA-001.4-S1 | GRID-INFRA-001.4 | `src/`, `tests/` | pytest collects ≥ 1 test, no collection error, exits code 0 |
