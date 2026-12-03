# Auth Domain — User Stories

**Architecture references:** Chapter 3 §3.2–3.3, Chapter 4 §4.1, Chapter 5 §5.1, Chapter 6 §6.1, Chapter 7 §7.2, Chapter 8 §8.1–8.2, ADR-006.

## Assumptions

1. **Auth wrapper location** — ADR-006 places authentication at API Gateway (before any Lambda is invoked). In the Docker/local setup there is no API Gateway. The auth wrapper lives at the composition root (`build_app` in `src/app.py`): it wraps each of the three handlers returned by `build_app` and receives an injected `verify_token(token: str) -> bool` callable. Real JWT signature validation against a Cognito JWKS endpoint is out of scope for the Docker target.
2. **Token extraction** — The `Authorization` header is read from `event["headers"]["Authorization"]`. The `Bearer ` prefix is stripped before the token string is passed to `verify_token`. A missing `Authorization` key means no token; the verifier is not called and the wrapper returns `401` immediately.
3. **401 response body** — Chapter 8 §8.2 states that `401 Unauthorized` is "Returned by API Gateway, not by Lambda". In the Docker/local setup the auth wrapper returns `{ "error": "Unauthorized" }` for consistency with the other error shapes in Chapter 8 §8.2. The body content is an assumption because the architecture assigns this response to API Gateway, not to application code.

---

## AUTH-STORY-001: Every API request requires a valid JWT

**AS A** mission operator
**I WANT** every request to `put_grid`, `put_rover`, and `post_commands` to be rejected with `401 Unauthorized` unless it carries a valid JWT
**SO THAT** unauthenticated callers never reach rover or grid logic

*Requirements: R-04. Architecture: Chapter 8 §8.1, Chapter 8 §8.2, ADR-006.*

---

### SCENARIO 1: Missing Authorization header returns 401 without calling the downstream handler

**Scenario ID:** AUTH-STORY-001-S1
**Architecture:** Chapter 8 §8.1, Chapter 8 §8.2

**GIVEN**
* The event contains no `Authorization` key in `event["headers"]`
* `verify_token` is an injected callable that has not been called

**WHEN**
* Any of the three handlers from `build_app` (`put_grid`, `put_rover`, `post_commands`) is invoked

**THEN**
* The response status is `401 Unauthorized`
* The response body is `{ "error": "Unauthorized" }`
* `verify_token` is never called
* The downstream handler is never called

---

### SCENARIO 2: Invalid token returns 401

**Scenario ID:** AUTH-STORY-001-S2
**Architecture:** Chapter 8 §8.1, Chapter 8 §8.2

**GIVEN**
* The event has `Authorization: Bearer invalid-token` in `event["headers"]`
* The injected `verify_token("invalid-token")` returns `False`

**WHEN**
* Any of the three handlers from `build_app` is invoked

**THEN**
* The response status is `401 Unauthorized`
* The response body is `{ "error": "Unauthorized" }`
* The downstream handler is never called

---

### SCENARIO 3: Valid token allows the request to proceed

**Scenario ID:** AUTH-STORY-001-S3
**Architecture:** Chapter 8 §8.1, Chapter 6 §6.1

**GIVEN**
* The event has `Authorization: Bearer valid-token` in `event["headers"]`
* The injected `verify_token("valid-token")` returns `True`
* Rover `rover-1` exists in the table at `x=0`, `y=0`, `heading="N"` on `grid-1`
* The event body is `{ "commands": "M" }`

**WHEN**
* The `post_commands` handler from `build_app` is invoked

**THEN**
* The response status is `200 OK`
* The response body contains `{ "x": 0, "y": 1, "heading": "N", "status": "OK" }`

---

### FE sub-stories

FE sub-stories: not applicable — API-only service (Architecture: Chapter 3 §3.3, Chapter 5 §5.1). The architecture defines no user interface; the only external actor is the Mission Operator calling a REST API directly.

---

### BE sub-stories

#### AUTH-BE-001.1: Auth wrapper returns 401 with correct body when Authorization header is absent
Parent: AUTH-STORY-001. Architecture: Chapter 8 §8.1, Chapter 8 §8.2, ADR-006.

##### SCENARIO 1: No Authorization header — 401 returned, verifier not called

**Scenario ID:** AUTH-BE-001.1-S1
**Architecture:** Chapter 8 §8.1, Chapter 8 §8.2

**GIVEN**
* The event has no `Authorization` key in `event["headers"]`
* `verify_token` is a recording callable

**WHEN**
* The auth wrapper processes the event

**THEN**
* The returned dict has `statusCode=401`
* The body is `{ "error": "Unauthorized" }`
* `verify_token` is never called

---

#### AUTH-BE-001.2: Auth wrapper returns 401 when verify_token returns False
Parent: AUTH-STORY-001. Architecture: Chapter 8 §8.1, Chapter 8 §8.2, ADR-006.

##### SCENARIO 1: Verifier returns False — 401 returned, downstream not called

**Scenario ID:** AUTH-BE-001.2-S1
**Architecture:** Chapter 8 §8.1, Chapter 8 §8.2

**GIVEN**
* The event has `Authorization: Bearer bad-token` in `event["headers"]`
* `verify_token("bad-token")` returns `False`
* The downstream handler is a recording callable

**WHEN**
* The auth wrapper processes the event

**THEN**
* The returned dict has `statusCode=401`
* The body is `{ "error": "Unauthorized" }`
* The downstream handler is never called

---

#### AUTH-BE-001.3: Auth wrapper calls the downstream handler and returns its result when verify_token returns True
Parent: AUTH-STORY-001. Architecture: Chapter 8 §8.1, ADR-006.

##### SCENARIO 1: Verifier returns True — downstream handler result is returned

**Scenario ID:** AUTH-BE-001.3-S1
**Architecture:** Chapter 8 §8.1, ADR-006

**GIVEN**
* The event has `Authorization: Bearer good-token` in `event["headers"]`
* `verify_token("good-token")` returns `True`
* The downstream handler returns `{ "statusCode": 200, "body": "{}" }`

**WHEN**
* The auth wrapper processes the event

**THEN**
* The returned dict is `{ "statusCode": 200, "body": "{}" }`
* `verify_token` is called exactly once with `"good-token"`

---

### INFRA sub-stories

#### AUTH-INFRA-001.1: Dockerfile builds successfully on python:3.12-slim
Parent: AUTH-STORY-001. Source: `Dockerfile`.

##### SCENARIO 1: Docker build exits with code 0

**Scenario ID:** AUTH-INFRA-001.1-S1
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

#### AUTH-INFRA-001.2: Test suite runs inside the container and exits with code 0
Parent: AUTH-STORY-001. Source: `Dockerfile`, `scripts/hooks/docker-test.sh`.

##### SCENARIO 1: pytest passes inside the container

**Scenario ID:** AUTH-INFRA-001.2-S1
**Source:** `Dockerfile`, `scripts/hooks/docker-test.sh`

**GIVEN**
* The image `kata-tests` has been built successfully (AUTH-INFRA-001.1-S1 passes)

**WHEN**
* `docker run --rm kata-tests` is executed

**THEN**
* pytest runs inside the container
* The container exits with code `0`
* The pytest output reports zero failures and zero errors

---

#### AUTH-INFRA-001.3: Dependencies from requirements.txt are installed with pip --no-cache-dir and pytest is importable
Parent: AUTH-STORY-001. Source: `Dockerfile`, `requirements.txt`.

##### SCENARIO 1: pytest is importable after the build

**Scenario ID:** AUTH-INFRA-001.3-S1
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

#### AUTH-INFRA-001.4: Project structure supports pytest discovery without extra arguments
Parent: AUTH-STORY-001. Source: `src/`, `tests/`.

##### SCENARIO 1: pytest discovers tests without extra configuration flags

**Scenario ID:** AUTH-INFRA-001.4-S1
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
| AUTH-STORY-001-S1 | AUTH-STORY-001 | Ch 8 §8.1, Ch 8 §8.2 | 401; `{"error":"Unauthorized"}`; verifier not called; downstream not called |
| AUTH-STORY-001-S2 | AUTH-STORY-001 | Ch 8 §8.1, Ch 8 §8.2 | 401; `{"error":"Unauthorized"}`; downstream not called |
| AUTH-STORY-001-S3 | AUTH-STORY-001 | Ch 8 §8.1, Ch 6 §6.1 | 200 OK; `{x:0,y:1,heading:"N",status:"OK"}` |
| AUTH-BE-001.1-S1 | AUTH-BE-001.1 | Ch 8 §8.1, Ch 8 §8.2 | statusCode=401; body `{"error":"Unauthorized"}`; verifier not called |
| AUTH-BE-001.2-S1 | AUTH-BE-001.2 | Ch 8 §8.1, Ch 8 §8.2 | statusCode=401; body `{"error":"Unauthorized"}`; downstream not called |
| AUTH-BE-001.3-S1 | AUTH-BE-001.3 | Ch 8 §8.1, ADR-006 | Downstream result returned; verifier called once with `"good-token"` |
| AUTH-INFRA-001.1-S1 | AUTH-INFRA-001.1 | `Dockerfile` | `docker build -t kata-tests .` exits code 0 |
| AUTH-INFRA-001.2-S1 | AUTH-INFRA-001.2 | `Dockerfile`, `scripts/hooks/docker-test.sh` | `docker run --rm kata-tests` runs pytest, exits code 0, zero failures |
| AUTH-INFRA-001.3-S1 | AUTH-INFRA-001.3 | `Dockerfile`, `requirements.txt` | `import pytest` exits code 0, no ModuleNotFoundError |
| AUTH-INFRA-001.4-S1 | AUTH-INFRA-001.4 | `src/`, `tests/` | pytest collects ≥ 1 test, no collection error, exits code 0 |
