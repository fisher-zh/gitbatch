# config-management Specification

## Purpose
Define how gitbatch loads, defaults, normalizes, and validates YAML repository configuration.

## Requirements

### Requirement: YAML configuration loading
The system SHALL load repository configuration from a YAML file containing optional `settings` and required `repos` entries.

#### Scenario: Load valid configuration
- **WHEN** the configuration file defines `settings` and a list of repos with `name` and `url`
- **THEN** the system returns a normalized configuration object for execution

### Requirement: Configuration defaults
The system SHALL apply default settings when optional settings are omitted.

#### Scenario: Missing settings use defaults
- **WHEN** the configuration omits `settings.base_dir`, `settings.default_remote`, `settings.parallel`, and `settings.timeout`
- **THEN** the system uses `.`, `origin`, `4`, and `300` respectively

### Requirement: Path expansion
The system SHALL expand `~`, environment variables, and relative paths in configured paths.

#### Scenario: Expand user home in base_dir
- **WHEN** `settings.base_dir` is `~/projects`
- **THEN** the system resolves it to an absolute path under the current user's home directory

### Requirement: Repository field normalization
The system SHALL merge global settings, repository-specific overrides, and repository defaults into each repository.

#### Scenario: Repo dir defaults to name
- **WHEN** a repo defines `name: repo1` and omits `dir`
- **THEN** the system uses `repo1` as the local directory name

#### Scenario: Repo base_dir overrides global base_dir
- **WHEN** global `base_dir` is `~/projects` and a repo sets `base_dir: ~/personal`
- **THEN** the system uses the repo-specific base directory for that repository

### Requirement: Configuration validation
The system SHALL fail before executing any Git command when configuration is invalid.

#### Scenario: Missing required repo field
- **WHEN** a repo entry omits `name` or `url`
- **THEN** the system reports a configuration error and exits with code 2

#### Scenario: Duplicate repo names
- **WHEN** two repo entries use the same `name`
- **THEN** the system reports a configuration error and exits with code 2

#### Scenario: Invalid parallel value
- **WHEN** `settings.parallel` is less than or equal to 0
- **THEN** the system reports a configuration error and exits with code 2
