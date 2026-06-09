# repo-selection Specification

## Purpose
Define repository filtering, workdir resolution, and Git directory classification behavior.

## Requirements

### Requirement: Repository filtering by group
The system SHALL filter target repositories by `group` when a group selector is provided.

#### Scenario: Select matching group
- **WHEN** the config contains repos in groups `work` and `personal` and the user runs with `--group work`
- **THEN** only repos whose `group` is `work` are selected

### Requirement: Repository filtering by name
The system SHALL filter target repositories by configured repository name when repo selectors are provided.

#### Scenario: Select named repos
- **WHEN** the user provides `--repo repo1 --repo repo2`
- **THEN** only repos named `repo1` or `repo2` are selected

### Requirement: Missing selected repository
The system SHALL fail with a configuration or selection error when the user selects a repository name that does not exist.

#### Scenario: Repo selector does not match config
- **WHEN** the user runs with `--repo missing` and no configured repo has that name
- **THEN** the system reports the missing repository and exits with code 2

### Requirement: Repository workdir resolution
The system SHALL compute each repository workdir from its normalized `base_dir` and `dir` fields.

#### Scenario: Resolve local workdir
- **WHEN** a repo has `base_dir: /tmp/projects` and `dir: repo1`
- **THEN** the system resolves the repository workdir to `/tmp/projects/repo1`

### Requirement: Git directory detection
The system SHALL detect whether a local repository directory exists and whether it is a Git repository.

#### Scenario: Existing Git repository
- **WHEN** the target directory exists and contains Git repository metadata
- **THEN** the system classifies the directory as an existing Git repository

#### Scenario: Existing non-Git directory
- **WHEN** the target directory exists but is not a Git repository
- **THEN** the system classifies the directory as an existing non-Git directory
