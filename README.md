# Mars Rover Kata

[![CI](https://github.com/natasa03/agentic-sdlc-natasa-savic/actions/workflows/ci.yml/badge.svg)](https://github.com/natasa03/agentic-sdlc-natasa-savic/actions/workflows/ci.yml)

A Mars Rover kata built end to end with an **agentic software development
lifecycle**: architecture first (arc42 and C4), then user stories (DDD and
Pareto), then test-driven code (red, green, refactor), all verified by CI.
It was made for the *Agentic SDLC: Building a Software Factory* course.

**Live documentation:** https://natasa03.github.io/agentic-sdlc-natasa-savic/

## What the kata solves

A mission operator controls rovers on a rectangular grid. The service lets
the operator:

1. **Create a grid** with a size and optional obstacles (`PUT /grids/{gridId}`).
2. **Place a rover** on that grid with a position and a heading
   (`PUT /rovers/{roverId}`).
3. **Send a command string** such as `MMRM` (`POST /rovers/{roverId}/commands`).
   `L` turns left, `R` turns right and `M` moves one cell forward. The rover's
   new position and heading are stored and returned.

Unknown rovers return a `404` with a clear error, and storage failures return a
`500` without a stack trace.

## Quick start (only Docker is needed)

```bash
git clone https://github.com/natasa03/agentic-sdlc-natasa-savic.git
cd agentic-sdlc-natasa-savic
docker build -t mars-rover .
docker run --rm mars-rover
```

The container runs the whole test suite and then a short demo. The demo output:

```text
Grid grid-1 created (5x5)
Rover rover-1 placed at (0, 0) facing N
Commands MMRM executed
Rover rover-1 is now at (1, 2) facing E (status OK)
```

Other ways to run it:

```bash
docker run --rm mars-rover pytest -v            # only the tests
docker run --rm mars-rover python -m src.demo   # only the demo
```

Interactive session, where you choose the grid size, the obstacles and the
rover start and type your own command strings:

```bash
docker run -it --rm mars-rover python -m src.cli
```

Press Enter at a setup question to accept the default in brackets (5x5 grid,
no obstacles, rover at `0,0,N`). The rover runs one letter at a time and the
grid is printed after every step: `^ > v <` is the rover, `#` an obstacle,
`.` an empty cell, and the top row is the highest y. A run stops with the
reason `obstacle` or `boundary`, an invalid letter is reported with its
position, and an empty line quits. Example:

```text
Grid width (default 5): 4
Grid height (default 5): 4
Obstacles as 'x,y ...' (default none): 0,2
Rover start as 'x,y,H' (default 0,0,N):
. . . .
# . . .
. . . .
^ . . .
Commands (empty to quit): MMR

. . . .
# . . .
^ . . .
. . . .

. . . .
# . . .
^ . . .
. . . .
Blocked: obstacle
```

The design targets AWS (API Gateway, Lambda, DynamoDB), documented in the
architecture chapters. For the kata, an in-memory table replaces DynamoDB, so
nothing besides Docker has to be installed or configured.

## API

| Method and path | Body | Success response |
|---|---|---|
| `PUT /grids/{gridId}` | `{"width": 5, "height": 5, "obstacles": [{"x": 2, "y": 3}]}` | `200`, `{}` |
| `PUT /rovers/{roverId}` | `{"gridId": "grid-1", "x": 0, "y": 0, "heading": "N"}` | `200`, `{}` |
| `POST /rovers/{roverId}/commands` | `{"commands": "MMRM"}` | `200`, `{"x": 1, "y": 2, "heading": "E", "status": "OK"}` |

Errors: `400` for an invalid command string (the message names the first bad character and its position), `401 {"error": "Unauthorized"}` when authentication is enabled and the token is missing or rejected, `404 {"error": "Rover rover-99 not found"}` for an unknown rover and
`500 {"error": "Internal error"}` for an infrastructure failure. A blocked move is not an error: it returns `200` with `"status": "BLOCKED"` and a `"reason"` of `boundary` or `obstacle`.

## Implemented user stories

| Story | What it covers | State |
|---|---|---|
| COMMAND-STORY-001 | Submit a command string and get the final position | Done |
| GRID-STORY-001 | Create or update a grid with obstacles | Done |
| ROVER-STORY-001 | Place a rover on a grid | Done |
| ROVER-STORY-002 | Execute `L`, `R`, `M` commands and persist the state | Done |
| GRID-STORY-002 | Rover stops at the grid boundary and reports the last safe position | Done |
| GRID-STORY-003 | Rover stops before an obstacle and reports the last safe position | Done |
| COMMAND-STORY-002 | Invalid command string rejected with a clear 400 error message | Done |
| ROVER-STORY-003 | RoverMoved and ObstacleDetected events published through an injected publisher | Done |
| AUTH-STORY-001 | Every request needs a valid token, otherwise 401 | Done |
| DEMO-STORY-001 | Interactive terminal session with an ASCII grid and a step-by-step rover run | Done |

Every implemented scenario has a test written first and its own commit. See the
[story inventory](https://github.com/natasa03/agentic-sdlc-natasa-savic/blob/main/docs/user-stories/README.md).

Known limits: the in-memory table stands in for the production database and events go to an injected publisher, as described in the architecture chapters. Authentication is enforced only when a token verifier is passed to the application builder, so the demo runs without one, and a header without the Bearer prefix is handed to the verifier unchanged. A rover whose grid is not stored is not boundary-checked. Obstacles outside the grid are not validated, and a second PUT of a grid does not remove obstacles written earlier. The interactive session (`python -m src.cli`) keeps its state in memory only, runs locally in Docker, does not reject a grid width or height below 1 or a rover start outside the grid, and forgets the rover when it ends.

## Documentation

The Sphinx site is built from `docs/` and published to GitHub Pages by
`.github/workflows/docs-deploy.yml`. It contains this README, the twelve arc42
architecture chapters with C4 diagrams, and the user stories.

## Project structure

```text
.
├── Dockerfile                 Image that runs the tests, then the demo
├── requirements.txt           Test dependency (pytest)
├── src/                       Application code (handlers, services, domain logic)
├── tests/                     Unit and end-to-end tests, one file per layer
├── docs/
│   ├── architecture/          arc42 chapters and C4 diagrams
│   ├── user-stories/          Story inventory and story bundles
│   ├── conf.py, index.rst     Sphinx site
│   └── requirements.txt       Sphinx dependencies
├── .github/workflows/         CI (build and test) and docs deployment
├── scripts/hooks/             Pre-commit helper scripts
├── .kiro/agents/              AI agents used in each phase of the SDLC
└── LICENSE                    MIT
```

## How it was built

- **Process:** GitHub issue, feature branch, one commit per scenario with the
  format `#<issue> <type>(<scope>): <description>`, and a pull request.
- **TDD:** each scenario starts with a failing test, then the smallest code
  that makes it pass, then a refactoring check.
- **Quality gates:** pre-commit hooks (black, isort, ruff, bandit,
  detect-secrets, commit message format, Docker tests) and a GitHub Actions
  pipeline that builds the image and runs the tests in the container.
- **Story orchestrator (bonus):** one Kiro agent (`story-orchestrator`)
  reads the story inventory, orders the open scenarios (infrastructure,
  backend, frontend, story level) and hands each one to the `tdd-bdd-agent`,
  while the `git-agent` commits it. It logs every scenario in
  `.kiro/orchestrator/run-log.md`, stops at the first failing scenario and
  marks a story Done when all its scenarios are green. DEMO-STORY-001 was
  built this way, and every change was reviewed before its commit was
  approved.
- **Tech stack:** Python 3.12, pytest, Docker, GitHub Actions, Sphinx with
  MyST, GitHub Pages, and Kiro CLI agents.

## Course modules

- [x] **Module 1** - Git workflow agent
- [x] **Module 2** - Software architecture agent
- [x] **Module 3** - Software requirements agent
- [x] **Module 4** - CI/CD pipeline agent
- [x] **Module 5** - TDD/BDD agent
- [x] **Module 6** - Final project

## Author

Natasa Savic - [natasa03](https://github.com/natasa03)

## License

Released under the [MIT License](https://github.com/natasa03/agentic-sdlc-natasa-savic/blob/main/LICENSE).
