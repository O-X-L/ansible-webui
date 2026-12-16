# Development LLM-Agent Infos

## Summary

This repository contains a lightweight web-application that enables users to run Ansible Playbooks.

If LLM-generated/-supported changes are contributed - please add it as "notice" to the PR for transparency!

## Overview

`oxl-ansible-webui` is a community web UI for running Ansible playbooks locally.
It lets users manage repositories (static dir / git), jobs, schedules, credentials,
alerts and logs, and execute Ansible via [oxl-ansible-executor](https://github.com/O-X-L/ansible-executor) or [ansible-runner](https://github.com/ansible/ansible-runner).

**Application components**:

* Scheduler: Triggers the "Executor" to run Ansible Playbooks

  Language: Python3

* Web Backend / API: Endpoint for the Web-Frontend to interact with the Application.

  Language: Python3

  Frameworks: Django, djangorestframework

  Handles authentication.

  Apply changes the user performs in the Web-Frontend.

* Web Frontend: Pretty & Intuitive WebUI for the User to interact with the Application.

  Language: JavaScript/TypeScript

  Frameworks: SvelteJS, TailwindCSS, Flowbite-Svelte


## Repository layout

| Path                    | Purpose                                        |
| ----------------------- | ---------------------------------------------- |
| `src/oxl_ansible_webui/aw/` | Django app: models, API endpoints, views, settings |
| `src/oxl_ansible_webui/aw/execute/` | Ansible execution logic                 |
| `src/oxl_ansible_webui/aw/model/`   | Django models                        |
| `src/oxl_ansible_webui/aw/api_endpoints/` | DRF API endpoints                |
| `frontend/`             | Svelte/Tailwind sources (Vite)                 |
| `test/`                 | Integration tests (`test/integration/*`) + demo playbooks |
| `scripts/`              | Dev/build/test/lint automation (see below)     |
| `docker/`               | Container build files                          |
| `docs/`                 | Sphinx docs                                    |

## Dev toolset

All commands below are driven by the **Makefile** (which wraps `scripts/*.sh`).
Run them from the repo root.

The LLM-container also has `podman` installed for testing purposes.

### Guildelines

* Make sure to follow the existing code-style
* Always run unit-tests & linters after making changes (like seen in the github-workflows)
* Make sure to follow the development-guide: `docs/source/development/*`
* Where practical at all we should add more unit-tests and functional-/integration-test-cases
* Do keep inline-comments minimal (if required at all)
* After making changes to modules or their functional-tests - the tests should be run.

  If you do not have access to the required tools to run them - please inform the user that he/she should run these tests.

* Please: when creating PR's make sure to keep them as small as possible (while still grouping the required changes together) - as this makes reviewing much easier & faster!


### Setup

```bash
make install            # installs backend + frontend deps (requires a venv, not system python)
```

`scripts/install_dev.sh` refuses to run on `/usr/bin/python3` — use a virtualenv.

### Running locally

```bash
make run-dev-local-init # full dev run (pip install, migrate, superuser, start app)
make run-dev-local      # same, but quiet (skips prompts/re-install)
make run-staging-local  # staging env run
```

- `run_shared.sh` sets `AW_ENV`, `AW_DB`, `AW_PATH_PLAY=test`, `AW_VERSION` and
  starts the app via `python3 src/oxl_ansible_webui`.
- Migrations: `scripts/migrate_db.sh` (runs `makemigrations` + `migrate`).
- `scripts/update_version.sh` writes `VERSION` from the latest git tag.

Docker-based dev (alternative, needs docker):

```bash
make run-dev            # frontend + backend containers
make run-dev-fe         # frontend only
make run-dev-be         # backend only
make run-dev-be-noinit  # backend without init
```

### Frontend build

```bash
make build-fe-local          # one-shot build -> src/oxl_ansible_webui/aw/static_dev/dist
make build-fe-local-auto     # watch mode (rebuilds on change)
```

### Lint

```bash
make lint    # pylint (pylint-django, uses .pylintrc)
yamllint .   # yaml lint (uses .yamllint)
```

`scripts/lint.sh` requires `DJANGO_SETTINGS_MODULE=aw.settings` and `AW_INIT=1`.

### Tests

```bash
make test          # full suite: frontend build + unit + api + job-exec + webui + saml + cli + db-init
make test-unit     # pytest only (collects *_pytest.py, see pytest.ini)
make test-api      # API integration tests (test/integration/api)
make test-job-exec # job-execution integration tests (test/integration/job-exec)
make test-webui    # Selenium web-UI tests (needs Chrome/Chromium)
make test-auth     # SAML auth tests
make test-db       # DB tests (sqlite + mariadb + psql)
```

Notes:
- Integration tests boot the app via `scripts/test_base.sh`, which sets
  `AW_ADMIN`, `AW_ADMIN_PWD`, `AW_PATH_PLAY` and a fresh `AW_DB` in `/tmp`.
- `test_webui.sh` requires a Chrome/Chromium browser on `PATH`.
- Unit tests use `pytest` with `DJANGO_SETTINGS_MODULE=aw.settings`
  (see `pytest.ini`).

### Build / release

```bash
bash scripts/build.sh         # python -m build (dist/)
bash scripts/run_pip_build.sh # build + install into a temp venv + smoke-run
```

## Environment variables (common)

| Variable            | Used by                              |
| ------------------- | ------------------------------------ |
| `AW_ENV`            | `dev` / `staging` (DB filename)      |
| `AW_DB`             | SQLite DB path                       |
| `AW_PATH_PLAY`      | base directory for playbooks         |
| `AW_ADMIN` / `AW_ADMIN_PWD` | integration-test admin creds |
| `AW_API_KEY`        | API key for integration tests        |
| `AW_CONFIG`         | YAML config override (e.g. SAML)     |
| `DJANGO_SETTINGS_MODULE` | `aw.settings` (lint/tests)     |

## Entry points

```bash
python3 src/oxl_ansible_webui/            # start the app
python3 src/oxl_ansible_webui/manage.py   # Django manage.py
python3 src/oxl_ansible_webui/cli.py      # CLI (e.g. `-a api-key.create -p <user>`)
```
