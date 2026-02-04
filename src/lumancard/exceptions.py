"""Custom exceptions for lumancard."""

from __future__ import annotations


class LumancardError(Exception):
    """Base exception for all lumancard errors."""

    pass


class NotInitializedError(LumancardError):
    """Raised when trying to use lumancard without initialization."""

    def __init__(self, message: str | None = None) -> None:
        if message is None:
            message = "Not initialized. Please run 'lcard init' first."
        super().__init__(message)


class CardAlreadyExistsError(LumancardError):
    """Raised when trying to create a card that already exists."""

    def __init__(self, card_id: str) -> None:
        message = f"Card {card_id} already exists."
        super().__init__(message)
        self.card_id = card_id


class CardNotFoundError(LumancardError):
    """Raised when trying to access a card that doesn't exist."""

    def __init__(self, card_id: str) -> None:
        message = f"Card {card_id} not found."
        super().__init__(message)
        self.card_id = card_id


class InvalidLinkFormatError(LumancardError):
    """Raised when link format is invalid (missing colon separator)."""

    def __init__(self, link: str | None = None) -> None:
        if link is None:
            message = 'Invalid link format for -l. Use "id: description".'
        else:
            message = f'Invalid link format: "{link}". Use "id: description".'
        super().__init__(message)
        self.link = link
