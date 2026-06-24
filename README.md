# gitbatch

`gitbatch` is a command-line tool for managing many Git repositories from one YAML configuration file. It can list configured repositories, clone missing workdirs, inspect status, pull updates, and sync existing workdirs with configured URLs and branches.

Languages: English | [中文](README.zh.md)

## Features

- Manage multiple Git repositories from a single YAML file.
- Auto-discover `./.gitbatch.yaml` in the current directory, with fallback to `~/.gitbatch/config.yaml`.
- Select repositories by `--group` and one or more `--repo` names.
- Run built-in `list`, `clone`, `status`, `pull`, and `sync` commands.
- Inherit `base_dir` from global settings, group settings, or repo-level overrides.
- Execute repository operations concurrently with configurable parallelism.
- Preview mutating operations with `--dry-run`.
- Print verbose details with `--verbose` or write them to `--log-file`.
- Invoke Git through argument lists without `shell=True`.
- Reuse the local Git and SSH environment; optionally pass `GIT_SSH_COMMAND` through configuration.

## Installation

For development use, install from the project root in editable mode:

```bash
python -m pip install -e .
```

Install test dependencies and run the test suite:

```bash
python -m pip install -e '.[test]'
pytest
```

Verify the CLI is available:

```bash
gitbatch --help
```

## Configuration

`gitbatch` resolves the configuration path in this order:

1. `--config <path>` when provided.
2. `./.gitbatch.yaml` in the current working directory, if present.
3. `~/.gitbatch/config.yaml`.

Only the exact local filename `.gitbatch.yaml` is auto-discovered. If that file exists but is invalid, the error is reported and `gitbatch` does not fall back to the global default.

Example:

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
    branch: main

  - name: web
    url: git@example.com:team/web.git
    group: work
    dir: frontend
    branch: develop

  - name: notes
    url: git@example.com:user/notes.git
    group: personal
    base_dir: ~/notes
```

Repository workdirs are resolved as `base_dir / dir`. `dir` defaults to `name`; repo-level `base_dir` overrides group-level `base_dir`, which overrides `settings.base_dir`.

See the [Usage Guide](docs/usage.md) for all fields, validation rules, inheritance behavior, and examples.

## Quick Start

List all configured repositories:

```bash
gitbatch list
```

Use a specific configuration file:

```bash
gitbatch --config ./config.yaml list
```

Clone all missing repositories:

```bash
gitbatch clone
```

Clone only one group:

```bash
gitbatch --group work clone
```

Check specific repositories:

```bash
gitbatch --repo api --repo web status
```

Pull one group with the default fast-forward-only mode:

```bash
gitbatch --group work pull
```

Pull with rebase:

```bash
gitbatch --group work pull --rebase
```

Sync existing workdirs after changing configured URLs or branches:

```bash
gitbatch sync --group work
```

Preview a mutating operation:

```bash
gitbatch --dry-run --group work clone
```

## Commands

### Global Options

| Option | Description |
|--------|-------------|
| `--config <path>` | Use a specific configuration file path |
| `--group <name>` | Select repositories in one group |
| `--repo <name>` | Select a repository by name; can be repeated |
| `--parallel <n>` | Override configured concurrency; must be greater than 0 |
| `--dry-run` | Report planned mutating actions without executing them |
| `--verbose` | Print detailed command output |
| `--log-file <path>` | Append detailed command output to a log file |

### Subcommands

| Command | Description |
|---------|-------------|
| `list` | List selected repositories from configuration |
| `clone` | Clone missing workdirs, skip existing Git repositories, fail on existing non-Git directories |
| `status` | Report current branch and working-tree state for selected Git repositories |
| `pull` | Run `git pull --ff-only <remote> <branch>` by default; supports `--rebase` |
| `sync` | Clone missing workdirs, reconcile `origin`, switch to configured branches when safe, then fast-forward pull |

`sync` also accepts command-local `--group`, `--repo`, `--parallel`, and `--dry-run` options, so both `gitbatch --group work sync` and `gitbatch sync --group work` are supported.

Detailed command behavior and troubleshooting are documented in [docs/usage.md](docs/usage.md).

## Maintainer Reading Guide

For code maintenance, read the layer README files closest to the code being changed:

- [Core package](src/gitbatch/README.md): CLI dispatch, configuration loading, repository selection, Git execution, reporting, and shared models.
- [Operations layer](src/gitbatch/operations/README.md): operation abstractions, concurrent runner behavior, and concrete `list` / `clone` / `status` / `pull` / `sync` logic.
- [Tests](tests/README.md): test file responsibilities, coverage intent, and where to add future tests.

## Security Notes

`gitbatch` does not read, store, or host SSH private keys, tokens, or passwords. It reuses the Git and SSH configuration from the current shell environment, such as `ssh-agent`, `~/.ssh/config`, Git config, and `SSH_AUTH_SOCK`.

The current version does not expose `gitbatch exec` and does not execute arbitrary shell commands. All Git invocations are executed through argument lists.

Output and log details redact credentials embedded in URLs.

## Exit Codes

| Exit Code | Description |
|-----------|-------------|
| `0` | All selected repositories succeeded or were safely skipped |
| `1` | At least one repository operation failed |
| `2` | Configuration error, selection error, or command argument error |
| `130` | Interrupted by user |
