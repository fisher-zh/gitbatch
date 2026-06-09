## 1. Documentation Rules

- [x] 1.1 Confirm the final layer README section template: responsibility, non-responsibility, key files, core flow, extension and maintenance rules, and reading guidance.
- [x] 1.2 Define the coverage rule for business-logic directories and explicitly exclude cache, generated, and build-output directories.

## 2. Layer README Files

- [x] 2.1 Add `src/gitbatch/README.md` documenting the core package layer, key modules, CLI-to-operation flow, and maintenance boundaries.
- [x] 2.2 Add `src/gitbatch/operations/README.md` documenting the operation abstraction, runner coordination, concrete operation files, and extension rules.
- [x] 2.3 Add `tests/README.md` documenting test file responsibilities, coverage intent, and where future tests should be added.

## 3. Entry Points and Consistency

- [x] 3.1 Update the top-level documentation only if needed to point maintainers to the new layer README files.
- [x] 3.2 Ensure every new README follows Simplified Chinese prose with English identifiers, paths, commands, warnings, and error messages preserved.
- [x] 3.3 Check that the new documentation describes current behavior only and does not claim runtime changes or unimplemented features.

## 4. Verification

- [x] 4.1 Verify the expected README files exist in all scoped business-logic directories.
- [x] 4.2 Review Markdown headings for consistent structure across all layer README files.
- [x] 4.3 Run the existing test suite or an appropriate smoke check to confirm no code behavior changed unexpectedly.
