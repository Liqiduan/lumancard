"""Tests for card module."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from lumancard import card
from lumancard.exceptions import (
    CardAlreadyExistsError,
    CardNotFoundError,
    NotInitializedError,
)


@pytest.fixture
def isolated_cards(tmp_path: Path) -> Path:
    """Provide an isolated cards directory for testing."""
    original_cwd = os.getcwd()
    os.chdir(tmp_path)
    yield tmp_path
    os.chdir(original_cwd)


class TestInit:
    """Test init function."""

    def test_creates_root_and_zero_card(self, isolated_cards: Path) -> None:
        """Test that init creates root directory and 0 card."""
        card.init()

        # Check root directory created
        assert (isolated_cards / "lumancard_data").exists()
        # Check 0 card created
        zero_card = isolated_cards / "lumancard_data" / "0" / "0.md"
        assert zero_card.exists()
        # Check content
        content = zero_card.read_text()
        assert "# 0 Global Index" in content

    def test_already_initialized(self, isolated_cards: Path) -> None:
        """Test init when already initialized."""
        # First init
        card.init()

        # Second init should not raise
        card.init()
        assert (isolated_cards / "lumancard_data").exists()


class TestCreateCard:
    """Test create_card function."""

    def test_not_initialized(self, isolated_cards: Path) -> None:
        """Test creating card when not initialized."""
        with pytest.raises(NotInitializedError):
            card.create_card("1", "Test Title")

    def test_create_simple_card(self, isolated_cards: Path) -> None:
        """Test creating a simple card."""
        card.init()
        card.create_card("1", "Test Title")

        card_path = isolated_cards / "lumancard_data" / "1" / "1.md"
        assert card_path.exists()
        content = card_path.read_text()
        assert "# 1 Test Title" in content

    def test_create_card_with_body(self, isolated_cards: Path) -> None:
        """Test creating card with body content."""
        card.init()
        card.create_card("1", "Test Title", body="Card body content")

        card_path = isolated_cards / "lumancard_data" / "1" / "1.md"
        content = card_path.read_text()
        assert "Card body content" in content

    def test_create_card_with_links(self, isolated_cards: Path) -> None:
        """Test creating card with links."""
        card.init()
        card.create_card("1", "Test Title", links=["[0]: Index", "[2]: Related"])

        card_path = isolated_cards / "lumancard_data" / "1" / "1.md"
        content = card_path.read_text()
        assert "[0]: Index" in content
        assert "[2]: Related" in content

    def test_create_nested_card(self, isolated_cards: Path) -> None:
        """Test creating a nested card (e.g., 1.1)."""
        card.init()
        card.create_card("1.1", "Nested Title")

        card_path = isolated_cards / "lumancard_data" / "1" / "1.1" / "1.1.md"
        assert card_path.exists()
        content = card_path.read_text()
        assert "# 1.1 Nested Title" in content

    def test_card_already_exists(self, isolated_cards: Path) -> None:
        """Test creating card that already exists."""
        card.init()
        # Create card first
        card.create_card("1", "First Title")

        # Try to create again
        with pytest.raises(CardAlreadyExistsError):
            card.create_card("1", "Second Title")


class TestGetCard:
    """Test get_card function."""

    def test_not_initialized(self, isolated_cards: Path) -> None:
        """Test getting card when not initialized."""
        with pytest.raises(NotInitializedError):
            card.get_card("1")

    def test_get_existing_card(self, isolated_cards: Path) -> None:
        """Test getting existing card content."""
        card.init()
        # Create card first
        card.create_card("1", "Test Title", body="Body content")

        result = card.get_card("1")

        assert "# 1 Test Title" in result
        assert "Body content" in result

    def test_get_nonexistent_card(self, isolated_cards: Path) -> None:
        """Test getting card that doesn't exist."""
        card.init()
        with pytest.raises(CardNotFoundError):
            card.get_card("999")


class TestListCards:
    """Test list_cards function."""

    def test_not_initialized(self, isolated_cards: Path) -> None:
        """Test listing cards when not initialized."""
        with pytest.raises(NotInitializedError):
            card.list_cards()

    def test_list_all_first_level(self, isolated_cards: Path) -> None:
        """Test listing all first-level cards."""
        card.init()
        # Create some cards
        card.create_card("1", "First Card")
        card.create_card("2", "Second Card")

        result = card.list_cards()

        # Should include 0 (from init) + 1 + 2 = 3 cards
        assert len(result) == 3
        assert result[0] == {"id": "0", "title": "Global Index"}
        assert result[1] == {"id": "1", "title": "First Card"}
        assert result[2] == {"id": "2", "title": "Second Card"}

    def test_list_empty(self, isolated_cards: Path) -> None:
        """Test listing when no cards exist (except 0)."""
        card.init()
        result = card.list_cards()

        # Only 0 card exists, but it's not a first-level card
        # Actually 0 is a first-level card, so result should include it
        assert len(result) == 1
        assert result[0]["id"] == "0"

    def test_list_specific_card(self, isolated_cards: Path) -> None:
        """Test listing subcards under a specific card."""
        card.init()
        card.create_card("1", "Test Card")
        card.create_card("1.1", "Subcard 1.1")
        card.create_card("1.2", "Subcard 1.2")

        result = card.list_cards("1")

        assert result["parent"] == {"id": "1", "title": "Test Card"}
        assert len(result["sequence"]) == 0
        assert len(result["branches"]) == 2
        assert result["branches"][0] == {"id": "1.1", "title": "Subcard 1.1"}
        assert result["branches"][1] == {"id": "1.2", "title": "Subcard 1.2"}

    def test_list_nonexistent_card(self, isolated_cards: Path) -> None:
        """Test listing card that doesn't exist."""
        card.init()
        with pytest.raises(CardNotFoundError):
            card.list_cards("999")


class TestAppendToCard:
    """Test append_to_card function."""

    def test_not_initialized(self, isolated_cards: Path) -> None:
        """Test appending when not initialized."""
        with pytest.raises(NotInitializedError):
            card.append_to_card("1", body="New content")

    def test_append_body(self, isolated_cards: Path) -> None:
        """Test appending body content."""
        card.init()
        card.create_card("1", "Test Title", body="Initial content")
        card.append_to_card("1", body="\nAdditional content")

        result = card.get_card("1")
        assert "Initial content" in result
        assert "Additional content" in result

    def test_append_links(self, isolated_cards: Path) -> None:
        """Test appending links."""
        card.init()
        card.create_card("1", "Test Title")
        card.append_to_card("1", links=["[2]: Related card"])

        result = card.get_card("1")
        assert "[2]: Related card" in result

    def test_append_to_nonexistent_card(self, isolated_cards: Path) -> None:
        """Test appending to card that doesn't exist."""
        card.init()
        with pytest.raises(CardNotFoundError):
            card.append_to_card("999", body="Content")
