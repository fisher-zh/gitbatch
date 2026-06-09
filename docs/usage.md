# gitbatch Usage Guide

This guide explains how to configure and use `gitbatch` to manage Git repositories in batches.

Languages: English | [中文](usage.zh.md)

User-visible terminal output uses English by default.

## 1. Installation and Running

Install from the project root:

```bash
python -m pip install -e .
```

Verify that the command is available:

```bash
gitbatch --help
```

If you only want to test inside the source directory, you can run the test suite directly:

```bash
python -m pip install -e '.[test]'
pytest
```

## 2. Create a Configuration File

The default configuration file path is:

```text
~/.gitbatch/config.yaml
```

You can also specify another path with `--config`:

```bash
gitbatch --config ./config.yaml list
```

### 2.1 Complete Example

```yaml
settings:
  base_dir: ~/projects
  default_remote: origin
  parallel: 4
  timeout: 300
  # git_ssh_command: "ssh -i ~/.ssh/id_ed25519"

groups:
  work:
    base_dir: ~/work-projects
  personal:
    base_dir: ~/personal

repos:
  - name: api
    url: git@example.com:team/api.git
    group: work
    dir: api
    branch: main

  - name: web
    url: git@example.com:team/web.git
    group: work
    dir: web
    branch: develop

  - name: notes
    url: git@example.com:user/notes.git
    group: personal
    base_dir: ~/notes
```

### 2.2 `settings` Fields

| Field | Default | Description |
|-------|---------|-------------|
| `base_dir` | `.` | Default parent directory for repositories |
| `default_remote` | `origin` | Default remote used by `pull` |
| `parallel` | `4` | Default concurrency |
| `timeout` | `300` | Timeout for a single Git command, in seconds |
| `git_ssh_command` | Not set | Optional SSH command passed to Git through `GIT_SSH_COMMAND` |

### 2.3 `groups` Fields

`groups` is an optional object keyed by group name. Each value contains default configuration for that group. The current supported field is `base_dir`.

```yaml
groups:
  work:
    base_dir: ~/work-projects
```

### 2.4 `repos` Fields

| Field | Required | Description |
|-------|----------|-------------|
| `name` | Yes | Unique repository name |
| `url` | Yes | Git remote URL |
| `group` | No | Repository group, also used to match defaults in `groups` |
| `dir` | No | Local directory name. Defaults to `name` |
| `branch` | No | Default target branch |
| `base_dir` | No | Override group or global `base_dir` |

Configuration precedence is: repo fields > matching group settings > global `settings`. If a repo has no group or no matching group settings, it falls back to global `settings`.

Path fields support expansion of `~`, environment variables, and relative paths.

## 3. Select Repositories

By default, all repositories in the configuration are selected.

Select by group:

```bash
gitbatch --group work list
```

Select by repo name:

```bash
gitbatch --repo api list
```

Select multiple repositories:

```bash
gitbatch --repo api --repo web status
```

`--group` and `--repo` can be combined. The final selection only includes repositories that match all conditions.

## 4. `list`: List Repositories

List all repositories:

```bash
gitbatch list
```

List repositories with a specific configuration file:

```bash
gitbatch --config ./config.yaml list
```

The output includes the repository name, URL, and resolved local directory.

## 5. `clone`: Batch Clone

`clone` is a `gitbatch` subcommand. When neither `--group` nor `--repo` is specified, all repositories in the configuration are selected, and missing local repositories are cloned:

```bash
gitbatch clone
```

Clone a specific group:

```bash
gitbatch --group work clone
```

Preview clone commands only:

```bash
gitbatch --dry-run --group work clone
```

Behavior rules:

- Runs `git clone <url> <dir>` when the target directory does not exist.
- Runs `git clone --branch <branch> <url> <dir>` when `branch` is configured.
- Skips the target directory if it already exists and is a Git repository.
- Marks the operation as failed if the target directory already exists but is not a Git repository.

## 6. `status`: Check Status

Check the status of all repositories:

```bash
gitbatch status
```

Check the status of a specific repository:

```bash
gitbatch --repo api status
```

Current status output includes:

- Current branch
- Whether the working tree is clean
- Whether changes exist

## 7. `pull`: Batch Pull

Fast-forward only is used by default:

```bash
gitbatch pull
```

This is equivalent to running the following for each target repository:

```bash
git pull --ff-only <remote> <branch>
```

Where:

- `remote` comes from `settings.default_remote`, which defaults to `origin`.
- `branch` first uses the `branch` configured for the repository.
- If no `branch` is configured for the repository, the current branch is used.

Use rebase:

```bash
gitbatch pull --rebase
```

Equivalent to:

```bash
git pull --rebase <remote> <branch>
```

If the working tree has staged, unstaged, or untracked changes, `pull` skips that repository by default and prints a message.

## 8. Concurrency, Verbose Output, and Logs

Override concurrency:

```bash
gitbatch --parallel 8 --group work pull
```

Print verbose information:

```bash
gitbatch --verbose status
```

Write to a log file:

```bash
gitbatch --log-file ./gitbatch.log pull
```

The log includes commands, stdout, stderr, exit codes, and other details. Output and logs redact credentials embedded in URLs.

## 9. SSH and Credentials

`gitbatch` does not read, store, or host SSH private keys, tokens, or passwords. Authentication is handled by the local Git and SSH environment.

By default, it inherits the current environment, such as:

- `SSH_AUTH_SOCK`
- `~/.ssh/config`
- Git configuration from the current shell

If you really need to specify an SSH command, set it in the configuration:

```yaml
settings:
  git_ssh_command: "ssh -i ~/.ssh/id_ed25519"
```

This value is only passed to Git through the `GIT_SSH_COMMAND` environment variable.

## 10. Common Errors

### Configuration File Does Not Exist

If `--config` is not provided, the tool reads:

```text
~/.gitbatch/config.yaml
```

You can specify a path with `--config`:

```bash
gitbatch --config ./config.yaml list
```

### Duplicate Repo Name

Each `repos[]` `name` must be unique.

### Selected Repo Does Not Exist

If you run:

```bash
gitbatch --repo missing list
```

but `missing` is not in the configuration, the command fails with exit code `2`.

### Clone Target Directory Is Not a Git Repository

If the target directory already exists but is not a Git repository, `clone` marks the operation as failed. Handle that directory manually before running the command again.

### Pull Is Skipped

If a repository has uncommitted working-tree changes, `pull` skips it. Commit, stash, or clean the changes first.

## 11. Exit Codes

| Exit Code | Description |
|-----------|-------------|
| `0` | All target repositories succeeded or were safely skipped |
| `1` | At least one repository operation failed |
| `2` | Configuration error or command argument error |
| `130` | Interrupted by user |
