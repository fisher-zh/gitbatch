# user-documentation Specification

## Purpose
Define the requirements for user-facing documentation that explains installation, configuration, repository selection, command behavior, execution controls, troubleshooting, and safety boundaries.

## Requirements

### Requirement: User documentation describes installation and configuration
The project SHALL provide user-facing documentation that explains how to install the tool for development use, install test dependencies, run tests, and create a valid YAML configuration file.

#### Scenario: User reads setup instructions
- **WHEN** a user opens the main usage documentation
- **THEN** the documentation explains editable installation, test dependency installation, and the test command

#### Scenario: User reads configuration instructions
- **WHEN** a user reads the configuration section
- **THEN** the documentation describes `settings`, `groups`, and `repos` fields, required fields, default values, and path expansion behavior

### Requirement: User documentation describes configuration discovery and inheritance
The project SHALL document the exact configuration path resolution order and the inheritance order used to calculate each repository workdir.

#### Scenario: User relies on local config discovery
- **WHEN** a user reads the configuration discovery section
- **THEN** the documentation states that `--config <path>` wins, then `./.gitbatch.yaml`, then `~/.gitbatch/config.yaml`

#### Scenario: User relies on base_dir inheritance
- **WHEN** a user reads the repository path section
- **THEN** the documentation states that repo-level `base_dir` overrides group-level `base_dir`, which overrides `settings.base_dir`, and `dir` defaults to `name`

### Requirement: User documentation describes repository selection
The project SHALL document how users select repositories with `--group` and repeated `--repo` options and how missing selectors are reported.

#### Scenario: User filters by group
- **WHEN** a user reads command examples
- **THEN** the documentation includes examples for applying `--group <name>` to batch commands

#### Scenario: User filters by repo name
- **WHEN** a user reads command examples
- **THEN** the documentation includes examples for applying one or more `--repo <name>` selectors

### Requirement: User documentation describes command behavior
The project SHALL document the behavior, key options, safety checks, and examples for `list`, `clone`, `status`, `pull`, and `sync`.

#### Scenario: User reads list documentation
- **WHEN** a user reads the `list` command section
- **THEN** the documentation explains that selected repositories are listed from configuration with their names, groups, URLs, and workdirs

#### Scenario: User reads clone documentation
- **WHEN** a user reads the `clone` command section
- **THEN** the documentation explains that missing directories are cloned, existing Git repositories are skipped, and existing non-Git directories fail

#### Scenario: User reads status documentation
- **WHEN** a user reads the `status` command section
- **THEN** the documentation explains how missing directories, non-Git directories, current branch, dirty state, and status output are reported

#### Scenario: User reads pull documentation
- **WHEN** a user reads the `pull` command section
- **THEN** the documentation explains the default fast-forward-only pull, `--rebase`, branch selection, and dirty-worktree skip behavior

#### Scenario: User reads sync documentation
- **WHEN** a user reads the `sync` command section
- **THEN** the documentation explains cloning missing repositories, reconciling `origin`, switching or creating tracking branches when safe, pulling fast-forward-only, and skipping dirty worktrees

### Requirement: User documentation describes execution controls and results
The project SHALL document dry-run, verbose output, log-file output, concurrency overrides, exit codes, and troubleshooting guidance.

#### Scenario: User previews commands
- **WHEN** a user reads dry-run documentation
- **THEN** the documentation explains that `--dry-run` reports planned actions without running mutating Git commands

#### Scenario: User investigates failures
- **WHEN** a user reads troubleshooting documentation
- **THEN** the documentation explains how to use `--verbose`, `--log-file`, exit codes, and common failure messages to diagnose issues

### Requirement: User documentation preserves safety and language constraints
The project SHALL document security boundaries and maintain paired English and Chinese user-facing documentation where such paired documentation exists.

#### Scenario: User reads security notes
- **WHEN** a user reads security documentation
- **THEN** the documentation states that gitbatch does not manage credentials, does not expose `exec`, uses argument lists for Git commands, and relies on the user's Git and SSH environment

#### Scenario: User reviews bilingual docs
- **WHEN** English and Chinese versions of a user document are both present
- **THEN** both versions describe the same commands, options, examples, and safety behavior
