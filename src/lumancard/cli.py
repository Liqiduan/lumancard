"""CLI commands using Click."""

from __future__ import annotations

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
        raise click.Exit(1)


@main.command()
@click.argument("card_id")
@click.argument("title")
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
        raise click.Exit(1)


@main.command()
@click.argument("card_id")
def get(card_id: str) -> None:
    """Get full content of a specific card."""
    try:
        content = card.get_card(card_id)
        click.echo(content)
    except LumancardError as e:
        click.echo(f"Error: {e}", err=True)
        raise click.Exit(1)


@main.command()
@click.argument("card_id", required=False)
def ls(card_id: str | None) -> None:
    """List cards (1st-level by default)."""
    try:
        result = card.list_cards(card_id)

        if isinstance(result, list):
            # List of cards
            for card_info in result:
                click.echo(f"{card_info['id']}: {card_info['title']}")
        else:
            # Single card
            click.echo(f"{result['id']}: {result['title']}")
    except LumancardError as e:
        click.echo(f"Error: {e}", err=True)
        raise click.Exit(1)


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
        raise click.Exit(1)


if __name__ == "__main__":
    main()
