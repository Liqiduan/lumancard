# Lumancard Architecture Design

## Overview
Pure file-driven CLI tool for managing Luhmann-style knowledge cards.

## Data Flow
```
CLI (cli.py)
    ↓
Business Logic (card.py)
    ↓
Storage Layer (storage.py)
    ↓
File System (lumancard_data/)
```

## Module Responsibilities

### exceptions.py
Custom exception hierarchy. All inherit from `LumancardError`.

### utils.py
Pure functions for ID parsing and path calculations.

### storage.py
File I/O operations: read, write, check existence.

### card.py
Business logic: create, append, get, list cards.

### cli.py
Click command definitions and entry point.

## ID to Path Mapping
| ID | Path |
|----|------|
| 0 | lumancard_data/0/0.md |
| 1 | lumancard_data/1/1.md |
| 1.1 | lumancard_data/1/1.1/1.1.md |
| 1.1a | lumancard_data/1/1.1/1.1a.md |

Algorithm: Split by '.', join with '/', append '.md'

## Error Handling
All errors inherit from `LumancardError`. CLI catches and prints English messages.
