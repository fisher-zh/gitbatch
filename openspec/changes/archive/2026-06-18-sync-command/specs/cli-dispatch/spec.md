## MODIFIED Requirements

### Requirement: Built-in command registration
The system SHALL expose `list`, `clone`, `status`, `pull`, and `sync` as first-version built-in subcommands.

#### Scenario: Execute known built-in command
- **WHEN** the user runs `gitbatch clone --group work`
- **THEN** the system dispatches to the clone operation with repositories filtered to group `work`

#### Scenario: Execute sync built-in command
- **WHEN** the user runs `gitbatch sync --group work`
- **THEN** the system dispatches to the sync operation with repositories filtered to group `work`
