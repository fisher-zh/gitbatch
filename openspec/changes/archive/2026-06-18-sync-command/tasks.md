## 1. Git helpers

- [x] 1.1 Add helper to read `origin` URL via `git remote get-url origin`, returning `None` when the remote is missing
- [x] 1.2 Add helper to read the current branch via `git rev-parse --abbrev-ref HEAD`
- [x] 1.3 Add helper to check if a local branch exists via `git rev-parse --verify refs/heads/<branch>`
- [x] 1.4 Add helper to check if a remote-tracking branch exists via `git rev-parse --verify refs/remotes/<remote>/<branch>`
- [x] 1.5 Add helper to detect whether the worktree is dirty via `git status --porcelain`

## 2. Sync operation

- [x] 2.1 Create `src/gitbatch/operations/sync.py` with a `SyncOperation` class wired to `run_for_repos`
- [x] 2.2 Implement directory classification step that delegates to clone for `MISSING` and fails fast for `NON_GIT`
- [x] 2.3 Implement remote URL reconciliation step (`set-url` when changed, `add` when missing) and record the action
- [x] 2.4 Implement branch reconciliation step preferring local branch, falling back to a tracking branch from the default remote, failing when neither exists
- [x] 2.5 Implement dirty-worktree skip before any branch switch
- [x] 2.6 Implement final fast-forward pull on the configured branch with stderr propagation on failure
- [x] 2.7 Implement dry-run plan that runs only read-only Git commands and emits Chinese planned-action messages
- [x] 2.8 Compose Chinese user-facing messages for each terminal status (success/skipped/failed) summarizing the actions taken

## 3. CLI wiring

- [x] 3.1 Register `sync` in `src/gitbatch/operations/__init__.py`
- [x] 3.2 Add the `sync` subcommand to `src/gitbatch/cli.py` so global options apply (`--group`, `--repo`, `--parallel`, `--dry-run`)

## 4. Tests

- [x] 4.1 Add unit tests for the new Git helpers covering present/missing/error cases
- [x] 4.2 Add `tests/test_sync.py` covering: missing-workdir clone, non-Git failure, URL change, branch switch (local), branch switch (tracking), missing remote branch failure, dirty-worktree skip, fast-forward success, non-fast-forward failure, already-in-sync no-op
- [x] 4.3 Add a dry-run test asserting that no mutating Git command is invoked
- [x] 4.4 Add a CLI test asserting `gitbatch sync --group <g>` dispatches with the correct selection

## 5. Documentation

- [x] 5.1 Update `README.md` and `README.zh.md` with a `sync` section describing the pipeline and safety policy
- [x] 5.2 Update `src/gitbatch/operations/README.md` to mention `sync`
- [x] 5.3 Verify `openspec validate sync-command --strict` passes
