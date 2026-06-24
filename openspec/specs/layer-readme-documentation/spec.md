# layer-readme-documentation Specification

## Purpose
Define the requirements for maintaining layer README files that describe source responsibilities, extension rules, and test ownership without changing runtime behavior.

## Requirements
### Requirement: Business logic directories have layer README files
The project SHALL provide a `README.md` file in every directory that contains business logic, extension rules, orchestration logic, or test strategy.

#### Scenario: Source package documentation is present
- **WHEN** a maintainer inspects a source package directory that coordinates CLI behavior, configuration, repository discovery, Git execution, reporting, or operation dispatch
- **THEN** that directory contains a `README.md` explaining the layer responsibilities and maintenance rules

#### Scenario: Operation layer documentation is present
- **WHEN** a maintainer inspects a directory that defines or implements batch operations
- **THEN** that directory contains a `README.md` explaining the operation abstraction, runner coordination, and concrete operation responsibilities

#### Scenario: Test layer documentation is present
- **WHEN** a maintainer inspects the test directory
- **THEN** that directory contains a `README.md` explaining test file responsibilities, coverage intent, and where to add future tests

### Requirement: Layer README files use a consistent structure
Each layer `README.md` MUST use a consistent section structure so readers can compare responsibilities across directories.

#### Scenario: Required sections are included
- **WHEN** a layer `README.md` is added or updated
- **THEN** it includes sections for layer responsibility, non-responsibility, key files, core flow, extension and maintenance rules, and reading guidance

#### Scenario: Low-value sections are not forced
- **WHEN** a required section has no meaningful content for a specific layer
- **THEN** the document either omits that section or states the absence concisely without adding filler content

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

### Requirement: Layer README language follows project rules
Layer README files MUST use Simplified Chinese for prose while preserving English code identifiers, file paths, commands, module names, warnings, and error messages.

#### Scenario: Mixed language conventions are applied
- **WHEN** a layer `README.md` describes a module, command, function, class, warning, or error message
- **THEN** prose is written in Simplified Chinese and technical identifiers remain in English
