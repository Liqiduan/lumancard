# AGENTS.md - Lumancard Project Guidelines

## Project Overview

Lumancard (`lcard`) is a Python 3.8+ CLI tool for managing Luhmann-style knowledge cards. It's a pure file-driven tool with no AI, no network dependencies, and no interactive prompts.

## Build/Lint/Test Commands

```bash
# Install dependencies
pip install -e .

# Run all tests
pytest

# Run single test file
pytest tests/test_filename.py

# Run single test
pytest tests/test_filename.py::test_function_name -v

# Run tests with coverage
pytest --cov=lumancard --cov-report=html

# Linting
flake8 lumancard/

# Type checking
mypy lumancard/

# Format code
black lumancard/ tests/
isort lumancard/ tests/
```

## Code Style Guidelines

### Imports
- Use absolute imports: `from lumancard.card import create_card`
- Group imports: stdlib → third-party → local
- Sort imports with isort (black profile)

### Formatting
- Use Black with default settings (88 char line length)
- Use single quotes for strings unless double quotes needed
- Trailing commas in multi-line structures

### Types
- Use type hints for all function parameters and return values
- Use `from __future__ import annotations` for Python 3.8 compatibility
- Prefer `Path` from `pathlib` over `os.path`

### Naming Conventions
- `snake_case` for functions, variables, methods
- `PascalCase` for classes
- `SCREAMING_SNAKE_CASE` for constants
- CLI commands: lowercase with hyphens if needed

### Error Handling
- Raise specific exceptions, catch broadly
- All error messages in English
- Use custom exceptions inheriting from `LumancardError`
- Example: `raise CardNotFoundError(f"Card {card_id} not found")`

### CLI Patterns
- Use `click` for all CLI commands
- Options use `-` (e.g., `-b`, `-l`)
- Help text in English
- No interactive prompts - fail fast with clear errors

### File Operations
- Always use `pathlib.Path` for paths
- Use context managers (`with` statements) for file I/O
- Create parent directories with `mkdir(parents=True, exist_ok=True)`

### Card Format
Cards follow strict format:
```markdown
# {id} {title}
{body}

[linked_id]: description
```
- Only validate first line format
- Store remaining content as-is (user-defined)

## Project Structure

```
lumancard/
├── __init__.py
├── cli.py          # Click CLI commands
├── card.py         # Card CRUD operations
├── storage.py      # File system operations
├── exceptions.py   # Custom exceptions
└── utils.py        # Helper functions
```

## Testing

- Use pytest with fixtures
- Mock filesystem operations where possible
- Test CLI commands using `click.testing.CliRunner`
- Each command should have: success case, error case, edge cases

## Development Workflow

1. Implement feature in appropriate module
2. Add tests in `tests/`
3. Run `pytest` to verify
4. Run `flake8` and `mypy` for linting
5. Run `black` and `isort` to format
6. Test manually: `lcard init`, `lcard new 1 "Test"`

## Development Habits

### Incremental Commits by Feature
- Commit after completing each feature, bug fix, or refactoring
- Write clear commit messages describing what was changed and why
- Keep commits atomic and focused on a single concern
- Example: `feat: add card deletion command with confirmation`

### Timely Verification
- Verify each feature/bug fix immediately after implementation
- Run relevant tests before committing
- Test edge cases and error scenarios
- For CLI features, test both success and failure paths

### Documentation Updates
- Update README.md when adding new commands or changing behavior
- Update CHANGELOG.md with each commit (follow Keep a Changelog format)
- Update design docs (ARCHITECTURE.md, spec.md) when architectural decisions change
- Add inline comments for complex logic
- Keep docstrings up-to-date with function signatures

### Development Context Management
- Record key decisions and progress in doc/DEVELOP.md after each session
- When returning after 3+ days of inactivity, read DEVELOP.md first before coding
- Update DEVELOP.md timestamp after each development session

### Testing and Development Environment
- Use `workspace/` directory for manual CLI testing and development experiments
- Do NOT use `/tmp` directory for testing - use project-local workspace instead
- Clean up workspace after testing if needed: `rm -rf workspace/*`
- Example workflow:
  ```bash
  cd workspace
  lcard init
  lcard new 1 "Test Card"
  lcard ls
  ```
- Keep workspace/ in .gitignore (already configured)
