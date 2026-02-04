"""CLI commands using Click."""

from __future__ import annotations

import sys

import click

from lumancard import card
from lumancard.exceptions import LumancardError


@click.group()
@click.version_option(version="0.1.0")
def main() -> None:
    """Lumancard - A CLI tool for managing Luhmann-style knowledge cards."""
    pass


@main.command()
def init() -> None:
    """Initialize lumancard root directory."""
    try:
        from lumancard.utils import is_initialized

        already_initialized = is_initialized()
        card.init()
        if already_initialized:
            click.echo("Already initialized.")
        else:
            click.echo("Successfully initialized lumancard root directory.")
    except LumancardError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@main.command()
@click.argument("card_id")
@click.argument("title", default="")
@click.option("-b", "--body", help="Card body content")
@click.option(
    "-l",
    "--link",
    multiple=True,
    help='Link to another card (format: "id: description")',
)
def new(card_id: str, title: str, body: str | None, link: tuple[str, ...]) -> None:
    """Create a new luman card."""
    try:
        links_list = list(link) if link else None
        card.create_card(card_id, title, body=body, links=links_list)
        click.echo(f"Successfully created card {card_id}.")
    except LumancardError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@main.command()
@click.argument("card_id")
def get(card_id: str) -> None:
    """Get full content of a specific card."""
    try:
        content = card.get_card(card_id)
        click.echo(content)
    except LumancardError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


def _compress_sequence_cards(
    parent_id: str, sequence_cards: list, parent_title: str
) -> list:
    """Compress sequence cards for display.

    Groups consecutive cards with the same title, using compression notation.
    Returns list of display strings.
    """
    if not sequence_cards:
        return []

    # Group cards by title
    # Empty title cards inherit title from the most recent card with a title
    groups = []
    current_group = None
    last_title = parent_title

    for card in sequence_cards:
        suffix = card["id"][len(parent_id) :]
        title = card["title"] if card["title"] else last_title

        if title != last_title and card["title"]:
            # Title changed to a new explicit title, start new group
            if current_group is not None:
                groups.append(current_group)
            current_group = {"suffixes": [suffix], "title": title}
            last_title = title
        elif current_group is None:
            # First group
            current_group = {"suffixes": [suffix], "title": title}
            last_title = title
        else:
            # Same title, add to current group
            current_group["suffixes"].append(suffix)
            last_title = title

    if current_group is not None:
        groups.append(current_group)

    # Format each group with compression
    display_lines = []
    for group in groups:
        suffixes = group["suffixes"]
        title = group["title"]

        if len(suffixes) == 1:
            # Single card
            display_lines.append(f"{parent_id}{suffixes[0]}: {title}")
        else:
            # Multiple cards, compress
            # Check if consecutive
            compressed_ranges = []
            range_start = suffixes[0]
            range_end = suffixes[0]

            for i in range(1, len(suffixes)):
                # Check if consecutive (a->b, b->c, etc.)
                prev_char = range_end[-1] if range_end else ""
                curr_char = suffixes[i][-1] if suffixes[i] else ""

                if curr_char and prev_char and ord(curr_char) == ord(prev_char) + 1:
                    # Consecutive, extend range
                    range_end = suffixes[i]
                else:
                    # Not consecutive, save current range
                    if range_start == range_end:
                        compressed_ranges.append(range_start)
                    else:
                        compressed_ranges.append(f"{range_start}-{range_end}")
                    range_start = suffixes[i]
                    range_end = suffixes[i]

            # Add final range
            if range_start == range_end:
                compressed_ranges.append(range_start)
            else:
                compressed_ranges.append(f"{range_start}-{range_end}")

            display_lines.append(f"{parent_id}{','.join(compressed_ranges)}: {title}")

    return display_lines


@main.command()
@click.argument("card_id", required=False)
def ls(card_id: str | None) -> None:
    """List cards (1st-level by default)."""
    try:
        result = card.list_cards(card_id)

        if isinstance(result, list):
            # List of cards (root level)
            for card_info in result:
                click.echo(f"{card_info['id']}: {card_info['title']}")
        else:
            # Hierarchical structure with parent, sequence, and branches
            parent = result["parent"]
            sequence = result["sequence"]
            branches = result["branches"]

            # Display parent
            click.echo(f"{parent['id']}: {parent['title']}")

            # Display compressed sequence cards
            if sequence:
                compressed = _compress_sequence_cards(
                    parent["id"], sequence, parent["title"]
                )
                for line in compressed:
                    click.echo(line)

            # Display branches
            for branch in branches:
                click.echo(f"{branch['id']}: {branch['title']}")

    except LumancardError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@main.command()
@click.argument("card_id")
@click.option("-b", "--body", help="Content to append to body")
@click.option(
    "-l", "--link", multiple=True, help='Link to append (format: "id: description")'
)
def append(card_id: str, body: str | None, link: tuple[str, ...]) -> None:
    """Append content/links to a card."""
    try:
        links_list = list(link) if link else None
        card.append_to_card(card_id, body=body, links=links_list)
        click.echo(f"Successfully appended to card {card_id}.")
    except LumancardError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
