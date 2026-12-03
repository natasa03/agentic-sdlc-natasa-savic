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

The design targets AWS (API Gateway, Lambda, DynamoDB), documented in the
architecture chapters. For the kata, an in-memory table replaces DynamoDB, so
nothing besides Docker has to be installed or configured.

## API

| Method and path | Body | Success response |
|---|---|---|
| `PUT /grids/{gridId}` | `{"width": 5, "height": 5, "obstacles": [{"x": 2, "y": 3}]}` | `200`, `{}` |
| `PUT /rovers/{roverId}` | `{"gridId": "grid-1", "x": 0, "y": 0, "heading": "N"}` | `200`, `{}` |
| `POST /rovers/{roverId}/commands` | `{"commands": "MMRM"}` | `200`, `{"x": 1, "y": 2, "heading": "E", "status": "OK"}` |

Errors: `404 {"error": "Rover rover-99 not found"}` for an unknown rover and
`500 {"error": "Internal error"}` for an infrastructure failure.

## Implemented user stories

| Story | What it covers | State |
|---|---|---|
| COMMAND-STORY-001 | Submit a command string and get the final position | Done |
| GRID-STORY-001 | Create or update a grid with obstacles | Done |
| ROVER-STORY-001 | Place a rover on a grid | Done |
| ROVER-STORY-002 | Execute `L`, `R`, `M` commands and persist the state | Done |
| GRID-STORY-002, GRID-STORY-003, COMMAND-STORY-002, ROVER-STORY-003, AUTH-STORY-001 | Planned in the inventory | Not implemented |

Every implemented scenario has a test written first and its own commit. See the
[story inventory](https://github.com/natasa03/agentic-sdlc-natasa-savic/blob/main/docs/user-stories/README.md).

Known limits: boundary and obstacle rules, command validation and
authentication belong to the planned stories. Obstacles are stored with the
grid but the rover does not check them yet, and the validator is a stub.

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
