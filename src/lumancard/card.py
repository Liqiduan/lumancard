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


def list_cards(card_id: str | None = None) -> list[dict]:
    """List cards.

    If card_id is None, lists all first-level cards.
    If card_id is provided, lists all subcards under that card.

    Args:
        card_id: Optional specific card ID

    Returns:
        List of card dicts (id, title)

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
        # List subcards under the specified card
        # First verify the parent card exists
        card_path = id_to_path(card_id)
        if not storage.card_exists(card_path):
            raise CardNotFoundError(card_id)

        # Get subdirectories
        subdirs = storage.list_subdirs(card_id)
        cards = []

        for subdir_id in subdirs:
            try:
                subcard_path = id_to_path(subdir_id)
                content = storage.read_card_file(subcard_path)
                parsed = parse_card_header(content)
                if parsed:
                    cards.append({"id": parsed[0], "title": parsed[1]})
            except CardNotFoundError:
                # Directory exists but no card file, skip
                pass

        return cards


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

    # Read current content to check if it ends with newline
    current_content = storage.read_card_file(card_path)

    # Build append content
    append_content = ""

    if body:
        append_content += body

    if links:
        for link in links:
            link_id, link_desc = validate_link_format(link)
            append_content += f"[{link_id}]: {link_desc}\n"

    if append_content:
        # If file doesn't end with newline, add one before appending
        if current_content and not current_content.endswith("\n"):
            append_content = "\n" + append_content
        storage.append_to_card_file(card_path, append_content)
