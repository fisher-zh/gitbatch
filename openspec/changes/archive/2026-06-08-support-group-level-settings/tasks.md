## 1. Configuration Model

- [x] 1.1 Add a model for partial group-level settings that can hold optional inheritable fields.
- [x] 1.2 Extend the top-level config model to store group settings by group name.

## 2. Configuration Parsing

- [x] 2.1 Parse the optional top-level `groups` block and validate group settings fields.
- [x] 2.2 Resolve each repo using precedence repo-level settings > matching group settings > global settings.
- [x] 2.3 Preserve existing behavior when `groups` is omitted or a repo has no matching group settings.

## 3. Documentation

- [x] 3.1 Update configuration examples to show group-level settings.
- [x] 3.2 Document the three-level precedence rule and fallback behavior.

## 4. Tests

- [x] 4.1 Add tests for repo inheritance from matching group settings.
- [x] 4.2 Add tests for repo-level overrides over group and global settings.
- [x] 4.3 Add tests for backward compatibility when no `groups` block is present.
