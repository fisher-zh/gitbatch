## Context

`gitbatch` currently loads configuration via `load_config(path)` in `src/gitbatch/config.py`. The CLI (`src/gitbatch/cli.py`) wires `--config` with `default=None`, and `load_config` falls back to a hard-coded `DEFAULT_CONFIG_PATH = Path("~/.gitbatch/config.yaml")` when no path is given.

The user maintains several working folders, each backed by a different set of repositories. Today they must explicitly pass `--config ./config.yaml` (or symlink/swap the global file) every time they switch folders. This is friction the tool can absorb by following the convention established by tools like `git`, `pre-commit`, `npm`, and `pyproject.toml`-based tooling: prefer a file in the current working directory when one exists.

Constraints:
- Backwards compatibility: existing users who already use `--config` or `~/.gitbatch/config.yaml` must see no behavior change.
- The change is small and self-contained — it touches only config resolution and one CLI default. It is captured here mostly to lock the discovery rules (filename, precedence, error semantics) before coding.

## Goals / Non-Goals

**Goals:**
- Run `gitbatch <cmd>` inside a project folder and have it use that folder's `./.gitbatch.yaml` when present.
- Keep `--config <path>` as the unambiguous override that skips all discovery.
- Keep the global default (`~/.gitbatch/config.yaml`) as the fallback when no local file is found, so the no-folder-config case is unchanged.
- Make it easy to see *which* config was actually loaded (verbose / startup line) to avoid silent surprises.
- Use a single, fixed local filename so behavior is predictable and easy to document.

**Non-Goals:**
- Walking up the directory tree to find a config in an ancestor folder (`git`-style upward search). Out of scope; only CWD itself is checked. Can be added later if requested.
- Merging local config with the global default. The first config that resolves wins; configs are not layered.
- Per-subdirectory config discovery during a single run. One config is resolved at startup and used throughout.
- Supporting multiple local filename variants (`gitbatch.yaml`, `.yml`, etc.). One name only — see below.
- Changing the schema, defaults, or validation rules of the config file itself.

## Decisions

### Local discovery filename
Single fixed name: **`.gitbatch.yaml`** in the current working directory.

Rationale: the user explicitly asked for one filename, not a list. Picking a single name removes ambiguity ("which one wins?"), keeps the spec short, and matches the "hidden config dotfile" convention (`.eslintrc`, `.prettierrc`, `.editorconfig`, `.pre-commit-config.yaml`) which is appropriate for a tool-specific file living next to user project files.

Alternatives considered:
- A list of four candidates (`gitbatch.yaml`, `gitbatch.yml`, `.gitbatch.yaml`, `.gitbatch.yml`): more permissive but ambiguous when multiple exist; user explicitly preferred one name.
- Visible `gitbatch.yaml`: aligns with `pyproject.toml` style, but the user chose the dotfile form. Honor that.

### Precedence
1. `--config <path>` (explicit) — used as-is. No discovery, no fallback.
2. `./.gitbatch.yaml` in CWD — used if present.
3. Global default (`~/.gitbatch/config.yaml`) — used only if no CWD match.

Rationale: explicit beats implicit; local beats global. This matches the user's stated mental model ("if I'm in this folder, use this folder's config").

### Error semantics
- `--config <explicit-path>` that does not exist: `ConfigError` with exit code 2 (existing behavior, unchanged).
- No `./.gitbatch.yaml` AND default does not exist: `ConfigError` referencing the default path (existing behavior, unchanged — message stays identical to avoid breaking users who grep for it).
- `./.gitbatch.yaml` exists but is unreadable / invalid YAML: surface the error for *that* file. Do NOT silently fall through to the global default — that would hide real bugs. The user clearly intended to use the local file by placing it there.

### Where discovery lives
Add a small helper `resolve_config_path(explicit: Path | None, cwd: Path | None = None) -> Path` in `config.py`. `load_config` calls it. The CLI passes `cwd=Path.cwd()` (or relies on the helper's default). Keeping discovery in `config.py` (not `cli.py`) means library callers and tests get the same behavior, and the CLI layer stays thin.

The CLI's `--config` option default stays `None` (it already is); the CLI does not embed `~/.gitbatch/config.yaml` as a literal default — that string lives in one place, `config.py`. Define a sibling constant `LOCAL_CONFIG_FILENAME = ".gitbatch.yaml"` in `config.py` for the local discovery name.

### Visibility
When `verbose` is on, `Reporter` (or a one-line `click.echo` at startup) prints `Loaded config: <resolved-path>`. This costs almost nothing and turns "why is it picking *that* file?" into a one-line diagnosis. Quiet mode stays quiet.

## Risks / Trade-offs

- **Risk**: A user already has a `.gitbatch.yaml` in some working directory (e.g. test fixture, an unrelated project) and gets surprise pickup. → **Mitigation**: the dotfile name is gitbatch-specific so accidental collisions are unlikely; verbose mode prints the resolved path; release notes call out the new discovery behavior so users can rename if needed.
- **Risk**: A malformed local `.gitbatch.yaml` now hard-fails where the user previously got their global config. → **Mitigation**: this is the right behavior (intent is clear from the file's presence) and matches how `git` treats a broken local `.git/config`. Documented in the spec scenario.
- **Trade-off**: We do not walk up the directory tree. Users who run `gitbatch` from a subdirectory of their project still need to be at the project root, or pass `--config`. Acceptable for v1; can add upward search later without breaking the contract (CWD match would still win).
- **Trade-off**: Single filename means a user who happens to have written `gitbatch.yaml` (no leading dot) will silently fall through to the global default. Acceptable: the rule is one name, documented; verbose mode makes the resolution visible.
