"""Card business logic operations."""

from __future__ import annotations

from lumancard import storage
from lumancard.exceptions import (
    CardNotFoundError,
    NotInitializedError,
)
from lumancard.utils import (
    id_to_path,
    is_initialized,
    is_link_line,
    parse_card_header,
    validate_link_format,
)

# Template for 0 card
ZERO_CARD_TEMPLATE = """# 0 Global Index
Global index for all core luman cards.
"""


def init() -> None:
    """Initialize lumancard root directory and create card 0.

    Creates the lumancard_data directory and the 0 card (Global Index).
    If already initialized, does nothing.
    """
    storage.ensure_root_dir()

    # Create 0 card if it doesn't exist
    zero_path = id_to_path("0")
    if not storage.card_exists(zero_path):
        storage.create_card_file(zero_path, ZERO_CARD_TEMPLATE)


def create_card(
    card_id: str,
    title: str,
    body: str | None = None,
    links: list[str] | None = None,
) -> None:
    """Create a new card.

    Args:
        card_id: Card identifier (e.g., '1', '1.1', '1.1a')
        title: Card title
        body: Optional body content
        links: Optional list of links in format 'id: description'

    Raises:
        NotInitializedError: If lumancard is not initialized
        CardAlreadyExistsError: If card already exists
        InvalidLinkFormatError: If link format is invalid
    """
    if not is_initialized():
        raise NotInitializedError()

    card_path = id_to_path(card_id)

    # Build card content
    content = f"# {card_id} {title}"

    if body:
        content += f"\n{body}"

    if links:
        for link in links:
            link_id, link_desc = validate_link_format(link)
            content += f"\n[{link_id}]: {link_desc}"

    storage.create_card_file(card_path, content)


def get_card(card_id: str) -> str:
    """Get full content of a specific card.

    Args:
        card_id: Card identifier

    Returns:
        Full card content

    Raises:
        NotInitializedError: If lumancard is not initialized
        CardNotFoundError: If card doesn't exist
    """
    if not is_initialized():
        raise NotInitializedError()

    card_path = id_to_path(card_id)
    return storage.read_card_file(card_path)


def list_cards(card_id: str | None = None) -> list[dict] | dict:
    """List cards.

    If card_id is None, lists all first-level cards.
    If card_id is provided, returns hierarchical structure with parent,
    sequence cards, and branch cards.

    Args:
        card_id: Optional specific card ID

    Returns:
        If card_id is None: List of card dicts (id, title)
        If card_id is provided: Dict with 'parent', 'sequence', 'branches' keys

    Raises:
        NotInitializedError: If lumancard is not initialized
        CardNotFoundError: If specific card doesn't exist
    """
    if not is_initialized():
        raise NotInitializedError()

    if card_id is None:
        # List all first-level cards
        first_level_dirs = storage.list_first_level_dirs()
        cards = []

        for dir_name in first_level_dirs:
            try:
                card_path = id_to_path(dir_name)
                content = storage.read_card_file(card_path)
                parsed = parse_card_header(content)
                if parsed:
                    cards.append({"id": parsed[0], "title": parsed[1]})
            except CardNotFoundError:
                # Directory exists but no card file, skip
                pass

        return cards
    else:
        # List hierarchical structure under the specified card
        # First verify the parent card exists and get its info
        card_path = id_to_path(card_id)
        if not storage.card_exists(card_path):
            raise CardNotFoundError(card_id)

        parent_content = storage.read_card_file(card_path)
        parent_parsed = parse_card_header(parent_content)
        if parent_parsed is None:
            raise CardNotFoundError(card_id)

        parent_card = {"id": parent_parsed[0], "title": parent_parsed[1]}

        # Get all children (branches and sequences)
        branch_ids, sequence_ids = storage.list_children(card_id)

        # Load sequence cards
        sequence_cards = []
        for seq_id in sequence_ids:
            try:
                subcard_path = id_to_path(seq_id)
                content = storage.read_card_file(subcard_path)
                parsed = parse_card_header(content)
                if parsed:
                    sequence_cards.append({"id": parsed[0], "title": parsed[1]})
            except CardNotFoundError:
                pass

        # Load branch cards
        branch_cards = []
        for branch_id in branch_ids:
            try:
                subcard_path = id_to_path(branch_id)
                content = storage.read_card_file(subcard_path)
                parsed = parse_card_header(content)
                if parsed:
                    branch_cards.append({"id": parsed[0], "title": parsed[1]})
            except CardNotFoundError:
                pass

        return {
            "parent": parent_card,
            "sequence": sequence_cards,
            "branches": branch_cards,
        }


def _links_at_end(lines: list[str]) -> bool:
    """Check if all link lines are at the end of the content.

    Args:
        lines: Content lines (excluding header).

    Returns:
        True if links are already at the end, False otherwise.
    """
    if not lines:
        return True

    # Find last non-empty line index
    last_content_idx = len(lines) - 1
    while last_content_idx >= 0 and not lines[last_content_idx].strip():
        last_content_idx -= 1

    if last_content_idx < 0:
        return True

    # Check if all lines from first link to end are links
    in_link_section = False
    for i in range(len(lines)):
        line = lines[i]
        if not line.strip():
            continue

        is_link = is_link_line(line)

        if is_link:
            in_link_section = True
        elif in_link_section:
            # Found non-link after link section started
            return False

    return True


def _reorganize_card_content(
    content: str,
    new_body: str | None = None,
    new_links: list[str] | None = None,
) -> str:
    """Reorganize card content to ensure links are at the end.

    Args:
        content: Current card content.
        new_body: New body content to append (optional).
        new_links: New links to append (optional).

    Returns:
        Reorganized content string.
    """
    lines = content.split("\n")

    if not lines:
        return content

    # First line is header
    header = lines[0]
    remaining_lines = lines[1:]

    # Check if links are already at end
    links_at_end = _links_at_end(remaining_lines)

    if links_at_end and not new_body:
        # Links are at end and no new body, just append new links
        body_lines = remaining_lines
        link_lines = []

        # Separate links from body
        for i, line in enumerate(remaining_lines):
            if is_link_line(line):
                link_lines = remaining_lines[i:]
                body_lines = remaining_lines[:i]
                break

        # Add new links
        if new_links:
            for link in new_links:
                link_id, link_desc = validate_link_format(link)
                link_lines.append(f"[{link_id}]: {link_desc}")

        result_lines = [header]
        result_lines.extend(body_lines)
        result_lines.extend(link_lines)

        # Remove trailing empty lines and add single newline
        while result_lines and not result_lines[-1].strip():
            result_lines.pop()

        return "\n".join(result_lines) + "\n"
    else:
        # Need to reorganize: extract all links and place at end
        body_lines = []
        link_lines = []

        for line in remaining_lines:
            if is_link_line(line):
                link_lines.append(line)
            else:
                body_lines.append(line)

        # Remove trailing empty lines from body
        while body_lines and not body_lines[-1].strip():
            body_lines.pop()

        # Add new body
        if new_body:
            body_lines.append(new_body)

        # Add new links
        if new_links:
            for link in new_links:
                link_id, link_desc = validate_link_format(link)
                link_lines.append(f"[{link_id}]: {link_desc}")

        result_lines = [header]
        result_lines.extend(body_lines)
        result_lines.extend(link_lines)

        return "\n".join(result_lines) + "\n"


def append_to_card(
    card_id: str,
    body: str | None = None,
    links: list[str] | None = None,
) -> None:
    """Append content and/or links to an existing card.

    Args:
        card_id: Card identifier
        body: Optional body content to append
        links: Optional list of links to append

    Raises:
        NotInitializedError: If lumancard is not initialized
        CardNotFoundError: If card doesn't exist
        InvalidLinkFormatError: If link format is invalid
    """
    if not is_initialized():
        raise NotInitializedError()

    card_path = id_to_path(card_id)

    # Read current content
    current_content = storage.read_card_file(card_path)

    # Reorganize content and rewrite entire file
    new_content = _reorganize_card_content(current_content, body, links)
    storage.write_card_file(card_path, new_content)
