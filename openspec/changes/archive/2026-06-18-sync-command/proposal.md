## Why

Today `gitbatch clone` only acts when the target directory is missing, and `gitbatch pull` only fast-forwards the current branch. After the user edits the config (e.g. changes a repo's `branch`, fixes a typo in `url`, or adds a brand-new repo), there is no single command that reconciles every selected workdir with the desired state — users have to manually `git checkout`, `git remote set-url`, or delete directories and re-clone. We need a first-class "make my workdirs match the config" command.

## What Changes

- Add a new `gitbatch sync` subcommand that walks the selected repositories and reconciles each workdir with its configured `url` and `branch`.
- For a missing workdir, `sync` clones the repository (honoring the configured branch), reusing the existing clone operation's behavior.
- For an existing Git repository whose `origin` URL differs from the configured `url`, `sync` runs `git remote set-url origin <url>` before any other reconciliation step.
- For an existing Git repository whose current branch differs from the configured `branch`, `sync` checks out the configured branch (creating a local tracking branch from the remote when needed).
- After URL/branch reconciliation succeeds, `sync` performs a fast-forward `git pull` on the configured branch so the workdir matches the remote tip.
- `sync` is conservative: if the worktree is dirty, the configured branch cannot fast-forward, or any precondition is unsafe (existing non-Git directory, missing remote branch, detached HEAD with local commits, etc.), the repository is marked `skipped` or `failed` with a Chinese user-facing message — never force-checkout, never discard local work.
- `sync` honors the global `--dry-run`, `--group`, `--repo`, and `--parallel` options like other batch operations, and reports per-repo results through the existing reporter.

## Capabilities

### New Capabilities
- `sync-operation`: The `gitbatch sync` command that reconciles each selected workdir with its configured URL/branch (clone when missing, update remote URL, switch branch, fast-forward pull) under a conservative safety policy.

### Modified Capabilities
- `cli-dispatch`: Register `sync` as a built-in subcommand alongside `list`, `clone`, `status`, and `pull`.

## Impact

- New module `src/gitbatch/operations/sync.py` implementing the operation, plus registration wiring in `src/gitbatch/cli.py` and `src/gitbatch/operations/__init__.py`.
- Reuses `repo.classify_directory`, the runner, and the executor; introduces a few new low-level Git helpers (read `origin` URL, read current branch, list local/remote branches, check ahead/behind) in `src/gitbatch/git.py` or `src/gitbatch/repo.py`.
- New tests under `tests/` covering the dry-run plan, clone fallthrough, URL update, branch switch, dirty-skip, and non-fast-forward-skip paths.
- Documentation updates in `README.md` / `README.zh.md` and the operations layer `README.md` to describe the new command.
- No breaking changes to existing commands or config schema.
