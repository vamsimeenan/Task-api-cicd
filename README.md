# Real-Time Task Management with Analytics — Automated Testing & CI/CD

![CI](https://github.com/vamsimeenan/Task-api-cicd/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.10%20|%203.11%20|%203.12-blue)
![Coverage](https://img.shields.io/badge/coverage-100%25-brightgreen)

## Features

- **Real-time sync:** create, update, or delete a task in one tab and every other open tab updates instantly (Server-Sent Events, with an in-process pub/sub event bus).
- **Analytics:** totals, completion rate, per-priority progress, and average time-to-complete at `/analytics`.
- **Live dashboard:** open `/` for stat cards, progress bars, and a task list that updates without refreshing.
- **REST API:** full CRUD with validation and filtering.
- **Quality pipeline:** lint, security scan, 3-version test matrix, 90% coverage gate, Docker image publishing.

A real-time task-management system built with **Flask**: a REST API, live updates pushed to every open browser via **Server-Sent Events**, and an **analytics** endpoint and dashboard, backed by an automated quality pipeline:
linting, security scanning, a multi-version test matrix, enforced code coverage, and
containerised delivery to GitHub Container Registry on every merge to `main`.

## Pipeline overview

```
 push / PR ──► Lint & Security ──► Test Matrix (3.10 / 3.11 / 3.12) ──► Docker Build & Push (main only)
               flake8, black,       pytest + coverage gate (≥ 90%)       ghcr.io/<repo>:latest + :<sha>
               bandit
```

| Stage | Tooling | Purpose |
|-------|---------|---------|
| Lint | flake8, black | Enforce style and catch code smells |
| Security | bandit | Static analysis for common vulnerabilities |
| Test | pytest, pytest-cov | Unit + integration tests, build fails below 90% coverage |
| Matrix | GitHub Actions | Verifies compatibility on Python 3.10–3.12 |
| Package | Docker, Buildx | Non-root image with healthcheck, layer caching |
| Deliver | GHCR | Image tagged with `latest` and commit SHA |

## API endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Live dashboard (HTML) |
| GET | `/events` | Server-Sent Events stream (`task_created`, `task_updated`, `task_deleted`) |
| GET | `/analytics` | Totals, completion rate, per-priority stats, avg completion time |
| GET | `/health` | Liveness check |
| GET | `/tasks?done=&priority=` | List tasks (optional filters) |
| POST | `/tasks` | Create a task |
| GET | `/tasks/<id>` | Get one task |
| PUT | `/tasks/<id>` | Update a task |
| DELETE | `/tasks/<id>` | Delete a task |

Example:
```bash
curl -X POST localhost:5000/tasks -H "Content-Type: application/json" \
     -d '{"title": "Write CI pipeline", "priority": "high"}'
```

## Run locally

```bash
python -m venv .venv && source .venv/bin/activate
make install        # install dependencies
make test           # run tests with coverage
make lint           # flake8 + black check
make security       # bandit scan
make run            # start on :5000, then open http://localhost:5000
```

## Run with Docker

```bash
make docker-build
make docker-run
```

## Test strategy

- **Unit tests** — validators and the storage layer are tested in isolation (`tests/test_validators.py`, `tests/test_store.py`), including parametrised edge cases.
- **Real-time tests** — the event bus (fan-out, unsubscribe, slow-client drop), SSE framing, and the stream generator are unit tested; API tests assert that every mutation publishes the right event (`tests/test_events.py`).
- **Analytics tests** — empty state, rate maths, per-priority breakdown, and reopen behaviour (`tests/test_analytics.py`).
- **Integration tests** — the full HTTP layer is exercised through Flask's test client: CRUD, filtering, validation errors, 404s, malformed JSON, and a complete create → update → delete lifecycle (`tests/test_api.py`).
- **Quality gate** — `pytest.ini` fails the build if coverage drops below 90%.

## Project structure

```
├── app/                  # Factory, routes, store, validators, events (SSE), analytics
│   └── templates/        # Live dashboard
├── tests/                # Unit + integration tests
├── .github/workflows/    # CI/CD pipeline
├── Dockerfile
├── Makefile
├── pytest.ini / .flake8 / pyproject.toml
└── requirements*.txt
```

## Possible extensions

- Replace the in-process event bus with Redis pub/sub so it scales past one worker
- Replace the in-memory store with PostgreSQL (SQLAlchemy) and add a service container to CI
- Add deployment to Render / AWS ECS / Kubernetes as a final pipeline stage
- Add end-to-end tests (Playwright) and performance tests (Locust)
