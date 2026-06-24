## MODIFIED Requirements

### Requirement: CLI entrypoint and global options
The system SHALL provide a `gitbatch` command line entrypoint that parses global options before dispatching to a subcommand. When `--config` is not provided, the entrypoint SHALL delegate path resolution to the configuration layer, which prefers `./.gitbatch.yaml` in the current working directory and otherwise falls back to `~/.gitbatch/config.yaml`.

#### Scenario: Default config path falls back to user home
- **WHEN** the current working directory does not contain `.gitbatch.yaml` and the user runs `gitbatch list` without `--config`
- **THEN** the system uses `~/.gitbatch/config.yaml` as the configuration path

#### Scenario: Default config prefers current working directory
- **WHEN** the current working directory contains `.gitbatch.yaml` and the user runs `gitbatch list` without `--config`
- **THEN** the system uses `./.gitbatch.yaml` as the configuration path instead of `~/.gitbatch/config.yaml`

#### Scenario: Override global options
- **WHEN** the user runs `gitbatch --config ./config.yaml --group work --parallel 8 --dry-run list`
- **THEN** the system applies the provided config path, group filter, parallel override, and dry-run mode to the command context
