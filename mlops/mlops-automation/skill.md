---
name: mlops-automation
description: Automate an MLOps project with mise tasks, lefthook hooks, Docker images, GitHub Actions, and MLflow tracking on a SQL backend. Use when adding a task runner, git hooks, CI/CD, or experiment tracking to a working package.
---

# MLOps Automation


## Goal

To elevate the codebase to production standards by adding **Task Automation** (`mise`), **Git Hooks** (`lefthook`), **Containerization** (`docker`), **CI/CD** (`github-actions`), and **Experiment Tracking** (`mlflow`).


## Prerequisites

- **Language**: Python 3.14
- **Manager**: `uv`
- **Context**: Preparing for scale and deployment.


## Instructions


### 1. Task Automation

Expose a single, shared task vocabulary with `mise` (replaces `just`/`make`).

1. **Tool**: `mise` — pins the toolchain and defines tasks in `mise.toml`.
1. **Vocabulary**: `install`, `format`, `check`, `test`, `build`, `watch`. Run everything via `mise run <task>` so hooks and CI reuse the same entrypoints.
1. **Core Tasks**:
   - `format`: Format code and config (`ruff format`, `dprint fmt`).
   - `check`: Static checks in parallel (`ruff check`, `ty`, `pip-audit`, `gitleaks`, `trivy`, `actionlint` + `zizmor`).
   - `test`: Run `pytest`.
   - `build`: Build the wheel (`uv build`).
1. **The Gate**: define `all = ["mise run format", "mise run check", "mise run test", "mise run build"]`. This is the one command a developer, a hook, an agent, or CI runs; nothing else is allowed to define "ready".
1. **Pinned Tools**: declare every non-Python tool under `[tools]`, run `mise lock`, and commit `mise.lock` — it records the exact version, URL, and checksum per platform, so `uv.lock` pins the libraries and `mise.lock` pins the binaries.
1. **No Silent Installs**: set `[settings.task] run_auto_install = false` so a task fails loudly on a missing tool instead of downloading one mid-run.


### 2. Git Hooks

Catch issues locally with `lefthook` (replaces `pre-commit`).

1. **Framework**: `lefthook` with thin hooks — every command delegates to a `mise run` task so hooks and CI stay identical.
1. **Explicit Priorities**: lefthook orders commands **alphabetically**, so state the order yourself — formatters at 10, the staged secret scan at 20, the whole-tree checks at 30. Without priorities, `check` can read files that the formatter has not rewritten yet.
1. **Staged Files**: pass `{staged_files}` to the formatters and set `stage_fixed: true`, so a reformat is restaged into the commit being made rather than left dirty in the working tree.
1. **Secret Gate**: run `mise run check:leaks --staged` before the checks. A history scan does not look at the commit you are about to create; `--staged` does.
1. **pre-push**: Run `mise run test`.
1. **Example**:

   ```yaml
   # lefthook.yml
   pre-commit:
     parallel: false
     commands:
       format:dprint:
```

### 4. CI/CD Workflows

Automate verification and release with GitHub Actions.

1. **Platform**: ask for the company CI/CD platform, or use `github-actions` for GitHub.
1. **One Step**: CI runs `mise run all` and nothing else. A workflow that lists `format`, then `check`, then `test` as separate steps will drift from the local gate; a workflow with one step cannot.
1. **Hardening**: pin the runner (`ubuntu-24.04`), set `timeout-minutes`, keep `permissions: contents: read`, and check out with `persist-credentials: false` so no step inherits a push token it does not need.
1. **Prove Cleanliness**: end with `test -z "$(git status --porcelain)"`. Because `mise run all` starts by formatting, a dirty tree at the end means a contributor committed unformatted files.
1. **Example**:

   ```yaml
   # .github/workflows/ci.yml
   name: CI
   on:
     push:
       branches: [main]
     pull_request:
   permissions:
     contents: read
   concurrency:
     group: ${{ github.workflow }}-${{ github.event.pull_request.number || github.ref }}
     cancel-in-progress: ${{ github.ref != 'refs/heads/main' }}
   jobs:
     check:
       runs-on: ubuntu-24.04
       timeout-minutes: 20
       steps:
         - name: Checkout repository
           uses: actions/checkout@v7
           with:
             persist-credentials: false # no step pushes back to the repository
         - name: Install mise system
           uses: jdx/mise-action@v4
           with:
             cache: true # reuse the tools pinned by mise.lock
         - name: Run canonical gate
           run: mise run all
         - name: Verify no changes
           run: test -z "$(git status --porcelain)"
   ```

1. **Audit the Workflows**: add `check:actions = ["actionlint", "zizmor --offline .github/workflows/"]` to `check`. `actionlint` catches invalid syntax and shell bugs; `zizmor` catches workflow security issues (script injection, over-broad permissions, credential persistence). Commit `.github/zizmor.yml` to record the pinning policy the project actually follows, so the audit enforces it instead of fighting it.
