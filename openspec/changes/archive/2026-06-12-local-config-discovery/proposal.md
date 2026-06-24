## Why

Today gitbatch always loads its configuration from a single fixed path (default `~/.gitbatch/config.yaml`, or whatever `--config` provides). When a user maintains multiple working directories that each need their own repo set, they have to remember to pass `--config ./config.yaml` every time. The natural workflow is to `cd` into a project folder and just run `gitbatch list` / `gitbatch pull` and have it pick up that folder's own config — like how `git`, `npm`, and `pre-commit` discover local config files.

## What Changes

- When `--config` is not provided, gitbatch SHALL first look for `./.gitbatch.yaml` in the current working directory and use it if it exists.
- If `./.gitbatch.yaml` is not found, behavior is unchanged: the global default path (`~/.gitbatch/config.yaml`) is used.
- An explicit `--config <path>` SHALL still take absolute precedence and skip discovery (existing behavior preserved).
- `gitbatch list` / verbose output SHOULD make it clear which config file was actually loaded so users can debug surprises.

Final precedence: `--config <path>` > `./.gitbatch.yaml` > `~/.gitbatch/config.yaml`.

## Capabilities

### New Capabilities
<!-- none -->

### Modified Capabilities
- `config-management`: Configuration loading gains a CWD-first discovery step (`./.gitbatch.yaml`) before falling back to the default path.
- `cli-dispatch`: The default value of `--config` is no longer a hard-coded path; the CLI delegates resolution to the config-management layer.

## Impact

- Affected code: `src/gitbatch/config.py` (`load_config`, default-path handling), `src/gitbatch/cli.py` (default `--config` wiring).
- Affected docs: `README.md`, `README.zh.md`, `DESIGN.md`, and the `config-management` / `cli-dispatch` specs (plus their `.zh.md` translations per project rule).
- Affected tests: `tests/` config-loading tests gain coverage for CWD discovery, precedence, and fallback.
- No new dependencies. No breaking change for users who already pass `--config` or rely on `~/.gitbatch/config.yaml`; users who happen to have a file named `.gitbatch.yaml` in CWD will see new pickup behavior — called out in release notes.
