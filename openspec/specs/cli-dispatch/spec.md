# cli-dispatch Specification

## Purpose
Define the gitbatch CLI entrypoint, global option parsing, command registration, and argument error behavior.

## Requirements

### Requirement: CLI entrypoint and global options
The system SHALL provide a `gitbatch` command line entrypoint that parses global options before dispatching to a subcommand.

#### Scenario: Use default config path
- **WHEN** the user runs `gitbatch list` without `--config`
- **THEN** the system uses `~/.gitbatch/config.yaml` as the configuration path

#### Scenario: Override global options
- **WHEN** the user runs `gitbatch --config ./config.yaml --group work --parallel 8 --dry-run list`
- **THEN** the system applies the provided config path, group filter, parallel override, and dry-run mode to the command context

### Requirement: Repository selection options
The system SHALL support selecting repositories by group and by repeated repository name options.

#### Scenario: Select repositories by repeated repo option
- **WHEN** the user runs `gitbatch --repo repo1 --repo repo2 status`
- **THEN** the system dispatches the status operation only for `repo1` and `repo2`

### Requirement: Built-in command registration
The system SHALL expose `list`, `clone`, `status`, and `pull` as first-version built-in subcommands.

#### Scenario: Execute known built-in command
- **WHEN** the user runs `gitbatch clone --group work`
- **THEN** the system dispatches to the clone operation with repositories filtered to group `work`

### Requirement: Hidden exec command
The system MUST NOT expose `gitbatch exec` as a user-facing command in the first version.

#### Scenario: Exec command is unavailable
- **WHEN** the user runs `gitbatch exec -- status --short`
- **THEN** the system rejects the command as unavailable or unknown

### Requirement: CLI argument errors
The system SHALL return exit code 2 when command-line arguments are invalid.

#### Scenario: Invalid parallel value
- **WHEN** the user runs `gitbatch --parallel 0 list`
- **THEN** the system reports an argument error and exits with code 2
