# Lumancard

A CLI tool for managing Luhmann-style knowledge cards (Zettelkasten method).

## Features

- **Pure file-driven**: No database, no dependencies, just Markdown files
- **Hierarchical organization**: Support nested cards (1 → 1.1 → 1.1.1)
- **Simple & fast**: Minimal overhead, maximum focus on content
- **CLI-based**: Work from terminal, integrate with your workflow
- **No lock-in**: Standard Markdown format, easily portable

## Installation

```bash
pip install lumancard
```

Or install from source:

```bash
git clone <repository>
cd lumancard
pip install -e .
```

## Quick Start

```bash
# Initialize lumancard in current directory
lcard init

# Create your first card
lcard new 1 "AI Research" -b "Core research on AI technology" -l "[0]: Global index"

# List all cards
lcard ls

# View a card
lcard get 1

# Add more content
lcard append 1 -b "New findings about LLMs"

# Create a nested card
lcard new 1.1 "LLM Applications" -b "Specific use cases"
```

## Card Numbering System

Lumancard uses a hierarchical numbering system to organize knowledge:

### Relationship Types

| Relation | Notation | Example | Description |
|----------|----------|---------|-------------|
| **Parent** | Base ID | `1` | Root card |
| **Branch** | Number with dot | `1.1`, `1.2` | Different topic directions |
| **Sequence** | Letter suffix | `1a`, `1b` | Continuation of same topic |

> **Sequence ID Compact**: Consecutive sequence cards with the same or inherited title are compressed.  
> Example: `1a`, `1b`, `1d` with same/inherited title → `1a-b,d`

### Structure Example

```
1                      # Parent card
├── 1a                 # Sequence (continuation)
├── 1b                 # Sequence (continuation)
├── 1.1                # Branch (new topic)
│   ├── 1.1a           # Sequence under 1.1
│   ├── 1.1b           # Sequence under 1.1
│   └── 1.1.1          # Deeper branch
└── 1.2                # Another branch
```

### Viewing Hierarchy

```bash
lcard ls               # List all first-level cards
lcard ls 1             # Show card 1 with its children
# Output:
# 1: AI Research
# 1a-b: AI Research      (compressed sequence)
# 1.1: LLM Applications  (branch)
# 1.2: Computer Vision   (branch)
```

### Sequence Compression Rules

When displaying sequence cards (suffixed with letters), consecutive cards with the **same or inherited** title are compressed:

**Rule 1: Consecutive Compression**
Cards with the same title are compressed using range notation:
```
1a, 1b, 1c with title "AI" → 1a-c: AI
```

**Rule 2: Inheritance**
Cards without a title inherit the title from the **most recent card with an explicit title**:
```
1a: "AI"      → 1a: AI
1b: (empty)   → inherits "AI"
1c: (empty)   → inherits "AI"
1d: "Agent"   → 1d: Agent
1e: (empty)   → inherits "Agent"

Result: 1a-c: AI
        1d,e: Agent
```

**Rule 3: Non-Consecutive Cards**
Cards with the same title but not consecutive are shown separately:
```
1a: AI, 1b: Agent, 1c: AI → 1a: AI, 1b: Agent, 1c: AI
```

## Commands

### `lcard init`
Initialize lumancard root directory and create the global index card (0).

```bash
lcard init
```

### `lcard new <id> <title>`
Create a new luman card.

```bash
lcard new 1 "Card Title"
lcard new 1 "Card Title" -b "Body content"
lcard new 1 "Card Title" -l "[2]: Related card"
lcard new 1.1 "Nested Card"  # Creates lumancard_data/1/1.1/1.1.md
```

Options:
- `-b, --body`: Card body content
- `-l, --link`: Link to another card (can be used multiple times)

### `lcard fork <parent_id> <title>`
Create a branch card with auto-generated ID.

Fork creates a new branch under the parent by incrementing the branch number.
Example: parent '1' with existing branches '1.1', '1.2' -> creates '1.3'

```bash
lcard fork 1 "Related Topic"              # Creates 1.1, 1.2, etc.
lcard fork 1.1 "Another Direction" -b "Content"
```

### `lcard seq <parent_id> <title>`
Create a sequence card with auto-generated ID.

Seq creates a new sequence under the parent by incrementing the letter suffix.
Example: parent '1' with existing sequences '1a', '1b' -> creates '1c'

```bash
lcard seq 1 "Continuation"                # Creates 1a, 1b, 1c, etc.
lcard seq 1.1 "More thoughts" -b "Content"
```

### `lcard sub <parent_id> <title>`
Create a sub-card with auto-generated ID.

Sub creates a new sub-card under the parent by adding a level.
Example: parent '1' -> creates '1.1', parent '1.1' -> creates '1.1.1'

```bash
lcard sub 1 "Detailed Topic"              # Creates 1.1
lcard sub 1.1 "More details" -b "Content" # Creates 1.1.1
```

### `lcard get <id>`
Display full content of a card.

```bash
lcard get 1
lcard get 1.1
```

### `lcard ls [id]`
List cards. Without arguments, lists all first-level cards. With card ID, shows metadata for that card.

```bash
lcard ls        # List all first-level cards
lcard ls 1      # Show metadata for card 1
```

### `lcard append <id>`
Append content to an existing card.

```bash
lcard append 1 -b "Additional content"
lcard append 1 -l "[2]: Related topic"
```

## Card Format

Cards are stored as Markdown files with a simple format:

```markdown
# {id} {title}
{body content}

[linked_id]: description
```

Example:
```markdown
# 1 AI Research
Core research on AI technology and applications.

Key findings:
- LLMs are transformative
- Agents are the future

[0]: Global index
[2]: Related to job market
```

## Directory Structure

```
lumancard_data/          # Root directory
├── 0/                   # Global index
│   └── 0.md
├── 1/                   # First-level card
│   ├── 1.md
│   └── 1.1/             # Second-level card
│       ├── 1.1.md
│       └── 1.1a.md      # Suffix card (discussion continuation)
└── 2/
    └── 2.md
```

## Development

```bash
# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run tests with coverage
pytest --cov=lumancard --cov-report=html

# Linting
flake8 src/lumancard/
mypy src/lumancard/

# Format code
black src/ tests/
isort src/ tests/
```

## License

MIT License
