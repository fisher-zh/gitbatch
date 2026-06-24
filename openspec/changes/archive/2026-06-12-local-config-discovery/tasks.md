## 1. Config resolution

- [x] 1.1 In `src/gitbatch/config.py`, define `LOCAL_CONFIG_FILENAME = ".gitbatch.yaml"` as a module-level constant.
- [x] 1.2 Add `resolve_config_path(explicit: Path | None, cwd: Path | None = None) -> Path` that returns the explicit path if provided, otherwise returns `<cwd>/.gitbatch.yaml` when it exists, otherwise returns `DEFAULT_CONFIG_PATH`. `cwd` defaults to `Path.cwd()`.
- [x] 1.3 Update `load_config(path: str | Path | None = None)` to call `resolve_config_path` instead of doing the `path or DEFAULT_CONFIG_PATH` substitution inline.
- [x] 1.4 Verify error semantics: an invalid YAML / unreadable file at the discovered local `.gitbatch.yaml` path raises `ConfigError` referencing that local path (no fall-through to the default). Add a comment only if the behavior is non-obvious to a future reader.

## 2. CLI wiring

- [x] 2.1 Confirm `--config` in `src/gitbatch/cli.py` keeps `default=None` (no embedded literal default path).
- [x] 2.2 Ensure `build_context` continues to pass `options["config_path"]` straight into `load_config` so the CLI does not re-implement resolution.
- [x] 2.3 When `verbose` is on, emit a single line indicating the resolved config path (e.g. via `Reporter` or a `click.echo` at startup). Keep quiet mode silent.

## 3. Tests

- [x] 3.1 Add a unit test for `resolve_config_path`: explicit path wins even when `./.gitbatch.yaml` exists.
- [x] 3.2 Add a unit test: `./.gitbatch.yaml` in CWD is discovered and returned.
- [x] 3.3 Add a unit test: variants like `./gitbatch.yaml` (no leading dot) are NOT discovered — fallback to `DEFAULT_CONFIG_PATH`.
- [x] 3.4 Add a unit test: no local match falls back to `DEFAULT_CONFIG_PATH`.
- [x] 3.5 Add an integration-style test for `load_config`: place a valid `.gitbatch.yaml` in a temp CWD and confirm its repos are loaded.
- [x] 3.6 Add an integration-style test: a malformed local `.gitbatch.yaml` raises `ConfigError` referencing the local path; the global default is NOT consulted (assert via mock or by setting up the default path to also be invalid in a different way).
- [x] 3.7 Run `pytest` and confirm the existing default-path test still passes (no `.gitbatch.yaml` in the test CWD).

## 4. Docs and translations

- [x] 4.1 Update `README.md` "Configuration" / usage section to describe local discovery (`./.gitbatch.yaml`) and the precedence rules.
- [x] 4.2 Mirror the change into `README.zh.md`.
- [x] 4.3 Update `DESIGN.md` if it references the old single-path resolution.
- [x] 4.4 Per project rule (`.claude/rules/spec-translation.md`), add `openspec/specs/config-management/spec.zh.md` and `openspec/specs/cli-dispatch/spec.zh.md` translations alongside the English specs once they are updated by archive.
- [x] 4.5 Add a short "Local config discovery" line to release notes / CHANGELOG if one exists in the repo.

## 5. Verification

- [x] 5.1 Manually run `gitbatch list` in a temp directory with only `.gitbatch.yaml` present and confirm it loads that file (use `--verbose` to see the resolved path).
- [x] 5.2 Manually run `gitbatch list` in a temp directory with no `.gitbatch.yaml` and confirm it falls back to `~/.gitbatch/config.yaml` (or errors with the existing message if absent).
- [x] 5.3 Manually run `gitbatch --config ./other.yaml list` with both `./other.yaml` and `./.gitbatch.yaml` present and confirm `./other.yaml` is used.
- [x] 5.4 Run `openspec validate local-config-discovery --strict` before archiving.
