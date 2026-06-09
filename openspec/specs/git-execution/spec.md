# git-execution Specification

## Purpose
Define safe Git subprocess execution, environment handling, timeouts, result capture, and credential safety.

## Requirements

### Requirement: Safe subprocess execution
The system SHALL execute Git commands with argument lists and MUST NOT use shell command string execution.

#### Scenario: Execute git status safely
- **WHEN** an operation requests Git args `status --short`
- **THEN** the executor runs an equivalent of `["git", "status", "--short"]` without `shell=True`

### Requirement: Environment inheritance
The system SHALL inherit the current process environment for Git commands by default.

#### Scenario: Use existing SSH agent
- **WHEN** the user's environment contains `SSH_AUTH_SOCK`
- **THEN** the Git subprocess receives that environment value

### Requirement: Configured SSH command
The system SHALL pass configured `git_ssh_command` to Git only through the `GIT_SSH_COMMAND` environment variable.

#### Scenario: Apply configured SSH command
- **WHEN** configuration sets `git_ssh_command`
- **THEN** the Git subprocess environment includes `GIT_SSH_COMMAND` with the configured value

### Requirement: Execution timeout
The system SHALL enforce a per-command timeout based on normalized configuration.

#### Scenario: Command times out
- **WHEN** a Git command exceeds the configured timeout
- **THEN** the executor returns a failed execution result indicating timeout

### Requirement: Structured Git execution result
The system SHALL capture command args, cwd, stdout, stderr, return code, elapsed time, and timeout status for each Git execution.

#### Scenario: Capture failed command output
- **WHEN** a Git command exits with a non-zero code
- **THEN** the result includes the return code, stdout, stderr, and original argument list

### Requirement: Credential redaction
The system SHALL redact credentials embedded in URLs before writing user-visible output or logs.

#### Scenario: Redact token in URL
- **WHEN** output contains `https://user:token@example.com/repo.git`
- **THEN** user-visible output and logs replace the credential portion with a redacted value

### Requirement: Private key handling
The system MUST NOT read, store, generate, or manage SSH private key contents.

#### Scenario: Use SSH through Git
- **WHEN** cloning an SSH URL
- **THEN** the system delegates authentication to Git and the inherited SSH environment without reading private key files
