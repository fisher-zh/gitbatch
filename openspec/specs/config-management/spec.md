# config-management Specification

## Purpose
Define how gitbatch loads, defaults, normalizes, and validates YAML repository configuration.
## Requirements
### Requirement: YAML configuration loading
The system SHALL load repository configuration from a YAML file containing optional `settings` and required `repos` entries. The path is resolved as follows, in priority order:

1. The path provided via `--config` (used as-is, no discovery, no fallback).
2. `./.gitbatch.yaml` in the current working directory, if present.
3. The global default path `~/.gitbatch/config.yaml`.

#### Scenario: Load valid configuration
- **WHEN** the configuration file defines `settings` and a list of repos with `name` and `url`
- **THEN** the system returns a normalized configuration object for execution

#### Scenario: Explicit --config skips discovery
- **WHEN** the user runs `gitbatch --config ./other.yaml list` and `./.gitbatch.yaml` also exists in the current working directory
- **THEN** the system loads configuration from `./other.yaml` and does not consider `./.gitbatch.yaml`

#### Scenario: Default path is used when no local config exists
- **WHEN** the current working directory does not contain `.gitbatch.yaml` and the user runs `gitbatch list` without `--config`
- **THEN** the system loads configuration from `~/.gitbatch/config.yaml`

#### Scenario: Default path missing reports configuration error
- **WHEN** the current working directory does not contain `.gitbatch.yaml`, `~/.gitbatch/config.yaml` does not exist, and the user runs `gitbatch list` without `--config`
- **THEN** the system reports a configuration error referencing `~/.gitbatch/config.yaml` and exits with code 2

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

### Requirement: Local working-directory config discovery
The system SHALL, when no explicit `--config` path is provided, attempt to discover `.gitbatch.yaml` in the current working directory before falling back to the global default path.

The local discovery filename is fixed: only `.gitbatch.yaml` is considered. Other variants (`gitbatch.yaml`, `.yml`, etc.) are NOT discovered automatically.

#### Scenario: CWD config is preferred over default
- **WHEN** the current working directory contains `.gitbatch.yaml` and the user runs `gitbatch list` without `--config`
- **THEN** the system loads configuration from `./.gitbatch.yaml` and ignores `~/.gitbatch/config.yaml`

#### Scenario: Other filenames are not auto-discovered
- **WHEN** the current working directory contains `gitbatch.yaml` (without a leading dot) but no `.gitbatch.yaml`, and the user runs `gitbatch list` without `--config`
- **THEN** the system does not load `./gitbatch.yaml` and falls back to `~/.gitbatch/config.yaml`

### Requirement: Discovered local config errors are not swallowed
The system SHALL surface read or parse errors from a discovered local `.gitbatch.yaml` rather than silently falling back to the global default path.

#### Scenario: Local config has invalid YAML
- **WHEN** the current working directory contains a `.gitbatch.yaml` whose contents are not valid YAML and the user runs `gitbatch list` without `--config`
- **THEN** the system reports a configuration error referencing `./.gitbatch.yaml` and exits with code 2 without loading the global default

