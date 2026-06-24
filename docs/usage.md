# gitbatch Usage Guide

This guide explains how to configure and use `gitbatch` to manage multiple Git repositories in batches.

Languages: English | [中文](usage.zh.md)

User-visible terminal output currently uses English for most commands. Some `sync` operation messages are still Chinese because they reflect the current implementation.

## 1. Installation and Verification

Install from the project root in editable mode:

```bash
python -m pip install -e .
```

Verify the command is available:

```bash
gitbatch --help
```

Install test dependencies and run the test suite:

```bash
python -m pip install -e '.[test]'
pytest
```

## 2. Configuration File Resolution

`gitbatch` resolves the configuration path in this exact order:

1. `--config <path>` if provided. The path is used directly after path expansion.
2. `./.gitbatch.yaml` in the current working directory, if present.
3. `~/.gitbatch/config.yaml`.

Only `.gitbatch.yaml` is auto-discovered locally. Files such as `gitbatch.yaml` or `.gitbatch.yml` are ignored unless passed with `--config`.

If a local `.gitbatch.yaml` exists but cannot be read or contains invalid YAML, `gitbatch` reports that error and does not fall back to the global default.

Use `--verbose` to see which configuration file was loaded:

```bash
gitbatch --verbose list
```

## 3. Configuration Schema

### 3.1 Complete Example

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

### 3.2 `settings`

`settings` is optional. If omitted, defaults are used.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `base_dir` | string | `.` | Default parent directory for repositories |
| `default_remote` | string | `origin` | Remote name used by `pull` and `sync` |
| `parallel` | integer | `4` | Default number of concurrent repository workers; must be greater than 0 |
| `timeout` | integer | `300` | Timeout for one Git command, in seconds; must be greater than 0 |
| `git_ssh_command` | string | unset | Optional command passed to Git through `GIT_SSH_COMMAND` |

### 3.3 `groups`

`groups` is optional. It is an object keyed by group name. The current supported group setting is `base_dir`.

```yaml
groups:
  work:
    base_dir: ~/work-projects
```

A repo whose `group` is `work` inherits `~/work-projects` unless the repo defines its own `base_dir`.

### 3.4 `repos`

`repos` is required and must be a list. Each repo entry must be an object.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | Yes | Unique repository name used by `--repo` |
| `url` | string | Yes | Git remote URL |
| `group` | string | No | Repository group used by `--group` and group defaults |
| `dir` | string | No | Local directory name; defaults to `name` |
| `branch` | string | No | Target branch used by `clone`, `pull`, and `sync` |
| `base_dir` | string | No | Repo-specific parent directory override |

Repo names must be unique. A missing or duplicate name is a configuration error.

### 3.5 Path Expansion and Workdir Inheritance

Path fields expand `~`, environment variables, and relative paths. Relative paths are resolved from the process current working directory.

A repository workdir is:

```text
<resolved base_dir>/<dir>
```

The `base_dir` inheritance order is:

1. Repo-level `base_dir`.
2. Matching group-level `base_dir`.
3. `settings.base_dir`.

If `dir` is omitted, it defaults to `name`.

## 4. Selecting Repositories

By default, every configured repository is selected.

Select one group:

```bash
gitbatch --group work list
```

Select one repo:

```bash
gitbatch --repo api status
```

Select multiple repos:

```bash
gitbatch --repo api --repo web status
```

Combine group and repo selectors:

```bash
gitbatch --group work --repo api pull
```

When both selectors are used, the final selection must match both conditions. If any `--repo` name does not exist in the full configuration, the command exits with code `2` and prints `Repo not found: <name>`.

## 5. Global Options

| Option | Description |
|--------|-------------|
| `--config <path>` | Use a specific configuration file |
| `--group <name>` | Select repositories in one group |
| `--repo <name>` | Select a repository by name; can be repeated |
| `--parallel <n>` | Override `settings.parallel`; must be greater than 0 |
| `--dry-run` | Report planned mutating actions without executing them |
| `--verbose` | Print detailed command information |
| `--log-file <path>` | Append detailed command information to a log file |
| `-h`, `--help` | Show help |

Global options are normally placed before the subcommand:

```bash
gitbatch --group work --dry-run clone
```

The `sync` command also accepts command-local `--group`, `--repo`, `--parallel`, and `--dry-run` options:

```bash
gitbatch sync --group work --dry-run
```

## 6. `list`: List Configured Repositories

List all selected repositories from the configuration:

```bash
gitbatch list
```

Use a specific config file:

```bash
gitbatch --config ./config.yaml list
```

The current output reports each selected repo as a successful result. The message contains the repo name, URL, and resolved workdir.

Typical use cases:

- Confirm which configuration file is being loaded.
- Confirm selectors choose the expected repositories.
- Inspect resolved local paths before running `clone`, `pull`, or `sync`.

## 7. `clone`: Clone Missing Workdirs

Clone every selected repo whose workdir is missing:

```bash
gitbatch clone
```

Clone one group:

```bash
gitbatch --group work clone
```

Preview clone actions:

```bash
gitbatch --dry-run --group work clone
```

Behavior:

- Missing workdir: runs `git clone <url> <workdir>`.
- Missing workdir with configured `branch`: runs `git clone --branch <branch> <url> <workdir>`.
- Existing Git repository: skipped with `Target directory already exists`.
- Existing non-Git directory: failed with `Target directory is not a Git repository`.
- Dry-run: returns skipped results with `dry-run: would run clone` and does not run `git clone`.

## 8. `status`: Inspect Local State

Check all selected repositories:

```bash
gitbatch status
```

Check selected repositories:

```bash
gitbatch --repo api --repo web status
```

Behavior:

- Nonexistent or non-Git workdir: failed with `Target directory is not a Git repository`.
- Git workdir: runs `git rev-parse --abbrev-ref HEAD` and `git status --porcelain=v1 --branch`.
- Successful message format is `branch <branch>,working tree clean` or `branch <branch>,has changes`.

Use `--verbose` or `--log-file` if you need stdout/stderr details from the underlying Git commands.

## 9. `pull`: Pull Updates

By default, `pull` runs fast-forward-only pulls:

```bash
gitbatch pull
```

For each selected repository, it runs:

```bash
git pull --ff-only <remote> <branch>
```

Where:

- `remote` is `settings.default_remote` and defaults to `origin`.
- `branch` is the repo's configured `branch`.
- If no `branch` is configured, `gitbatch` reads the current branch with `git rev-parse --abbrev-ref HEAD`.

Use rebase mode:

```bash
gitbatch --group work pull --rebase
```

That runs:

```bash
git pull --rebase <remote> <branch>
```

Safety behavior:

- Nonexistent or non-Git workdir: failed.
- Dirty worktree from `git status --porcelain`: skipped with `Working tree has uncommitted changes`.
- Dry-run: skipped with `dry-run: would run pull` and does not run `git pull`.

## 10. `sync`: Reconcile Workdirs with Configuration

`sync` is useful after changing repo URLs or target branches in the configuration:

```bash
gitbatch sync --group work
```

Equivalent global-option form:

```bash
gitbatch --group work sync
```

Preview planned changes:

```bash
gitbatch sync --group work --dry-run
```

Per repository, `sync` does the following:

1. If the workdir is missing, clone it using the configured URL and optional branch.
2. If the workdir exists but is not a Git repository, fail that repo.
3. Read `origin` with `git remote get-url origin`.
4. If `origin` exists but differs from config, run `git remote set-url origin <url>`.
5. If `origin` is missing, run `git remote add origin <url>`.
6. Read the current branch with `git rev-parse --abbrev-ref HEAD`.
7. Choose the target branch from repo `branch`, or use the current branch if repo `branch` is omitted.
8. If the current branch differs from the target branch, check for a dirty worktree first.
9. If the target local branch exists, run `git switch <branch>`.
10. Otherwise, if `<remote>/<branch>` exists, run `git switch -c <branch> --track <remote>/<branch>`.
11. Check for a dirty worktree again before pulling.
12. Run `git pull --ff-only <remote> <branch>`.

Safety behavior:

- Dirty worktree before branch switching: skipped, no checkout is forced.
- Dirty worktree before pulling: skipped.
- Missing remote branch: failed.
- Pull failure, including non-fast-forward failure: failed.
- Dry-run records planned mutating commands and does not run clone, remote add/set-url, switch, or pull.

`sync` never force-checkouts and never discards local changes.

## 11. Concurrency

Operations that act per repository use a thread pool. The default concurrency comes from `settings.parallel`.

Override it for one command:

```bash
gitbatch --parallel 8 --group work pull
```

The value must be greater than 0. A failure in one repository does not cancel other repositories.

## 12. Verbose Output and Logs

Print detailed command information to the terminal:

```bash
gitbatch --verbose status
```

Write detailed command information to a log file:

```bash
gitbatch --log-file ./gitbatch.log pull
```

Verbose/log details include:

- Git command arguments.
- Return code.
- stdout.
- stderr.

Credentials embedded in URLs are redacted before output or logging.

## 13. Dry Run

Use `--dry-run` to preview mutating operations:

```bash
gitbatch --dry-run clone
gitbatch --dry-run pull
gitbatch sync --dry-run --group work
```

Dry-run returns skipped results for planned mutating actions. It is intended for `clone`, `pull`, and `sync`; `list` and `status` are already read-only.

## 14. SSH and Credentials

`gitbatch` does not read, store, generate, or host SSH private keys, tokens, or passwords. Authentication is handled by your local Git and SSH environment.

It inherits environment and Git/SSH configuration such as:

- `SSH_AUTH_SOCK`.
- `ssh-agent`.
- `~/.ssh/config`.
- Git configuration visible to the current shell.

If needed, configure an SSH command:

```yaml
settings:
  git_ssh_command: "ssh -i ~/.ssh/id_ed25519"
```

That value is passed only through the `GIT_SSH_COMMAND` environment variable.

The current version does not expose `gitbatch exec` and does not run arbitrary shell commands.

## 15. Common Workflows

### Bootstrap a workspace

```bash
gitbatch --config ./team.yaml list
gitbatch --config ./team.yaml --dry-run clone
gitbatch --config ./team.yaml clone
```

### Update all work repositories safely

```bash
gitbatch --group work status
gitbatch --group work pull
```

### Change remotes or target branches in config

1. Edit the repo `url` or `branch` in the YAML file.
2. Preview the sync:

   ```bash
   gitbatch sync --group work --dry-run
   ```

3. Run the sync:

   ```bash
   gitbatch sync --group work
   ```

### Diagnose a failing command

```bash
gitbatch --verbose --repo api pull
gitbatch --log-file ./gitbatch.log --repo api pull
```

## 16. Troubleshooting

### Configuration file does not exist

If neither `--config` nor local `.gitbatch.yaml` is present, `gitbatch` tries `~/.gitbatch/config.yaml`. Create that file or pass `--config`.

### Invalid local `.gitbatch.yaml`

A local `.gitbatch.yaml` takes precedence. If it is invalid, fix or remove it; `gitbatch` will not silently fall back to the global file.

### `Repo not found`

The name passed to `--repo` must match a `repos[].name` entry exactly.

### Target directory is not a Git repository

`clone`, `status`, `pull`, and `sync` treat an existing non-Git directory as a failure. Move, remove, or convert the directory manually before retrying.

### Pull is skipped

`pull` skips repositories with staged, unstaged, or untracked changes. Commit, stash, or clean the worktree before pulling.

### Sync skips branch switching or pulling

`sync` skips when a dirty worktree could make switching or pulling unsafe. Clean or stash local changes first.

### Remote branch is missing

If `sync` needs to switch to a configured branch and neither a local branch nor `<remote>/<branch>` exists, the repo fails. Fetch or create the branch before retrying.

## 17. Exit Codes

| Exit Code | Description |
|-----------|-------------|
| `0` | All selected repositories succeeded or were safely skipped |
| `1` | At least one repository operation failed |
| `2` | Configuration error, selection error, or command argument error |
| `130` | Interrupted by user |
