"""CLI commands using Click."""

from __future__ import annotations

import sys

import click

from lumancard import card
from lumancard.exceptions import LumancardError
from lumancard.id_generator import generate_fork_id, generate_seq_id, generate_sub_id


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
@click.argument("title", required=False)
@click.option("-b", "--body", help="Card body content")
@click.option("-f", "--file", help="Read body content from file (cannot use with -b)")
@click.option(
    "-l",
    "--link",
    multiple=True,
    help='Link to another card (format: "id: description")',
)
def new(
    card_id: str, title: str | None, body: str | None, file: str | None, link: tuple[str, ...]
) -> None:
    """Create a new luman card.

    If --file is provided without --title, the file content is used directly
    as the card content.
    """
    from pathlib import Path

    try:
        # Check -b and -f are not both provided
        if body and file:
            click.echo("Error: Cannot use both -b and -f. Choose one.", err=True)
            sys.exit(1)

        # Read body content from -b or -f
        body_content = None
        if file:
            path = Path(file)
            if not path.exists():
                click.echo(f"Error: File not found: {file}", err=True)
                sys.exit(1)
            body_content = path.read_text(encoding="utf-8")
        else:
            body_content = body

        # Initialize check
        from lumancard.utils import is_initialized

        if not is_initialized():
            from lumancard.exceptions import NotInitializedError
            raise NotInitializedError()

        # Build links list
        links_list = list(link) if link else None

        if not title and body_content:
            # No title provided, use file content directly as card content
            from lumancard.utils import id_to_path
            from lumancard import storage

            card_path = id_to_path(card_id)
            content = body_content
            if links_list:
                from lumancard.utils import validate_link_format

                for link_str in links_list:
                    link_id, link_desc = validate_link_format(link_str)
                    content += f"\n[{link_id}]: {link_desc}"
            storage.create_card_file(card_path, content)
        else:
            # Standard case with title
            card.create_card(card_id, title or "", body=body_content, links=links_list)

        click.echo(f"Successfully created card {card_id}.")
    except LumancardError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    except FileNotFoundError as e:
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



def _create_with_body_or_file(
    parent_id: str,
    title: str,
    body: str | None,
    file: str | None,
    link: tuple[str, ...],
    generate_id_func,
) -> None:
    """Helper function to create card with -b or -f option."""
    from pathlib import Path
    from lumancard.utils import is_initialized
    from lumancard.exceptions import NotInitializedError

    # Check -b and -f are not both provided
    if body and file:
        click.echo("Error: Cannot use both -b and -f. Choose one.", err=True)
        sys.exit(1)

    # Read body content from -b or -f
    body_content = None
    if file:
        path = Path(file)
        if not path.exists():
            click.echo(f"Error: File not found: {file}", err=True)
            sys.exit(1)
        body_content = path.read_text(encoding="utf-8")
    else:
        body_content = body

    # Initialize check
    if not is_initialized():
        raise NotInitializedError()

    # Generate new ID and create card
    new_id = generate_id_func(parent_id)
    links_list = list(link) if link else None
    card.create_card(new_id, title, body=body_content, links=links_list)
    click.echo(f"Successfully created card {new_id}.")


@main.command()
@click.argument("parent_id")
@click.argument("title")
@click.option("-b", "--body", help="Card body content")
@click.option("-f", "--file", help="Read body content from file (cannot use with -b)")
@click.option(
    "-l",
    "--link",
    multiple=True,
    help='Link to another card (format: "id: description")',
)
def fork(
    parent_id: str, title: str, body: str | None, file: str | None, link: tuple[str, ...]
) -> None:
    """Create a branch card (fork) with auto-generated ID.

    Creates a new branch under the parent card by incrementing the branch number.
    Example: parent '1' with existing branches '1.1', '1.2' -> creates '1.3'
    """
    try:
        _create_with_body_or_file(
            parent_id, title, body, file, link, generate_fork_id
        )
    except LumancardError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    except FileNotFoundError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@main.command()
@click.argument("parent_id")
@click.argument("title")
@click.option("-b", "--body", help="Card body content")
@click.option("-f", "--file", help="Read body content from file (cannot use with -b)")
@click.option(
    "-l",
    "--link",
    multiple=True,
    help='Link to another card (format: "id: description")',
)
def seq(
    parent_id: str, title: str, body: str | None, file: str | None, link: tuple[str, ...]
) -> None:
    """Create a sequence card with auto-generated ID.

    Creates a new sequence under the parent card by incrementing the letter suffix.
    Example: parent '1' with existing sequences '1a', '1b' -> creates '1c'
    """
    try:
        _create_with_body_or_file(
            parent_id, title, body, file, link, generate_seq_id
        )
    except LumancardError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    except FileNotFoundError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@main.command()
@click.argument("parent_id")
@click.argument("title")
@click.option("-b", "--body", help="Card body content")
@click.option("-f", "--file", help="Read body content from file (cannot use with -b)")
@click.option(
    "-l",
    "--link",
    multiple=True,
    help='Link to another card (format: "id: description")',
)
def sub(
    parent_id: str, title: str, body: str | None, file: str | None, link: tuple[str, ...]
) -> None:
    """Create a sub-card with auto-generated ID.

    Creates a new sub-card under the parent card by adding a level.
    Example: parent '1' -> creates '1.1', parent '1.1' -> creates '1.1.1'
    """
    try:
        _create_with_body_or_file(
            parent_id, title, body, file, link, generate_sub_id
        )
    except LumancardError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    except FileNotFoundError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
