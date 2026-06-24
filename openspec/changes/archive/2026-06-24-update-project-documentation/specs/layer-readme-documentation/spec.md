## MODIFIED Requirements

### Requirement: Layer README content stays maintainable
Layer README content MUST describe current source behavior and maintenance boundaries without duplicating implementation details that are better read from code. When command registration, operation implementations, configuration discovery, or test responsibilities change, the nearest layer README MUST be updated to match the current source tree.

#### Scenario: Documentation reflects current behavior
- **WHEN** a maintainer reads a layer `README.md`
- **THEN** the described responsibilities, file roles, command registration, operation list, and extension rules match the current source tree

#### Scenario: Documentation avoids runtime changes
- **WHEN** layer README files are added or updated
- **THEN** no CLI behavior, configuration format, runtime dependency, or Git execution behavior changes

#### Scenario: New operation is documented in the operation layer
- **WHEN** a built-in operation is added, removed, or materially changes behavior
- **THEN** `src/gitbatch/operations/README.md` describes that operation's responsibility, safety behavior, and maintenance guidance

#### Scenario: CLI dispatch changes are documented in the core layer
- **WHEN** global options, command-local options, config path resolution, or operation registration changes
- **THEN** `src/gitbatch/README.md` describes the updated CLI dispatch and context-building responsibilities

#### Scenario: Test ownership changes are documented in the test layer
- **WHEN** a new test file or major test responsibility is added
- **THEN** `tests/README.md` describes where that behavior is covered and where related future tests should be added
