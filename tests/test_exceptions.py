"""Tests for exceptions module."""

from __future__ import annotations

import pytest

from lumancard.exceptions import (
    CardAlreadyExistsError,
    CardNotFoundError,
    InvalidLinkFormatError,
    LumancardError,
    NotInitializedError,
)


class TestLumancardError:
    """Test LumancardError base class."""

    def test_is_base_class(self) -> None:
        """Test that LumancardError is the base class."""
        assert issubclass(NotInitializedError, LumancardError)
        assert issubclass(CardAlreadyExistsError, LumancardError)
        assert issubclass(CardNotFoundError, LumancardError)
        assert issubclass(InvalidLinkFormatError, LumancardError)

    def test_can_be_caught(self) -> None:
        """Test that all exceptions can be caught as LumancardError."""
        exceptions = [
            NotInitializedError(),
            CardAlreadyExistsError("1"),
            CardNotFoundError("2"),
            InvalidLinkFormatError("bad link"),
        ]
        for exc in exceptions:
            try:
                raise exc
            except LumancardError:
                pass  # Should be caught


class TestNotInitializedError:
    """Test NotInitializedError."""

    def test_default_message(self) -> None:
        """Test default error message."""
        exc = NotInitializedError()
        assert str(exc) == "Not initialized. Please run 'lcard init' first."

    def test_custom_message(self) -> None:
        """Test custom error message."""
        exc = NotInitializedError("Custom message")
        assert str(exc) == "Custom message"


class TestCardAlreadyExistsError:
    """Test CardAlreadyExistsError."""

    def test_with_card_id(self) -> None:
        """Test error with card ID."""
        exc = CardAlreadyExistsError("1.1")
        assert "1.1" in str(exc)
        assert "already exists" in str(exc).lower()


class TestCardNotFoundError:
    """Test CardNotFoundError."""

    def test_with_card_id(self) -> None:
        """Test error with card ID."""
        exc = CardNotFoundError("2.3")
        assert "2.3" in str(exc)
        assert "not found" in str(exc).lower()


class TestInvalidLinkFormatError:
    """Test InvalidLinkFormatError."""

    def test_default_message(self) -> None:
        """Test default error message."""
        exc = InvalidLinkFormatError()
        assert "id: description" in str(exc)

    def test_with_invalid_link(self) -> None:
        """Test error with invalid link."""
        exc = InvalidLinkFormatError("bad format")
        assert "bad format" in str(exc)
