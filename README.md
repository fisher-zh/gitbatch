# gitbatch

`gitbatch` is a command-line tool for developers to manage multiple Git repositories in batches from a single YAML configuration file. The current version supports listing repositories, batch cloning, checking status, and batch pulling.

Languages: English | [中文](README.zh.md)

## Features

- Configure multiple Git repositories in one YAML file
- Select target repositories by `group` or `repo name`
- Built-in `list`, `clone`, `status`, and `pull` commands
- `clone` skips existing Git repositories by default
- `pull` uses `git pull --ff-only` by default and skips repositories with uncommitted working-tree changes
- Calls `subprocess` with argument lists and does not use `shell=True`
- Inherits the local Git, SSH, and shell environment by default
- Optionally passes a custom SSH command through `GIT_SSH_COMMAND`
- Supports concurrent execution, dry-run, verbose output, and log files
- User-visible output uses English by default

## Installation

For development, install in editable mode:

```bash
python -m pip install -e .
```

Install test dependencies:

```bash
python -m pip install -e '.[test]'
```

Run tests:

```bash
pytest
```

## Configuration File

Default configuration path:

```text
~/.gitbatch/config.yaml
```

Example configuration:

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
  - name: repo1
    url: git@example.com:org/repo1.git
    group: work
    dir: repo1
    branch: main

  - name: repo2
    url: git@example.com:org/repo2.git
    group: work
    dir: repo2
    branch: develop

  - name: dotfiles
    url: git@example.com:user/dotfiles.git
    group: personal
    base_dir: ~/dotfiles
```

## Quick Start

List all repositories:

```bash
gitbatch list
```

Use a specific configuration file:

```bash
gitbatch --config ./config.yaml list
```

Clone all missing repositories from the configuration:

```bash
gitbatch clone
```

Clone by group:

```bash
gitbatch --group work clone
```

Check the status of a specific repository:

```bash
gitbatch --repo repo1 status
```

Pull repositories in batches:

```bash
gitbatch --group work pull
```

Pull with rebase:

```bash
gitbatch --group work pull --rebase
```

Preview the operations without executing them:

```bash
gitbatch --dry-run --group work clone
```

For more details, see the [Usage Guide](docs/usage.md).

## Maintainer Reading Guide

For code maintenance, read the layer README files closest to the code being changed:

- [Core package](src/gitbatch/README.md): CLI dispatch, configuration loading, repository selection, Git execution, reporting, and shared models.
- [Operations layer](src/gitbatch/operations/README.md): operation abstractions, concurrent runner behavior, and concrete `list` / `clone` / `status` / `pull` logic.
- [Tests](tests/README.md): test file responsibilities, coverage intent, and where to add future tests.

## Commands

### Global Options

| Option | Description |
|--------|-------------|
| `--config <path>` | Specify the configuration file path. Defaults to `~/.gitbatch/config.yaml` |
| `--group <name>` | Select only repositories in the specified group |
| `--repo <name>` | Select only the specified repository. Can be repeated |
| `--parallel <n>` | Override the configured concurrency. Must be greater than 0 |
| `--dry-run` | Show the operations that would be executed without running Git commands |
| `--verbose` | Print detailed execution information |
| `--log-file <path>` | Write detailed execution information to a log file |

### Subcommands

| Command | Description |
|---------|-------------|
| `list` | List repositories from the configuration |
| `clone` | Clone missing repositories and skip existing Git repositories |
| `status` | Check local repository status |
| `pull` | Pull repositories. Defaults to `--ff-only` |

## Security Notes

`gitbatch` does not read, store, or host SSH private keys, tokens, or passwords. It reuses the Git and SSH configuration from the current shell environment, such as `ssh-agent`, `~/.ssh/config`, and `SSH_AUTH_SOCK`.

The current version does not expose `gitbatch exec` and does not execute arbitrary shell commands. All Git invocations are executed through argument lists.

## Exit Codes

| Exit Code | Description |
|-----------|-------------|
| `0` | All target repositories succeeded or were safely skipped |
| `1` | At least one repository operation failed |
| `2` | Configuration error or command argument error |
| `130` | Interrupted by user |
