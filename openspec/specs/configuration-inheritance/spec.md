# configuration-inheritance Specification

## Requirements

### Requirement: Group-level settings
The system SHALL allow configuration files to define group-level `base_dir` settings keyed by group name.

#### Scenario: Repo inherits settings from matching group
- **WHEN** a repo has `group: work` and the configuration defines settings for group `work`
- **THEN** the repo uses the group-level settings for fields not set on the repo itself

#### Scenario: Repo without matching group uses global settings
- **WHEN** a repo has no group or its group has no group-level settings
- **THEN** the repo uses global settings for fields not set on the repo itself

### Requirement: Configuration precedence
The system SHALL resolve effective repo configuration using repo-level settings first, group-level settings second, and global settings last.

#### Scenario: Repo setting overrides group and global settings
- **WHEN** the same setting is defined globally, for the repo group, and on the repo itself
- **THEN** the repo-level value is used for that repo

#### Scenario: Group setting overrides global setting
- **WHEN** a repo belongs to a group with a setting and the repo does not define that setting
- **THEN** the group-level value is used instead of the global value

#### Scenario: Missing repo and group settings fall back globally
- **WHEN** a setting is not defined on the repo or its group
- **THEN** the global setting value is used

### Requirement: Backward-compatible configuration
The system SHALL continue accepting existing configuration files that only define global settings and repos.

#### Scenario: Existing config without groups
- **WHEN** a configuration file does not include a top-level `groups` block
- **THEN** the config parses successfully with the same effective repo configuration as before
