## Context

The current implementation already includes the core command set (`list`, `clone`, `status`, `pull`, and `sync`), local `.gitbatch.yaml` discovery, group-level `base_dir` inheritance, grouped list output, concurrent operation execution, dry-run behavior, verbose/log-file reporting, credential redaction, and safe Git invocation through argument lists. Documentation exists in the root README files, the design document, and layer README files, but parts are incomplete, outdated, or too brief for end users.

This change is documentation-only. It must describe the implemented behavior accurately without changing Python code, CLI semantics, tests, or dependencies. Project rules require OpenSpec documentation updates to include a Chinese translation file with a `.zh.md` suffix.

## Goals / Non-Goals

**Goals:**

- Make the root README files useful as a concise entry point while moving detailed command usage into dedicated usage documentation.
- Document the actual configuration discovery, field validation, inheritance, repository selection, command behavior, dry-run behavior, logging behavior, exit codes, and safe-skip rules.
- Keep English and Chinese user documentation aligned enough for users to review either version.
- Refresh maintainer-facing layer README content so it matches current files and operation registration.
- Preserve current runtime behavior and use existing tests only to confirm the documentation change did not alter code behavior.

**Non-Goals:**

- No new CLI commands, options, config fields, or output formats.
- No implementation refactor of `cli.py`, `config.py`, operation classes, reporter, or tests.
- No automatic generation of documentation from Click help or OpenSpec specs.
- No change to the project language policy for user-visible runtime messages.

## Decisions

### Keep README files as entry points and use dedicated usage docs for details

The README files will keep installation, feature summary, quick start, command tables, security notes, and links to detailed usage docs. Detailed examples and troubleshooting will live in dedicated usage documentation so the README stays readable.

Alternative considered: put all usage details directly in `README.md` and `README.zh.md`. This was rejected because command examples, safety behavior, configuration inheritance, and troubleshooting would make the README too long and harder to scan.

### Document implementation behavior as the source of truth

Documentation will be written from the current code and tests rather than from older design intentions. For example, the docs must reflect that `sync` is implemented, `exec` is unavailable, only `.gitbatch.yaml` is auto-discovered locally, and `sync` accepts command-local `--group`, `--repo`, `--parallel`, and `--dry-run` overrides.

Alternative considered: update docs from existing design text first. This was rejected because parts of the existing design document still describe planned behavior or older language/output assumptions.

### Keep documentation-only validation lightweight

The implementation phase should verify changed docs and run the existing test suite, but it should not add documentation tests unless a real behavior change is introduced.

Alternative considered: add a docs consistency test that checks command names or README links. This was rejected for this change because the goal is content cleanup and richer usage guidance, not adding a new validation framework.

### Provide paired Chinese OpenSpec artifacts

For every OpenSpec artifact created or updated in this change, a corresponding `.zh.md` translation will be added for review. The English artifact remains the canonical file used by OpenSpec commands, while the Chinese file supports the project review workflow.

Alternative considered: only translate final user docs. This was rejected because the project-level instruction explicitly applies to OpenSpec documentation.

## Risks / Trade-offs

- Documentation may drift again as CLI behavior evolves → Mitigation: include maintainer guidance that docs should be updated with CLI/config/operation changes.
- English and Chinese docs may become inconsistent → Mitigation: update both in the same task and keep examples structurally parallel.
- Existing design document may contain roadmap-style content that users mistake for implemented behavior → Mitigation: clearly separate current behavior from future extension ideas and remove or reword outdated claims.
- Documentation-only changes can still accidentally include generated artifacts or unrelated edits → Mitigation: review the diff before completion and run tests to confirm no runtime changes were introduced.
