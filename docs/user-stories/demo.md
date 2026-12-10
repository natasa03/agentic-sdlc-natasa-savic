# Demo Domain — User Stories

**Architecture references:** Chapter 3 §3.3, Chapter 5 §5.2, Chapter 6 §6.1–6.3, Chapter 7 §7.1–7.2, Chapter 8 §8.2.

## Assumptions

1. **Local demo adapter, outside the AWS design.** This story is requested by the user and is not derived from the architecture. The AWS design in Chapter 7 (§7.1–7.2) stays the production reference; the deployment target for this story is the local Docker image (Chapter 7 §7.1 defines the deployment view, and the local Docker target for this kata replaces the AWS units for the demo only). Nothing in this story changes the AWS design.
2. **Interactive launch.** The session is started with `docker run -it --rm mars-rover python -m src.cli`, where the image is built from the unchanged `Dockerfile` with `docker build -t mars-rover .` (the same image is also built as `kata-tests` for the test suite, see the INFRA sub-stories). The `Dockerfile` default `CMD` (`sh -c "pytest -v && python -m src.demo"`) is unchanged; the CLI module is passed on the `docker run` command line.
3. **Grid rendering.** The grid is drawn one character per cell, cells separated by a single space, top row = highest `y`. Cell characters: `.` empty, `#` obstacle, rover `^` (N), `>` (E), `v` (S), `<` (W). These symbols are user-specified for the demo; the architecture does not define them.
4. **Setup defaults.** Pressing Enter (empty line) at a setup question uses the default: grid width 5, grid height 5, no obstacles, rover start `0,0,N`. These defaults are user-specified; the architecture does not define them.
5. **Obstacle input format.** Obstacles are entered at the question as `x,y` pairs separated by whitespace (for example `1,2 3,3`); an empty line means no obstacles. This format is an assumption; the architecture does not define it.
6. **Command execution.** The whole command string is validated first with `validate_commands` (Chapter 6 §6.3, R-07, error message `Invalid command '<char>' at position <n>`, 1-based). Only then is it sent one letter at a time through `post_commands` from `build_app`; each one-letter call returns the rover state after that step (Chapter 6 §6.1, R-01). Execution stops at the first `BLOCKED` result and reports the reason (`obstacle` or `boundary`, Chapter 6 §6.2, Chapter 8 §8.2, R-02/R-03).
7. **Authentication.** The local session builds the handlers with `build_app(table)` and no injected `verify_token`, so the JWT check (R-04, Chapter 8 §8.1, ADR-006) is not enforced in the demo. The presenter is the only user and runs locally; production still requires R-04.
8. **Testability.** `run_session(read=input, write=print)` in `src/cli.py` lets tests inject a list of input lines and capture all output; `src/grid_view.py` provides a pure render function. No existing module or test is changed.

---

## DEMO-STORY-001: Interactive ASCII-grid rover demo session

**AS A** presenter
**I WANT** to run an interactive terminal session where I choose the grid size, place obstacles and the rover, and type command strings
**SO THAT** I can show the rover's position and heading moving step by step on an ASCII grid

*Requirements: R-01, R-02, R-03, R-07 (reused; this story itself is not an architecture requirement). Architecture: Chapter 6 §6.1–6.3, Chapter 7 §7.1–7.2, Chapter 8 §8.2.*

---

### SCENARIO 1: Session starts from the Docker image, prints an intro, and exits cleanly on an empty line

**Scenario ID:** DEMO-STORY-001-S1
**Architecture:** Chapter 7 §7.1 (deployment view; local Docker target per Assumption 1)

**GIVEN**
* The image `mars-rover` is built from the unchanged `Dockerfile` (`docker build -t mars-rover .`)

**WHEN**
* `docker run -it --rm mars-rover python -m src.cli` is started and an empty line is entered at the first command prompt

**THEN**
* The session prints an intro line before the first question
* The process exits with code `0`
* No stack trace is printed

---

### SCENARIO 2: Setup uses the chosen grid, obstacles and rover start; empty answers use the defaults

**Scenario ID:** DEMO-STORY-001-S2
**Architecture:** Chapter 6 §6.1 (grid and rover state before command execution)

**GIVEN**
* The session is running (`run_session(read=..., write=...)` with injected input)

**WHEN**
* The presenter answers width `5`, height `5`, obstacles `1,2`, rover start `0,0,N` (all non-empty answers), or presses Enter at every question

**THEN**
* With answers given, the first drawn grid shows the obstacle at `1,2` (a `#` in the row whose y covers `2`) and the rover `^` at `0,0`
* With all answers empty, the drawn grid is 5 columns by 5 rows, contains no `#`, and shows `^` at `0,0`
* The `put_grid` and `put_rover` handlers from `build_app` were each called exactly once with the resulting values

---

### SCENARIO 3: Invalid setup input is reported and the question is asked again

**Scenario ID:** DEMO-STORY-001-S3
**Architecture:** Chapter 8 §8.2 (error handling: short, descriptive message)

**GIVEN**
* The session is at a setup question

**WHEN**
* The presenter enters, in turn: a width that is not a number (`abc`); an obstacle outside the grid (`9,9` on a 5x5 grid); a rover start on an obstacle; a heading outside `N/E/S/W` (`X`)

**THEN**
* Each invalid answer prints a short message naming the problem
* The same question is asked again immediately after the message
* The session does not crash and does not advance to the next question until a valid answer is given

---

### SCENARIO 4: The grid is drawn with one character per cell, top row = highest y

**Scenario ID:** DEMO-STORY-001-S4
**Architecture:** Chapter 6 §6.1 (rover position and heading state)

**GIVEN**
* A 5x5 grid with an obstacle at `1,2` and the rover at `0,0` heading `N`

**WHEN**
* The session draws the grid

**THEN**
* The output is 5 lines of 5 cell characters separated by single spaces
* The top line represents `y=4` and the bottom line `y=0`
* Empty cells are `.`, the obstacle cell is `#`, and the rover cell at `x=0, y=0` is `^`
* With the same grid and the rover heading `E`, `S`, `W` at `0,0`, the rover cell renders as `>`, `v`, `<` respectively

---

### SCENARIO 5: A command string is executed one letter at a time, grid printed after each step, stopping with the reason when blocked

**Scenario ID:** DEMO-STORY-001-S5
**Architecture:** Chapter 6 §6.1 (happy path), Chapter 6 §6.2 (obstacle and boundary), Chapter 8 §8.2 (`BLOCKED` body)

**GIVEN**
* A 5x5 grid, no obstacles, rover at `0,0,N`
* The command string `MMRM` is entered

**WHEN**
* The session executes the string

**THEN**
* The grid is printed once per executed letter (four prints), showing the rover at `(0,1)`, `(0,2)`, `(0,2)` heading `E`, then `(1,2)` heading `E`
* Each step grid is preceded by one blank line, so consecutive grids are visually separated
* Each letter was sent to `post_commands` as a one-letter command string; the final state is `x=1, y=2, heading="E", status "OK"`
* When a grid with an obstacle at `0,2` is given and `MMM` is entered, execution stops after the second `M` with the reason `obstacle`, the rover stays at `0,1`, and the third `M` is never sent
* When the rover is at `0,4` heading `N` and `MM` is entered, execution stops after the first `M` with the reason `boundary`, and the rover stays at `0,4`

---

### SCENARIO 6: An invalid command character is reported with its position; the rover does not move and the session continues

**Scenario ID:** DEMO-STORY-001-S6
**Architecture:** Chapter 6 §6.3 (validation failure before any move), Chapter 8 §8.2 (400 error body)

**GIVEN**
* A 5x5 grid, rover at `0,0,N`
* The command string `MXM` is entered

**WHEN**
* The session validates the string before executing it

**THEN**
* The output contains `Invalid command 'X' at position 2` (1-based position)
* `post_commands` is never called, so the rover stays at `0,0,N` and no grid step is printed for this string
* The session returns to the command prompt and processes the next input line

---

### INFRA sub-stories

#### DEMO-INFRA-001.1: Dockerfile builds successfully on python:3.12-slim
Parent: DEMO-STORY-001. Source: `Dockerfile`.

##### SCENARIO 1: Docker build exits with code 0

**Scenario ID:** DEMO-INFRA-001.1-S1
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

#### DEMO-INFRA-001.2: Test suite runs inside the container and exits with code 0
Parent: DEMO-STORY-001. Source: `Dockerfile`, `scripts/hooks/docker-test.sh`.

##### SCENARIO 1: pytest passes inside the container

**Scenario ID:** DEMO-INFRA-001.2-S1
**Source:** `Dockerfile`, `scripts/hooks/docker-test.sh`

**GIVEN**
* The image `kata-tests` has been built successfully (DEMO-INFRA-001.1-S1 passes)

**WHEN**
* `docker run --rm kata-tests` is executed

**THEN**
* pytest runs inside the container
* The container exits with code `0`
* The pytest output reports zero failures and zero errors

---

#### DEMO-INFRA-001.3: Dependencies from requirements.txt are installed with pip --no-cache-dir and pytest is importable
Parent: DEMO-STORY-001. Source: `Dockerfile`, `requirements.txt`.

##### SCENARIO 1: pytest is importable after the build

**Scenario ID:** DEMO-INFRA-001.3-S1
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

#### DEMO-INFRA-001.4: Project structure supports pytest discovery without extra arguments
Parent: DEMO-STORY-001. Source: `src/`, `tests/`.

##### SCENARIO 1: pytest discovers tests without extra configuration flags

**Scenario ID:** DEMO-INFRA-001.4-S1
**Source:** `src/`, `tests/`

**GIVEN**
* Implementation modules live under `src/` (including the new `src/cli.py` and `src/grid_view.py`)
* Test files matching `test_*.py` live under `tests/`
* No `-p`, `--rootdir`, or other discovery flags are passed

**WHEN**
* `docker run --rm kata-tests` runs pytest with no extra arguments

**THEN**
* pytest collects at least one test item
* No "no tests ran" or "collection error" appears in the output
* The process exits with code `0`

---

### BE sub-stories

#### DEMO-BE-001.1: Pure ASCII grid rendering in src/grid_view.py
Parent: DEMO-STORY-001. Architecture: Chapter 6 §6.1 (rover position/heading state), Chapter 5 §5.2 (grid state: dimensions and obstacles).

##### SCENARIO 1: 5x5 grid with obstacle and rover renders cell by cell, top row = highest y

**Scenario ID:** DEMO-BE-001.1-S1
**Architecture:** Chapter 6 §6.1, Chapter 5 §5.2

**GIVEN**
* A grid with width 5, height 5, obstacles `[(1, 2)]`
* The rover at `x=0`, `y=0`, heading `"N"`

**WHEN**
* `render(grid_width=5, grid_height=5, obstacles=[(1, 2)], x=0, y=0, heading="N")` is called

**THEN**
* The result is a string of 5 lines joined by newlines
* Each line has 5 cell characters separated by single spaces
* Line 1 (index 0) is row `y=4` and line 5 is row `y=0`
* The `#` is at column `x=1` of the line for `y=2`
* The `^` is at column `x=0` of the line for `y=0`
* Every other cell is `.`

---

##### SCENARIO 2: Rover heading characters for E, S and W

**Scenario ID:** DEMO-BE-001.1-S2
**Architecture:** Chapter 6 §6.1

**GIVEN**
* A 1x1 grid (width 1, height 1), no obstacles, rover at `0,0`

**WHEN**
* `render(...)` is called with `heading="E"`, then `"S"`, then `"W"`

**THEN**
* The heading `"E"` call returns a string containing `>` and no `^`
* The heading `"S"` call returns a string containing `v`
* The heading `"W"` call returns a string containing `<`

---

#### DEMO-BE-001.2: Step-by-step command runner over post_commands
Parent: DEMO-STORY-001. Architecture: Chapter 6 §6.1, Chapter 6 §6.2, Chapter 6 §6.3, Chapter 8 §8.2.

##### SCENARIO 1: One-letter post per command, grid state after each step

**Scenario ID:** DEMO-BE-001.2-S1
**Architecture:** Chapter 6 §6.1

**GIVEN**
* A 5x5 grid and rover `0,0,N` created through the `build_app` handlers
* The command string `MMRM`

**WHEN**
* The runner validates the string with `validate_commands` and then sends each letter as its own one-letter command to `post_commands`

**THEN**
* `validate_commands` is called once with `"MMRM"` and does not raise
* `post_commands` is called 4 times, with one-letter strings `"M"`, `"M"`, `"R"`, `"M"` in that order
* The 4th call's response body parses to `{ "x": 1, "y": 2, "heading": "E", "status": "OK" }`
* The runner returns a list of 4 states: `(0,1,N)`, `(0,2,N)`, `(0,2,E)`, `(1,2,E)`

---

##### SCENARIO 2: Run stops at the first BLOCKED with reason obstacle

**Scenario ID:** DEMO-BE-001.2-S2
**Architecture:** Chapter 6 §6.2, Chapter 8 §8.2

**GIVEN**
* A 5x5 grid with an obstacle at `0,2`, rover `0,0,N`
* The command string `MMM`

**WHEN**
* The runner executes the string one letter at a time

**THEN**
* `post_commands` is called exactly 2 times (`"M"`, `"M"`)
* The 2nd call's body is `{ "x": 0, "y": 1, "heading": "N", "status": "BLOCKED", "reason": "obstacle" }`
* The runner returns 2 states and a stop reason `obstacle`; the 3rd `M` is never sent

---

##### SCENARIO 3: Run stops at the boundary with reason boundary

**Scenario ID:** DEMO-BE-001.2-S3
**Architecture:** Chapter 6 §6.2 (boundary note), Chapter 8 §8.2

**GIVEN**
* A 5x5 grid, rover at `0,4` heading `N`
* The command string `MM`

**WHEN**
* The runner executes the string

**THEN**
* `post_commands` is called exactly 1 time, with `"M"`
* The call's body is `{ "x": 0, "y": 4, "heading": "N", "status": "BLOCKED", "reason": "boundary" }`
* The runner returns 1 state, the stop reason `boundary`, and the second `M` is never sent

---

##### SCENARIO 4: Invalid character rejected before any post

**Scenario ID:** DEMO-BE-001.2-S4
**Architecture:** Chapter 6 §6.3, Chapter 8 §8.2

**GIVEN**
* A 5x5 grid, rover `0,0,N`
* The command string `MXM`

**WHEN**
* The runner validates the string with `validate_commands` before executing

**THEN**
* `ValidationError` is raised with message `Invalid command 'X' at position 2`
* `post_commands` is never called
* The runner reports the error without changing the rover state (still `0,0,N`)

---

#### DEMO-BE-001.3: Session setup through the build_app handlers
Parent: DEMO-STORY-001. Architecture: Chapter 6 §6.1, Chapter 5 §5.2, Chapter 8 §8.2.

##### SCENARIO 1: Chosen setup values reach the handlers

**Scenario ID:** DEMO-BE-001.3-S1
**Architecture:** Chapter 6 §6.1, Chapter 5 §5.2

**GIVEN**
* `app = build_app(InMemoryTable())`
* Setup answers: width `5`, height `5`, obstacles `1,2`, rover `0,0,N`

**WHEN**
* The setup calls `put_grid` with `{ "width": 5, "height": 5, "obstacles": [{ "x": 1, "y": 2 }] }` and `put_rover` with `{ "gridId": ..., "x": 0, "y": 0, "heading": "N" }`

**THEN**
* Both calls return `statusCode 200`
* A following `post_commands` with `"M"` returns `{ "x": 0, "y": 1, "heading": "N", "status": "OK" }`, proving the stored start state

---

##### SCENARIO 2: Defaults are applied on empty answers

**Scenario ID:** DEMO-BE-001.3-S2
**Architecture:** Chapter 6 §6.1 (assumed defaults, see Assumption 4)

**GIVEN**
* `app = build_app(InMemoryTable())`
* All setup answers are empty lines

**WHEN**
* The setup applies the defaults (width 5, height 5, no obstacles, rover `0,0,N`) and calls the handlers

**THEN**
* Both calls return `statusCode 200`
* A following one-letter-at-a-time execution of `"MMMMM"` posts 5 times; the 4th post returns `{ "x": 0, "y": 4, "heading": "N", "status": "OK" }` and the 5th returns `{ "x": 0, "y": 4, "heading": "N", "status": "BLOCKED", "reason": "boundary" }`

---

### FE sub-stories

FE sub-stories: not applicable — no frontend layer (Architecture: Chapter 3 §3.3, Chapter 5 §5.1). The architecture defines no user interface; the demo session is a local terminal interaction covered by the DEMO-STORY-001 scenarios and the BE sub-stories (Assumption 1).

---

### Traceability

| Scenario ID | Parent story | Architecture reference | THEN assertion (short) |
|-------------|--------------|------------------------|------------------------|
| DEMO-STORY-001-S1 | DEMO-STORY-001 | Ch 7 §7.1 | Intro printed; exit code 0 on empty line |
| DEMO-STORY-001-S2 | DEMO-STORY-001 | Ch 6 §6.1 | Grid drawn with chosen/default setup; handlers called once each |
| DEMO-STORY-001-S3 | DEMO-STORY-001 | Ch 8 §8.2 | Short message; question re-asked; no crash |
| DEMO-STORY-001-S4 | DEMO-STORY-001 | Ch 6 §6.1 | 5x5 cells, spaces, top row y=4; `.` `#` `^` `>` `v` `<` |
| DEMO-STORY-001-S5 | DEMO-STORY-001 | Ch 6 §6.1, Ch 6 §6.2, Ch 8 §8.2 | Grid per step; stop with reason `obstacle`/`boundary` |
| DEMO-STORY-001-S6 | DEMO-STORY-001 | Ch 6 §6.3, Ch 8 §8.2 | `Invalid command 'X' at position 2`; no post; rover unmoved; session continues |
| DEMO-INFRA-001.1-S1 | DEMO-INFRA-001.1 | `Dockerfile` | `docker build -t kata-tests .` exits code 0 |
| DEMO-INFRA-001.2-S1 | DEMO-INFRA-001.2 | `Dockerfile`, `scripts/hooks/docker-test.sh` | `docker run --rm kata-tests` runs pytest, exits code 0 |
| DEMO-INFRA-001.3-S1 | DEMO-INFRA-001.3 | `Dockerfile`, `requirements.txt` | `import pytest` exits code 0 |
| DEMO-INFRA-001.4-S1 | DEMO-INFRA-001.4 | `src/`, `tests/` | pytest collects ≥ 1 test, exits code 0 |
| DEMO-BE-001.1-S1 | DEMO-BE-001.1 | Ch 6 §6.1, Ch 5 §5.2 | 5 lines x 5 cells; `#` at (1,2); `^` at (0,0); top row y=4 |
| DEMO-BE-001.1-S2 | DEMO-BE-001.1 | Ch 6 §6.1 | `>`/`v`/`<` for E/S/W |
| DEMO-BE-001.2-S1 | DEMO-BE-001.2 | Ch 6 §6.1 | 4 one-letter posts; final `{x:1,y:2,heading:"E",status:"OK"}` |
| DEMO-BE-001.2-S2 | DEMO-BE-001.2 | Ch 6 §6.2, Ch 8 §8.2 | 2 posts; 2nd `BLOCKED` reason `obstacle`; 3rd M never sent |
| DEMO-BE-001.2-S3 | DEMO-BE-001.2 | Ch 6 §6.2, Ch 8 §8.2 | 1 post; `BLOCKED` reason `boundary`; rover stays 0,4 |
| DEMO-BE-001.2-S4 | DEMO-BE-001.2 | Ch 6 §6.3, Ch 8 §8.2 | `Invalid command 'X' at position 2`; no post |
| DEMO-BE-001.3-S1 | DEMO-BE-001.3 | Ch 6 §6.1, Ch 5 §5.2 | Both 200; following `M` returns (0,1,N,OK) |
| DEMO-BE-001.3-S2 | DEMO-BE-001.3 | Ch 6 §6.1 | Defaults applied; 4th M (0,4,OK), 5th M `BLOCKED`/`boundary` |
