# batch-operations Specification

## Purpose
Define the built-in repository batch operations and dry-run behavior for the first version.

## Requirements

### Requirement: List repositories
The system SHALL provide `gitbatch list` to display repositories from the normalized configuration after filters are applied.

#### Scenario: List filtered repositories
- **WHEN** the user runs `gitbatch --group work list`
- **THEN** the output lists only repositories in group `work`

### Requirement: Clone missing repositories
The system SHALL clone a repository when its target directory does not exist.

#### Scenario: Clone repository without branch
- **WHEN** a selected repo target directory does not exist and no branch is configured
- **THEN** the system runs `git clone <url> <dir>` for that repository

#### Scenario: Clone repository with branch
- **WHEN** a selected repo target directory does not exist and branch `main` is configured
- **THEN** the system runs `git clone --branch main <url> <dir>` for that repository

### Requirement: Clone skips existing Git repositories
The system SHALL skip cloning when the target directory already exists and is a Git repository.

#### Scenario: Skip existing Git directory
- **WHEN** the selected repo target directory already exists and is a Git repository
- **THEN** the clone operation marks the repository as skipped with a Chinese user-facing message

### Requirement: Clone fails existing non-Git directories
The system SHALL fail a clone operation when the target directory exists but is not a Git repository.

#### Scenario: Existing non-Git clone target
- **WHEN** the selected repo target directory exists and is not a Git repository
- **THEN** the clone operation marks the repository as failed

### Requirement: Pull repositories with fast-forward default
The system SHALL run pull using `--ff-only` by default.

#### Scenario: Pull configured branch
- **WHEN** a repo config specifies branch `main` and default remote `origin`
- **THEN** the pull operation runs `git pull --ff-only origin main`

#### Scenario: Pull current branch when branch omitted
- **WHEN** a repo omits `branch`
- **THEN** the pull operation pulls the current branch using the configured default remote

### Requirement: Pull with rebase option
The system SHALL support a pull option that uses `git pull --rebase` instead of `--ff-only`.

#### Scenario: Pull rebase
- **WHEN** the user runs `gitbatch pull --rebase`
- **THEN** the pull operation runs `git pull --rebase <remote> <branch>` for each selected repository

### Requirement: Pull skips dirty worktrees
The system SHALL skip pull for repositories with uncommitted changes by default.

#### Scenario: Dirty worktree before pull
- **WHEN** a selected repository has staged, unstaged, or untracked changes
- **THEN** the pull operation skips that repository and reports a Chinese user-facing message

### Requirement: Status reports repository state
The system SHALL provide `gitbatch status` to report current branch, cleanliness, staged changes, unstaged changes, untracked changes, and ahead/behind state when available.

#### Scenario: Clean repository status
- **WHEN** a selected repository is a clean Git repository on branch `main`
- **THEN** status output includes branch `main` and indicates the worktree is clean

#### Scenario: Dirty repository status
- **WHEN** a selected repository has untracked or modified files
- **THEN** status output indicates the relevant dirty state

### Requirement: Dry-run mode
The system SHALL show planned operations without executing Git commands when dry-run mode is enabled.

#### Scenario: Dry-run clone
- **WHEN** the user runs `gitbatch --dry-run clone`
- **THEN** the system reports the clone commands that would run without starting Git subprocesses
