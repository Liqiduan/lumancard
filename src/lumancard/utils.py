"""Utility functions for lumencard."""

from __future__ import annotations

from pathlib import Path

from lumancard.exceptions import InvalidLinkFormatError


def get_root_dir() -> Path:
    """Get the root directory for lumancard data.

    Returns:
        Path to lumancard_data directory in current working directory.
    """
    return Path.cwd() / "lumancard_data"


def _get_base_id(card_id: str) -> str:
    """Get base ID without letter suffix.

    For '1.1a' returns '1.1', for '1.1' returns '1.1'.
    """
    # Check if last part has a letter suffix
    parts = card_id.split(".")
    last_part = parts[-1]

    # If last part ends with letter(s), strip them
    if last_part and last_part[-1].isalpha():
        base_last = last_part.rstrip(
            "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
        )
        if base_last:  # Only if there's something left after stripping
            parts[-1] = base_last
            return ".".join(parts)

    return card_id


def id_to_path(card_id: str) -> Path:
    """Convert card ID to file path.

    Args:
        card_id: Card identifier (e.g., '1', '1.1', '1.1a')

    Returns:
        Path to the card file.

    Examples:
        >>> id_to_path('0')
        Path('.../lumancard_data/0/0.md')
        >>> id_to_path('1.1')
        Path('.../lumancard_data/1/1.1/1.1.md')
        >>> id_to_path('1.1a')
        Path('.../lumancard_data/1/1.1/1.1a.md')
    """
    root = get_root_dir()
    parts = card_id.split(".")

    # Build directory structure progressively
    # For 1.1.1: path should be root/1/1.1/1.1.1/1.1.1.md
    # For 1.1a: path should be root/1/1.1/1.1a.md (parent is 1.1, not 1.1a)
    # For 1a: path should be root/1/1a.md (parent is 1)
    current_path = root

    # Check if this is a sequence card (ends with letter)
    last_part = parts[-1]
    if last_part and last_part[-1].isalpha():
        # This is a sequence card (e.g., '1a', '1.1a')
        # Parent is the base ID without the letter suffix
        base_id = _get_base_id(card_id)
        if base_id != card_id:
            # Build path to parent directory
            parent_parts = base_id.split(".")
            for j in range(len(parent_parts)):
                current_path = current_path / ".".join(parent_parts[: j + 1])
            return current_path / f"{card_id}.md"

    # Normal branching card
    for i in range(len(parts)):
        level_parts = parts[: i + 1]
        level_id = ".".join(level_parts)
        current_path = current_path / level_id

    return current_path / f"{card_id}.md"


def is_initialized() -> bool:
    """Check if lumancard is initialized in current directory.

    Returns:
        True if lumancard_data directory exists.
    """
    return get_root_dir().exists()


def validate_link_format(link: str) -> tuple[str, str]:
    """Validate and parse link format.

    Args:
        link: Link string in format "[id]: description"

    Returns:
        Tuple of (card_id, description)

    Raises:
        InvalidLinkFormatError: If link format is invalid.
    """
    if ":" not in link:
        raise InvalidLinkFormatError(link)

    parts = link.split(":", 1)
    card_id_part = parts[0].strip()
    description = parts[1].strip()

    # Extract id from brackets if present
    if card_id_part.startswith("[") and card_id_part.endswith("]"):
        card_id = card_id_part[1:-1].strip()
    else:
        card_id = card_id_part

    if not card_id or not description:
        raise InvalidLinkFormatError(link)

    return (card_id, description)


def parse_card_header(content: str) -> tuple[str, str] | None:
    """Parse card header to extract ID and title.

    Args:
        content: Full card content.

    Returns:
        Tuple of (card_id, title) or None if header is invalid.
    """
    if not content:
        return None

    lines = content.split("\n")
    if not lines:
        return None

    first_line = lines[0].strip()

    # Check if starts with #
    if not first_line.startswith("# "):
        return None

    # Remove # and leading space
    header = first_line[2:].strip()

    # Split into parts (first part is ID, rest is title)
    parts = header.split(None, 1)
    if not parts:
        return None

    card_id = parts[0]
    title = parts[1] if len(parts) > 1 else ""

    # Validate that we have an ID (must contain at least one digit)
    if not card_id or not any(c.isdigit() for c in card_id):
        return None

    return (card_id, title)


def is_link_line(line: str) -> bool:
    """Check if a line is a link format [id]: description.

    Args:
        line: A line of text from card content.

    Returns:
        True if the line matches link format [id]: description.

    Examples:
        >>> is_link_line("[1]: Description")
        True
        >>> is_link_line("[1.1]: Description")
        True
        >>> is_link_line("[1.1a]: Description")
        True
        >>> is_link_line("Body content")
        False
    """
    import re

    stripped = line.strip()
    # Match [digits with optional dots and suffix]: description
    pattern = r"^\[\d+(\.\d+)*[a-zA-Z]?\]:\s*.+"
    return bool(re.match(pattern, stripped))


def read_body_content(body: str | None, file_path: str | None) -> str | None:
    """Read body content from -b or -f option.

    Validates that -b and -f are not both provided.
    Reads content from file if file_path is provided,
    otherwise returns the body content.

    Args:
        body: Body content from -b option
        file_path: File path from -f option

    Returns:
        Body content string or None if neither provided

    Raises:
        click.UsageError: If both -b and -f are provided
        FileNotFoundError: If the file doesn't exist
        IOError: If there's an error reading the file
    """
    if body and file_path:
        import click

        raise click.UsageError("Cannot use both -b and -f. Choose one.")

    if file_path:
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        return path.read_text(encoding="utf-8")

    return body
