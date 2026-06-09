## MODIFIED Requirements

### Requirement: English default terminal output
The system SHALL use English for user-visible terminal prompts, statuses, summaries, and errors by default.

**Before**: The system used simplified Chinese for user-visible terminal prompts, statuses, summaries, and errors by default.

#### Scenario: Print operation summary
- **WHEN** a batch operation completes
- **THEN** the terminal output includes an English summary such as success, skipped, and failed counts