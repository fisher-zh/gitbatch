## 1. Documentation inventory

- [x] 1.1 Review current CLI, config, operation, reporter, and test behavior that user documentation must describe
- [x] 1.2 Review existing README, design, usage, source-layer README, operation-layer README, and test-layer README content for outdated or missing behavior

## 2. User documentation updates

- [x] 2.1 Update `README.md` as the English project entry point with accurate features, quick start, command summary, safety notes, exit codes, and links to detailed usage docs
- [x] 2.2 Update `README.zh.md` with matching Chinese project entry content
- [x] 2.3 Create or update detailed English usage documentation covering installation, config discovery, config schema, inheritance, repository selection, commands, dry-run, logging, exit codes, workflows, and troubleshooting
- [x] 2.4 Create or update the matching Chinese usage documentation with equivalent examples and safety behavior

## 3. Maintainer documentation updates

- [x] 3.1 Update `DESIGN.md` so current implemented behavior is separated from future extension ideas and stale command/output claims are corrected
- [x] 3.2 Update `src/gitbatch/README.md` to reflect current CLI dispatch, config resolution, operation registration, and `sync` command handling
- [x] 3.3 Update `src/gitbatch/operations/README.md` to reflect the current operation set, `sync` behavior, runner usage, dry-run conventions, and maintenance rules
- [x] 3.4 Update `tests/README.md` so test file responsibilities include current CLI/config/sync coverage

## 4. Validation

- [x] 4.1 Review the final documentation diff for English/Chinese consistency and absence of unrelated runtime changes
- [x] 4.2 Run the existing test suite to confirm documentation work did not change runtime behavior
- [x] 4.3 Run `openspec status --change update-project-documentation` and confirm the change is ready to apply or archive after implementation
