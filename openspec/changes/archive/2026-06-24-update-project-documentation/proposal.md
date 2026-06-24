## Why

The project documentation has lagged behind the current implementation: the CLI now supports local config discovery, grouped list output, `sync`, and several safety behaviors that are either missing, too brief, or inconsistently described. Updating and organizing the documentation now will make the tool easier to adopt and reduce confusion for users and maintainers.

## What Changes

- Expand user-facing usage documentation with detailed installation, configuration, command, workflow, dry-run, logging, and troubleshooting guidance.
- Align README, Chinese README, design documentation, and layer README files with the actual current CLI and operation behavior.
- Document the exact configuration discovery order, configuration inheritance rules, repository selection behavior, command options, exit codes, and safety constraints.
- Ensure English and Chinese documentation stay paired where project rules require translated OpenSpec documents.
- No runtime behavior, public CLI API, or dependency changes are intended.

## Capabilities

### New Capabilities
- `user-documentation`: Covers end-user documentation requirements for installation, configuration, command usage, operational safety, troubleshooting, and bilingual review material.

### Modified Capabilities
- `layer-readme-documentation`: Align existing maintainer/layer README documentation requirements with the current `sync` operation, CLI dispatch behavior, and operation exports.

## Impact

- Affected documentation: `README.md`, `README.zh.md`, `DESIGN.md`, existing or new files under `docs/`, `src/gitbatch/README.md`, `src/gitbatch/operations/README.md`, `tests/README.md`, and OpenSpec change artifacts.
- Affected specs: new `user-documentation` spec plus a delta for `layer-readme-documentation`.
- No changes to Python runtime behavior, CLI command semantics, package dependencies, or Git execution logic are expected.
