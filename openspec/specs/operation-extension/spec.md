# operation-extension Specification

## Purpose
Define internal operation boundaries and first-version limits for custom extension behavior.

## Requirements

### Requirement: Operation context
The system SHALL provide an internal operation context containing normalized config, Git executor, result reporter, dry-run state, verbose state, and log-file settings.

#### Scenario: Operation receives context
- **WHEN** a built-in operation runs
- **THEN** it can access normalized configuration, executor, reporter, dry-run state, verbose state, and log-file settings through its context

### Requirement: Built-in operation interface
The system SHALL organize built-in operations around a consistent internal interface that accepts context, selected repositories, and operation-specific arguments.

#### Scenario: Dispatch clone operation
- **WHEN** the CLI dispatches to clone
- **THEN** clone runs through the same operation boundary used by other built-in operations

### Requirement: Generic Git executor support
The system SHALL allow internal callers to execute arbitrary Git argument lists through Git Executor while preserving subprocess safety rules.

#### Scenario: Operation calls custom Git args internally
- **WHEN** an internal operation needs `git rev-parse --abbrev-ref HEAD`
- **THEN** it can call the executor with `['rev-parse', '--abbrev-ref', 'HEAD']`

### Requirement: No automatic plugin loading
The system MUST NOT automatically load external plugin code in the first version.

#### Scenario: Plugin directory exists
- **WHEN** a plugin-like directory exists in the project or user configuration area
- **THEN** the system does not import or execute plugin code automatically

### Requirement: Future plugin warning boundary
The system SHALL keep future custom plugin loading outside the first-version behavior and document that future plugins would execute as local trusted code.

#### Scenario: User looks for plugin support
- **WHEN** the user attempts to use plugin functionality in the first version
- **THEN** the system reports that custom plugins are not supported in this version
