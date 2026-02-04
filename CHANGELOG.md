# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-02-05

### Added

- Initial implementation of lumancard CLI tool
- Command `lcard init` - Initialize lumancard root directory with 0 card
- Command `lcard new` - Create new cards with optional body and links
- Command `lcard get` - Display full content of a card
- Command `lcard ls` - List first-level cards or show specific card metadata
- Command `lcard append` - Append content and links to existing cards
- Support for hierarchical card IDs (1, 1.1, 1.1.1, 1.1a)
- Card format validation (only first line `# id title` is validated)
- **Sequence compression display** - Consecutive cards with same/inherited title are compressed (e.g., `1a-c: Title`)
- **Title inheritance** - Cards without title inherit from most recent titled card
- Comprehensive test suite (90 tests including system tests)
- Type hints throughout codebase
- Documentation: README.md, AGENTS.md, spec.md

### Fixed

- Fixed sequence compression to correctly handle empty title cards (inherit from nearest titled card, not parent)

### Technical

- Python 3.8+ support
- Click for CLI framework
- pytest for testing with comprehensive ST tests
- Black, isort, flake8, mypy for code quality
- src layout project structure

[0.1.0]: https://github.com/example/lumancard/releases/tag/v0.1.0
