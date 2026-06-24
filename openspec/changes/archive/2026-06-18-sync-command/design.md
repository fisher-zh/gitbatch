## Context

`gitbatch` already supports `clone`, `pull`, `status`, and `list` for batches of repositories defined in YAML. The config schema includes `url`, optional `branch`, optional `workdir`, and `group` per repo. Today the lifecycle is split: `clone` only fires when the workdir is missing; `pull` only fast-forwards on the current branch. There is no command that re-applies the configuration after the user edits it. Users hit this most often when they switch the configured `branch`, fix a typo in `url`, or add a new repo to an existing group.

The new operation must reuse the existing `OperationContext` / `run_for_repos` plumbing, the Git executor (`context.executor.run`), and the reporter aggregation. It must produce per-repo `RepoResult` rows with Chinese-facing messages, just like the other operations.

## Goals / Non-Goals

**Goals:**
- One command, `gitbatch sync`, that brings every selected workdir into agreement with its configured `url` and `branch`.
- Compose existing primitives (clone-on-missing, branch checkout, fast-forward pull) into a deterministic per-repo pipeline.
- Be safe by default: never destroy uncommitted work, never force-push state, never silently overwrite a divergent branch.
- Surface what was actually done per repo (URL updated / branch switched / pulled / skipped + reason) so reporter output is informative.
- Honor `--dry-run`, `--group`, `--repo`, `--parallel` like sibling commands.

**Non-Goals:**
- A `--force` flag in the first version (proposal explicitly chose conservative-only). Can be revisited later.
- Reconciling settings beyond `url` and `branch` (e.g. submodules, hooks, sparse-checkout).
- Pruning or removing local branches/remotes that are no longer in config.
- Re-cloning a repo whose `origin` URL points to a fundamentally different repository (different history). We only call `git remote set-url` — verifying history equivalence is out of scope.

## Decisions

### Decision 1: New `sync` operation rather than overloading `clone` or `pull`

Add `src/gitbatch/operations/sync.py` exposing a `SyncOperation` class registered as the `sync` subcommand.

**Why:** `clone` and `pull` have well-defined, narrow contracts that other users/scripts likely rely on. Quietly making `clone` switch branches or `pull` rewrite remotes would be a behavior change with surprise potential. A separate command is also easier to document and to gate behind future `--force` semantics.

**Alternative considered:** Add a `--sync` flag to `clone`. Rejected because the verb "clone" no longer matches the action when the directory exists, and it complicates the existing scenario contracts in `batch-operations`.

### Decision 2: Per-repo pipeline with explicit ordered steps

Each repo runs through this pipeline; any step that returns non-success short-circuits the rest:

1. **Classify directory** via `classify_directory`.
   - `MISSING` → run the existing clone command (`git clone [--branch X] URL DIR`); if clone fails, mark `failed` and stop. If it succeeds, mark `success` with action `cloned`. (No further steps — the freshly cloned tree already matches the config.)
   - `NON_GIT` → mark `failed` with the same Chinese message used by `clone`.
   - `GIT_REPO` → continue.
2. **Reconcile remote URL.** Read `git remote get-url origin`. If it differs from `repo.url`, run `git remote set-url origin <repo.url>`. If `origin` does not exist, run `git remote add origin <repo.url>`. Record action `remote-updated` if anything changed.
3. **Reconcile branch.** Read `git rev-parse --abbrev-ref HEAD`. Determine target branch:
   - If `repo.branch` is set, target = `repo.branch`.
   - Else, target = current branch (no switch attempted).
   If current ≠ target:
   - Require clean worktree (`git status --porcelain` empty). If dirty → `skipped`, message "工作区有未提交改动，跳过分支切换".
   - Prefer existing local branch: `git rev-parse --verify refs/heads/<target>`. If present → `git switch <target>`.
   - Else, look up `refs/remotes/<default_remote>/<target>`. If present → `git switch -c <target> --track <default_remote>/<target>`.
   - Else → `failed`, message "远端不存在分支 <target>".
   Record action `branch-switched`.
4. **Fast-forward pull.** With clean worktree confirmed, run `git pull --ff-only <default_remote> <target>`. Non-zero exit → `failed` with stderr propagated; the typical case is non-fast-forward, which surfaces as a clear Git error.

**Why:** Walking from disk shape → remote → branch → tip mirrors a human's mental model and minimizes wasted work (e.g. we don't pull before we're on the right branch). Short-circuiting keeps the result reporter clean and avoids cascading errors.

**Alternative considered:** Compute a "diff plan" up front (collect every action) and apply atomically. Rejected because Git is not atomic across these commands anyway, and the linear pipeline is easier to test and reason about.

### Decision 3: Skip vs Fail taxonomy

- **skipped** — preconditions unmet but the workdir is in a defensible state (dirty worktree, dry-run, nothing to do). User can fix and re-run.
- **failed** — config or remote state is wrong (non-Git directory, missing remote branch, non-fast-forward, executor error). Exits batch with non-zero per existing `aggregate_results` behavior.
- **success** — at least one reconciliation step ran or the workdir was already in sync. The result message names what happened (`已克隆`, `已更新 origin URL 并切换到 <branch>`, `已是最新` …).

### Decision 4: Dry-run reports the planned pipeline

In `--dry-run`, the operation runs read-only Git commands (`remote get-url`, `rev-parse`, `status --porcelain`, `for-each-ref`) but does not run any mutating command. The result records the would-be commands in `RepoResult.command` along with a Chinese "dry-run: 计划执行 <动作>" message.

**Why:** Mirrors how `clone`/`pull` already render dry-run results. Read-only inspection is necessary so the user can preview which repos *would* change.

### Decision 5: Reuse `context.executor.run` everywhere

All Git invocations go through `context.executor.run([...], cwd=repo.workdir)`, the same executor used by `pull`/`status`. New low-level helpers will be small functions inside `sync.py` (or new helpers in `git.py` if they are clearly reusable, e.g. `read_origin_url`, `read_current_branch`). We avoid pulling in any new dependency.

## Risks / Trade-offs

- **Risk:** `git remote set-url` silently re-points a workdir at an unrelated repository, which can later confuse `pull --ff-only` with a misleading "non-fast-forward" error.
  **Mitigation:** Document the behavior in README / spec, and emit a Chinese info message stating the URL change so users see it in the report. A future enhancement could verify a common ancestor before allowing the change; out of scope here.
- **Risk:** Race between `git status` cleanliness check and the subsequent checkout/pull (a developer saving a file mid-operation).
  **Mitigation:** Accept the race — Git's own checkout will refuse to clobber unsaved changes, surfacing as `failed` with the original Git error. No data loss occurs.
- **Risk:** Concurrent `sync` runs on the same workdir (parallel > 1 with overlapping configs).
  **Mitigation:** No new mitigation; existing operations have the same property and the runner already parallelizes per-repo, not per-config.
- **Trade-off:** No `--force` means users with intentional local divergence (e.g. a stale long-lived branch) must resolve it manually. Acceptable for v1; a follow-up change can add opt-in force semantics.
- **Trade-off:** `sync` does not create a remote-tracking branch from a non-default remote. If the user has multiple remotes and the configured branch only exists on a non-`origin` remote, the operation will fail. Acceptable because the config schema already assumes a single default remote.

## Migration Plan

No data or schema migration. Rollout is purely additive:

1. Implement and test `sync` behind no flag.
2. Update README / docs.
3. Release. Existing scripts that call `clone`/`pull` are unaffected.

Rollback: revert the change set; nothing on disk needs cleanup because `sync` only invokes standard Git commands.
