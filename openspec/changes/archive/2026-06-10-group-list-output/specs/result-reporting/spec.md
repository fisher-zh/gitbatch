## ADDED Requirements

### Requirement: Human-readable list grouping
The system SHALL make `gitbatch list` terminal output visually distinguish repository groups while preserving repository identity details.

#### Scenario: Print grouped list headings
- **WHEN** `gitbatch list` renders repositories from more than one group
- **THEN** the terminal output includes a clear heading for each group block and repository rows beneath each heading

#### Scenario: Preserve repository details in grouped list
- **WHEN** `gitbatch list` renders grouped output
- **THEN** each repository row still includes the repository name and local path or directory information needed to identify it
