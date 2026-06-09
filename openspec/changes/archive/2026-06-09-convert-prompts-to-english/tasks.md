## 1. CLI Output Strings

- [x] 1.1 Replace reporter status labels, summary text, and verbose/log labels with English.
- [x] 1.2 Replace configuration and repository selection error messages with English.
- [x] 1.3 Replace CLI interrupt message and built-in operation descriptions with English.
- [x] 1.4 Replace clone, pull, and status operation result messages with English.

## 2. Tests and Documentation

- [x] 2.1 Update tests that assert user-visible strings to expect English output.
- [x] 2.2 Update README.md and docs/usage.md to state that user-visible output uses English by default.
- [x] 2.3 Update README.zh.md and docs/usage.zh.md to describe the new English default behavior in Chinese.

## 3. Verification

- [x] 3.1 Run the test suite and fix any remaining output expectation failures.
- [x] 3.2 Run representative CLI commands to confirm English output for list, clone, status, pull, and error paths.
