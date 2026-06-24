## ADDED Requirements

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

## MODIFIED Requirements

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
