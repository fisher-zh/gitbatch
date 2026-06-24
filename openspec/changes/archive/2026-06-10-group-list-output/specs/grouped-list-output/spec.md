## ADDED Requirements

### Requirement: Grouped list output
The system SHALL render `gitbatch list` repositories in blocks grouped by each repository's configured `group` value.

#### Scenario: List repositories by configured group
- **WHEN** the configuration contains repositories in groups `work` and `personal`
- **THEN** `gitbatch list` outputs separate `work` and `personal` blocks with each repository under its configured group

#### Scenario: Preserve configuration order
- **WHEN** the configuration lists groups and repositories in a specific order
- **THEN** `gitbatch list` outputs group blocks by first appearance and repositories within each block in configuration order

### Requirement: Ungrouped repository block
The system SHALL place repositories without a configured `group` value into a stable default block.

#### Scenario: List repositories without group
- **WHEN** one or more repositories omit `group` or define an empty group value
- **THEN** `gitbatch list` outputs those repositories under an `Ungrouped` block

### Requirement: Grouped output after selection
The system SHALL group only repositories that remain after applying list command selectors.

#### Scenario: List selected group only
- **WHEN** the user runs `gitbatch list --group work`
- **THEN** the output includes only repositories selected by the `work` group and omits unrelated group blocks

#### Scenario: List selected repositories by name
- **WHEN** the user runs `gitbatch list --repo repo1 --repo repo2` and the selected repositories belong to different groups
- **THEN** the output includes group blocks only for the selected repositories
