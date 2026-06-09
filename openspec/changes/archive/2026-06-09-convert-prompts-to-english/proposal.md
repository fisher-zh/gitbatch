## Why

The current CLI user-visible output is in Simplified Chinese by default, which feels unnatural for this developer-oriented Git tool and conflicts with the existing English-first README and usage documentation. Switching prompts, statuses, summaries, and errors to English makes the CLI experience more consistent for a broader developer audience.

## What Changes

- Change default user-visible terminal output from Simplified Chinese to English.
- Update operation descriptions, per-repository messages, status labels, summaries, detailed verbose/log labels, configuration errors, selection errors, and interrupt messages to English.
- Update tests and English documentation to reflect English default output.
- Keep Chinese documentation as a localized translation, but describe the product behavior as English by default.

## Capabilities

### New Capabilities

- None.

### Modified Capabilities

- `result-reporting`: Default terminal prompts, statuses, summaries, and errors will be English instead of Simplified Chinese.

## Impact

- Affected code: `src/gitbatch/reporter.py`, `src/gitbatch/config.py`, `src/gitbatch/repo.py`, `src/gitbatch/cli.py`, and built-in operation modules under `src/gitbatch/operations/`.
- Affected tests: assertions that currently expect Chinese output or messages.
- Affected docs: README and usage documentation describing the default output language.
- No dependency, API, or configuration format changes.
