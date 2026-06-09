## 1. Project Setup

- [x] 1.1 Create Python package structure for `gitbatch` with CLI entrypoint module and test package
- [x] 1.2 Add `pyproject.toml` with Python 3.10+, Click, PyYAML, pytest, and console script configuration
- [x] 1.3 Add initial smoke tests that verify the package imports and the CLI runner is available

## 2. Core Models and Configuration

- [x] 2.1 Define dataclasses or equivalent models for settings, repositories, Git execution results, repo results, and command results
- [x] 2.2 Implement YAML configuration loading from explicit path and default `~/.gitbatch/config.yaml`
- [x] 2.3 Implement path expansion for `~`, environment variables, and relative paths
- [x] 2.4 Implement default merging for settings and repository fields, including repo `dir` defaulting to `name`
- [x] 2.5 Implement configuration validation for required fields, duplicate repo names, field types, and positive parallel values
- [x] 2.6 Add tests for valid config loading, default values, path expansion, repo overrides, and invalid config exit conditions

## 3. Repository Selection and State Detection

- [x] 3.1 Implement filtering by `--group` and repeated `--repo` selectors
- [x] 3.2 Implement missing selected repository detection with exit code 2 behavior
- [x] 3.3 Implement repository workdir resolution from normalized `base_dir` and `dir`
- [x] 3.4 Implement directory classification for missing directory, existing Git repository, and existing non-Git directory
- [x] 3.5 Add tests for group filtering, repo filtering, missing selection, workdir resolution, and directory classification

## 4. Git Execution Layer

- [x] 4.1 Implement Git Executor using subprocess argument lists without `shell=True`
- [x] 4.2 Implement inherited environment handling and optional `GIT_SSH_COMMAND` injection
- [x] 4.3 Implement per-command timeout handling and structured timeout results
- [x] 4.4 Capture args, cwd, stdout, stderr, return code, elapsed time, and timeout status in execution results
- [x] 4.5 Implement credential redaction for user-visible output and log output
- [x] 4.6 Add tests proving argument-list execution, environment inheritance, SSH command injection, timeout handling, output capture, and URL redaction

## 5. Result Reporting and Logging

- [x] 5.1 Implement structured repo result and command summary aggregation with success, failed, and skipped counts
- [x] 5.2 Implement exit code mapping for success or safe skip, repo failure, config or argument error, and Ctrl-C interruption
- [x] 5.3 Implement default simplified Chinese terminal output for per-repo summaries and final summary
- [x] 5.4 Implement non-interleaved default output for concurrent operations
- [x] 5.5 Implement `--verbose` and `--log-file` detailed output containing command, cwd, stdout, stderr, return code, and elapsed time
- [x] 5.6 Add tests for aggregation, exit codes, Chinese output, non-interleaved output, verbose output, and log file contents

## 6. Operation Framework and CLI Dispatch

- [x] 6.1 Implement operation context containing normalized config, executor, reporter, dry-run, verbose, and log-file settings
- [x] 6.2 Implement consistent internal operation interface for built-in operations
- [x] 6.3 Implement Click root command with global options `--config`, `--group`, `--repo`, `--parallel`, `--dry-run`, `--verbose`, and `--log-file`
- [x] 6.4 Register `list`, `clone`, `status`, and `pull` subcommands
- [x] 6.5 Ensure `exec` is not exposed as a first-version user command
- [x] 6.6 Add CLI tests for global option parsing, repeated repo selectors, built-in command dispatch, invalid arguments, and unavailable `exec`

## 7. Built-in Operations

- [x] 7.1 Implement `list` to display filtered normalized repositories
- [x] 7.2 Implement `clone` for missing directories, branch-specific clone, existing Git repo skip, and existing non-Git directory failure
- [x] 7.3 Implement `status` to report current branch, clean state, staged changes, unstaged changes, untracked changes, and ahead/behind state when available
- [x] 7.4 Implement `pull` with default `--ff-only`, optional `--rebase`, configured remote, configured branch, and current branch fallback
- [x] 7.5 Implement dirty-worktree precheck that skips `pull` for repositories with staged, unstaged, or untracked changes
- [x] 7.6 Implement dry-run behavior for operations that would execute Git commands
- [x] 7.7 Add operation tests for list, clone, status, pull, dirty-worktree skip, and dry-run behavior

## 8. Concurrency and Interruption

- [x] 8.1 Implement repository-level ThreadPoolExecutor scheduling using normalized parallel value or CLI override
- [x] 8.2 Ensure single-repository failure does not cancel other repositories
- [x] 8.3 Implement Ctrl-C handling that stops scheduling new work, waits for started work or timeout, and returns exit code 130
- [x] 8.4 Add tests for parallel scheduling, isolated failures, and interruption behavior where practical

## 9. End-to-End Verification

- [x] 9.1 Add CLI integration tests using temporary config files and local Git repositories
- [x] 9.2 Verify `gitbatch list`, `clone`, `status`, and `pull` golden paths through the console script
- [x] 9.3 Verify failure paths for invalid config, missing repo selector, existing non-Git clone target, dirty pull skip, and failed Git command
- [x] 9.4 Verify no code path reads or stores SSH private key contents and no user-facing command exposes `exec`
