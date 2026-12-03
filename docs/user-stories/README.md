# Mars Rover Control Service — User Story Inventory

## Story Inventory

| Priority | Story ID | Title | Domain | Pareto | Status |
|----------|----------|-------|--------|--------|--------|
| 1 | COMMAND-STORY-001 | Submit a command string and receive the rover's final position | Command | Core | Done |
| 2 | GRID-STORY-001 | Declare a grid with dimensions and obstacles | Grid | Core | Done |
| 3 | ROVER-STORY-001 | Place a rover on a grid with a starting position and heading | Rover | Core | Done |
| 4 | GRID-STORY-002 | Rover stops at the grid boundary and reports the last safe position | Grid | Supporting | Written |
| 5 | GRID-STORY-003 | Rover stops before an obstacle and reports the last safe position | Grid | Supporting | Written |
| 6 | COMMAND-STORY-002 | Invalid command string rejected with a clear error message | Command | Supporting | Written |
| 7 | AUTH-STORY-001 | Every API request requires a valid JWT | Auth | Supporting | Written |
| 8 | ROVER-STORY-002 | Execute a command string on a rover's stored state and persist the new state | Rover | Supporting | Done |
| 9 | ROVER-STORY-003 | RoverMoved event published after a successful command sequence | Rover | Supporting | Written |

## Pareto Justification

**Core stories (3 of 9):**

- **COMMAND-STORY-001** — `POST /rovers/{id}/commands` is the single public entry point that exercises every architecture component end-to-end (Command Lambda → Rover Lambda → Grid Lambda → DynamoDB → EventBridge) and directly satisfies the primary user value (R-01); nothing else matters if this does not work.
- **GRID-STORY-001** — the `PUT /grids/{gridId}` operation and its DynamoDB grid record are a hard prerequisite for COMMAND-STORY-001, GRID-STORY-002, and GRID-STORY-003; without a declared grid no rover can be placed and no move can be validated.
- **ROVER-STORY-001** — the `PUT /rovers/{id}` operation seeds the DynamoDB rover state (position, heading, gridId) that every command execution reads first; it blocks COMMAND-STORY-001 and ROVER-STORY-002.

## Domain Files

| Domain | File |
|--------|------|
| Command | [command.md](command.md) |
| Grid | [grid.md](grid.md) |
| Rover | [rover.md](rover.md) |
| Auth | [auth.md](auth.md) |

## Progress

Pareto Progress: 3/3 core stories (100% of the 20% core stories)
Core functionality coverage: ~80% of the 80% target

Implementation: 4 of 9 stories are implemented and tested (COMMAND-STORY-001, GRID-STORY-001, ROVER-STORY-001, ROVER-STORY-002). The other five bundles are written and ready for implementation (GRID-STORY-002, GRID-STORY-003, COMMAND-STORY-002, ROVER-STORY-003, AUTH-STORY-001).
