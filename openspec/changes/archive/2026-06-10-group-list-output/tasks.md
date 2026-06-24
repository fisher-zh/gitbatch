## 1. Discover Current List Flow

- [x] 1.1 Locate the `gitbatch list` command handler and current output formatting code
- [x] 1.2 Identify existing repository selection code used by list, including `--group` and `--repo` filters
- [x] 1.3 Review current list-related tests and fixtures for expected output patterns

## 2. Implement Grouped Rendering

- [x] 2.1 Add list output grouping by normalized repository `group` value after repository selection
- [x] 2.2 Preserve first-appearance group order and configuration order within each group
- [x] 2.3 Route missing or empty group values into a stable `Ungrouped` block
- [x] 2.4 Render clear group headings with repository rows that retain repository name and local path or directory information

## 3. Test Behavior

- [x] 3.1 Add or update tests for multiple configured groups in `gitbatch list`
- [x] 3.2 Add or update tests for ungrouped repositories
- [x] 3.3 Add or update tests for grouped output after `--group` selection
- [x] 3.4 Add or update tests for grouped output after multiple `--repo` selections across groups

## 4. Validate

- [x] 4.1 Run the relevant automated test suite
- [x] 4.2 Manually run `gitbatch list` against a sample config with grouped and ungrouped repositories
- [x] 4.3 Confirm OpenSpec status reports the change as ready for implementation or completion
