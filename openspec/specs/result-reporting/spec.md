# result-reporting Specification

## Purpose
Define structured operation results, exit codes, terminal output, and detailed logging behavior.

## Requirements

### Requirement: Structured repository results
The system SHALL represent each repository operation with a structured result containing repo name, status, command, return code, stdout, stderr, and user-facing message.

#### Scenario: Failed repository result
- **WHEN** a Git command fails for a repository
- **THEN** the repository result status is `failed` and includes the failed command, return code, stderr, and Chinese user-facing message

### Requirement: Command summary result
The system SHALL aggregate repository results into success, failed, skipped counts and a process exit code.

#### Scenario: Mixed operation results
- **WHEN** an operation has one success, one skipped, and one failed repository
- **THEN** the summary reports success 1, skipped 1, failed 1 and returns exit code 1

### Requirement: Exit code semantics
The system SHALL use stable process exit codes for success, operational failure, configuration or argument error, and user interruption.

#### Scenario: All success or safe skip
- **WHEN** all selected repositories succeed or are safely skipped
- **THEN** the command exits with code 0

#### Scenario: At least one repository failed
- **WHEN** at least one selected repository fails during operation execution
- **THEN** the command exits with code 1

#### Scenario: Configuration or argument error
- **WHEN** configuration loading, validation, or CLI argument parsing fails
- **THEN** the command exits with code 2

#### Scenario: User interruption
- **WHEN** the user interrupts execution with Ctrl-C
- **THEN** the command exits with code 130

### Requirement: English default terminal output
The system SHALL use English for user-visible terminal prompts, statuses, summaries, and errors by default.

#### Scenario: Print operation summary
- **WHEN** a batch operation completes
- **THEN** the terminal output includes an English summary such as success, skipped, and failed counts

### Requirement: Non-interleaved concurrent output
The system SHALL avoid interleaving raw stdout and stderr from concurrently running Git commands in default terminal output.

#### Scenario: Concurrent operation completes
- **WHEN** multiple repositories finish in parallel
- **THEN** the default output prints one repository summary at a time rather than mixed raw Git streams

### Requirement: Verbose and log-file detail
The system SHALL support detailed execution output through `--verbose` and `--log-file`.

#### Scenario: Write detailed log file
- **WHEN** the user provides `--log-file ./gitbatch.log`
- **THEN** the system writes per-repository command, cwd, stdout, stderr, return code, and elapsed time details to the log file
