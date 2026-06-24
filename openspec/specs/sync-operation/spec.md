# sync-operation Specification

## Purpose
Define the `gitbatch sync` command that reconciles local repository workdirs with configured URLs and branches using a conservative, non-destructive workflow.

## Requirements

### Requirement: Sync command reconciles workdirs with config
The system SHALL provide `gitbatch sync` to reconcile each selected repository's workdir with its configured `url` and `branch`. For every selected repository the operation SHALL execute a per-repo pipeline that is short-circuited at the first non-success step: directory classification, remote URL reconciliation, branch reconciliation, and fast-forward pull. The operation SHALL emit one `RepoResult` per repository with a Chinese user-facing message describing the action taken.

#### Scenario: Already in sync
- **WHEN** the workdir is a Git repository, `origin` URL matches `repo.url`, the current branch matches `repo.branch`, the worktree is clean, and `git pull --ff-only` reports nothing to do
- **THEN** the operation marks the repository as `success` with a Chinese message indicating it is already up to date

### Requirement: Sync clones missing workdirs
The system SHALL clone the repository when its target directory does not exist, honoring the configured branch the same way `gitbatch clone` does, and SHALL NOT run any further pipeline step after a successful clone.

#### Scenario: Sync missing workdir without branch
- **WHEN** a selected repo's target directory does not exist and no branch is configured
- **THEN** the system runs `git clone <url> <dir>` and marks the repository as `success`

#### Scenario: Sync missing workdir with branch
- **WHEN** a selected repo's target directory does not exist and branch `main` is configured
- **THEN** the system runs `git clone --branch main <url> <dir>` and marks the repository as `success`

### Requirement: Sync fails existing non-Git directories
The system SHALL fail sync when the target directory exists but is not a Git repository.

#### Scenario: Existing non-Git sync target
- **WHEN** the selected repo target directory exists and is not a Git repository
- **THEN** the sync operation marks the repository as `failed` with a Chinese message stating the target is not a Git repository

### Requirement: Sync reconciles remote origin URL
For an existing Git repository, the system SHALL ensure `origin` points at `repo.url`. If `origin` is missing, the system SHALL run `git remote add origin <url>`. If `origin` exists but points to a different URL, the system SHALL run `git remote set-url origin <url>`. The system SHALL NOT verify history compatibility between the old and new URLs.

#### Scenario: Origin URL differs from config
- **WHEN** an existing Git repository's `origin` URL is `https://example.com/old.git` and the configured `url` is `https://example.com/new.git`
- **THEN** the operation runs `git remote set-url origin https://example.com/new.git` and reports the URL update in the result message

#### Scenario: Origin remote missing
- **WHEN** an existing Git repository has no `origin` remote and the configured `url` is `https://example.com/new.git`
- **THEN** the operation runs `git remote add origin https://example.com/new.git` and reports the remote was added

### Requirement: Sync switches to configured branch when safe
For an existing Git repository whose current branch differs from `repo.branch`, the system SHALL switch branches only when the worktree is clean. The system SHALL prefer an existing local branch via `git switch <branch>`; if no local branch exists but a remote-tracking branch exists on the configured default remote, the system SHALL create a tracking branch via `git switch -c <branch> --track <default_remote>/<branch>`. If neither exists, the system SHALL fail the repository with a Chinese message stating the branch does not exist on the remote.

#### Scenario: Switch to existing local branch
- **WHEN** the current branch is `main`, `repo.branch` is `dev`, the worktree is clean, and a local `dev` branch exists
- **THEN** the operation runs `git switch dev` and reports the branch switch in the result message

#### Scenario: Create tracking branch from remote
- **WHEN** the current branch is `main`, `repo.branch` is `feature-x`, the worktree is clean, no local `feature-x` exists, and `origin/feature-x` exists
- **THEN** the operation runs `git switch -c feature-x --track origin/feature-x` and reports the branch switch in the result message

#### Scenario: Configured branch missing on remote
- **WHEN** the current branch is `main`, `repo.branch` is `does-not-exist`, the worktree is clean, no local branch exists, and the remote has no matching branch
- **THEN** the operation marks the repository as `failed` with a Chinese message stating the branch does not exist on the remote

#### Scenario: Skip branch switch on dirty worktree
- **WHEN** the current branch differs from `repo.branch` and the worktree has uncommitted changes
- **THEN** the operation marks the repository as `skipped` with a Chinese message stating uncommitted changes block the branch switch

### Requirement: Sync fast-forwards configured branch
After URL and branch reconciliation succeed, the system SHALL run `git pull --ff-only <default_remote> <branch>` against the configured branch. The system SHALL fail the repository when the pull cannot fast-forward, propagating Git's stderr in the `RepoResult`.

#### Scenario: Fast-forward succeeds
- **WHEN** the worktree is clean, on the configured branch, and the configured remote branch is ahead by clean commits
- **THEN** the operation runs `git pull --ff-only origin <branch>` and marks the repository as `success`

#### Scenario: Non fast-forward divergence
- **WHEN** the configured branch and the local branch have diverged
- **THEN** the operation marks the repository as `failed` and includes the Git stderr in the result

### Requirement: Sync skips dirty worktrees before pulling
The system SHALL refuse to run `git pull` when the worktree has uncommitted changes after URL/branch reconciliation, marking the repository as `skipped` rather than running a destructive command.

#### Scenario: Dirty worktree before pull
- **WHEN** the worktree has staged, unstaged, or untracked changes and is already on the configured branch
- **THEN** the operation marks the repository as `skipped` with a Chinese message stating the worktree has uncommitted changes

### Requirement: Sync dry-run plans without mutation
The system SHALL support `--dry-run` for `sync`. In dry-run mode the system SHALL run only read-only Git commands required to determine the plan (e.g. reading `origin` URL, current branch, worktree status, available branches), and SHALL NOT execute any mutating Git command. The result for each repository SHALL describe the planned actions in a Chinese message.

#### Scenario: Dry-run plans branch switch and pull
- **WHEN** the user runs `gitbatch --dry-run sync` against a clean repo whose current branch differs from the configured branch
- **THEN** the operation reports a Chinese dry-run message describing the planned branch switch and pull, and runs no mutating Git command

### Requirement: Sync respects standard batch options
The system SHALL apply the global `--group`, `--repo`, and `--parallel` options when dispatching `sync`, mirroring sibling batch operations.

#### Scenario: Sync filtered by group
- **WHEN** the user runs `gitbatch --group work sync`
- **THEN** the operation runs only against repositories whose group is `work`
