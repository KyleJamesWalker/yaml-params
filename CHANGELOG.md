# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.1] - 2025-12-22

### Added
- Add `output_dests` input parameter to support exporting to multiple destinations
  - Export to `GITHUB_ENV` (environment variables) - default behavior
  - Export to `GITHUB_OUTPUT` (step outputs) - provides a `results` JSON output containing all exported variables
  - Export to both destinations simultaneously
  - Access step outputs using `fromJSON(steps.<step-id>.outputs.results).<key>` syntax
  - See README for usage examples

### Changed
- Fix Codecov Setup
- Bump actions/checkout from 4 to 6
- Bump actions/setup-python from 5 to 6
- Bump codecov/codecov-action from 4 to 5

## [1.0.0] - 2025-12-22

### Added
- Initial version
