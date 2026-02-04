"""File system storage operations."""

from __future__ import annotations

from pathlib import Path

from lumancard.exceptions import CardAlreadyExistsError, CardNotFoundError
from lumancard.utils import get_root_dir


def ensure_root_dir() -> None:
    """Create lumancard root directory if it doesn't exist."""
    root = get_root_dir()
    root.mkdir(parents=True, exist_ok=True)


def create_card_file(path: Path, content: str) -> None:
    """Create a new card file.

    Args:
        path: Path to the card file.
        content: Content to write to the file.

    Raises:
        CardAlreadyExistsError: If the card file already exists.
    """
    if path.exists():
        # Extract card_id from filename
        card_id = path.stem
        raise CardAlreadyExistsError(card_id)

    # Ensure parent directories exist
    path.parent.mkdir(parents=True, exist_ok=True)

    # Write content
    path.write_text(content, encoding="utf-8")


def read_card_file(path: Path) -> str:
    """Read content of a card file.

    Args:
        path: Path to the card file.

    Returns:
        Content of the card.

    Raises:
        CardNotFoundError: If the card file doesn't exist.
    """
    if not path.exists():
        card_id = path.stem
        raise CardNotFoundError(card_id)

    return path.read_text(encoding="utf-8")


def append_to_card_file(path: Path, content: str) -> None:
    """Append content to an existing card file.

    Args:
        path: Path to the card file.
        content: Content to append.

    Raises:
        CardNotFoundError: If the card file doesn't exist.
    """
    if not path.exists():
        card_id = path.stem
        raise CardNotFoundError(card_id)

    with open(path, "a", encoding="utf-8") as f:
        f.write(content)


def write_card_file(path: Path, content: str) -> None:
    """Overwrite card file content.

    Args:
        path: Path to the card file.
        content: New content to write.

    Raises:
        CardNotFoundError: If the card file doesn't exist.
    """
    if not path.exists():
        card_id = path.stem
        raise CardNotFoundError(card_id)

    path.write_text(content, encoding="utf-8")


def card_exists(path: Path) -> bool:
    """Check if a card file exists.

    Args:
        path: Path to the card file.

    Returns:
        True if the card file exists, False otherwise.
    """
    return path.exists()


def list_first_level_dirs() -> list[str]:
    """List all first-level card directories (numeric names only).

    Returns:
        List of directory names that are numeric.
    """
    root = get_root_dir()

    if not root.exists():
        return []

    numeric_dirs = []
    for item in root.iterdir():
        if item.is_dir() and item.name.isdigit():
            numeric_dirs.append(item.name)

    return sorted(numeric_dirs, key=lambda x: int(x))


def list_subdirs(parent_id: str) -> list[str]:
    """List all subdirectories under a specific card directory.

    Args:
        parent_id: Parent card ID (e.g., '1', '1.1')

    Returns:
        List of subdirectory names that are direct children of the parent.
    """
    root = get_root_dir()
    parent_path = root

    # Build path to parent directory
    parts = parent_id.split(".")
    for i, part in enumerate(parts):
        level_id = ".".join(parts[: i + 1])
        parent_path = parent_path / level_id

    if not parent_path.exists():
        return []

    subdirs = []
    for item in parent_path.iterdir():
        if item.is_dir():
            # Check if this is a direct child (e.g., for parent '1', match '1.1', '1.2', etc.)
            dir_name = item.name
            # The directory name should start with parent_id + "."
            if dir_name.startswith(parent_id + "."):
                subdirs.append(dir_name)

    # Sort naturally: 1.1, 1.2, 1.10 (not 1.1, 1.10, 1.2)
    def natural_sort_key(s: str) -> list:
        import re

        return [
            int(text) if text.isdigit() else text.lower()
            for text in re.split("([0-9]+)", s)
        ]

    return sorted(subdirs, key=natural_sort_key)
