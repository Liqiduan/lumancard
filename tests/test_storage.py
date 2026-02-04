"""Tests for storage module."""

from __future__ import annotations

from pathlib import Path

import pytest

from lumancard import storage
from lumancard.exceptions import CardAlreadyExistsError, CardNotFoundError


class TestEnsureRootDir:
    """Test ensure_root_dir function."""

    def test_creates_directory(self, tmp_path: Path) -> None:
        """Test that function creates lumancard_data directory."""
        import lumancard.storage as storage_module

        original_cwd = storage_module.Path.cwd
        storage_module.Path.cwd = lambda: tmp_path

        try:
            storage.ensure_root_dir()
            assert (tmp_path / "lumancard_data").exists()
            assert (tmp_path / "lumancard_data").is_dir()
        finally:
            storage_module.Path.cwd = original_cwd

    def test_already_exists(self, tmp_path: Path) -> None:
        """Test when directory already exists."""
        import lumancard.storage as storage_module

        original_cwd = storage_module.Path.cwd
        storage_module.Path.cwd = lambda: tmp_path

        try:
            (tmp_path / "lumancard_data").mkdir()
            # Should not raise
            storage.ensure_root_dir()
            assert (tmp_path / "lumancard_data").exists()
        finally:
            storage_module.Path.cwd = original_cwd


class TestCreateCardFile:
    """Test create_card_file function."""

    def test_creates_file(self, tmp_path: Path) -> None:
        """Test creating a new card file."""
        card_path = tmp_path / "1" / "1.md"
        content = "# 1 Test Card\nBody content"

        storage.create_card_file(card_path, content)

        assert card_path.exists()
        assert card_path.read_text() == content

    def test_creates_parent_directories(self, tmp_path: Path) -> None:
        """Test that parent directories are created."""
        card_path = tmp_path / "1" / "1.1" / "1.1.md"
        content = "# 1.1 Test Card"

        storage.create_card_file(card_path, content)

        assert card_path.exists()
        assert (tmp_path / "1").exists()
        assert (tmp_path / "1" / "1.1").exists()

    def test_raises_if_exists(self, tmp_path: Path) -> None:
        """Test that error is raised if file already exists."""
        card_path = tmp_path / "1" / "1.md"
        card_path.parent.mkdir(parents=True)
        card_path.write_text("existing content")

        with pytest.raises(CardAlreadyExistsError) as exc_info:
            storage.create_card_file(card_path, "# 1 New Card")

        assert "1" in str(exc_info.value)


class TestReadCardFile:
    """Test read_card_file function."""

    def test_reads_content(self, tmp_path: Path) -> None:
        """Test reading card content."""
        card_path = tmp_path / "1.md"
        expected_content = "# 1 Test Card\nBody content"
        card_path.write_text(expected_content)

        result = storage.read_card_file(card_path)

        assert result == expected_content

    def test_raises_if_not_exists(self, tmp_path: Path) -> None:
        """Test that error is raised if file doesn't exist."""
        card_path = tmp_path / "nonexistent.md"

        with pytest.raises(CardNotFoundError) as exc_info:
            storage.read_card_file(card_path)

        assert "nonexistent" in str(exc_info.value)


class TestAppendToCardFile:
    """Test append_to_card_file function."""

    def test_appends_content(self, tmp_path: Path) -> None:
        """Test appending to existing file."""
        card_path = tmp_path / "1.md"
        initial_content = "# 1 Test Card\nBody"
        card_path.write_text(initial_content)

        storage.append_to_card_file(card_path, "\nMore content")

        expected = initial_content + "\nMore content"
        assert card_path.read_text() == expected

    def test_raises_if_not_exists(self, tmp_path: Path) -> None:
        """Test that error is raised if file doesn't exist."""
        card_path = tmp_path / "nonexistent.md"

        with pytest.raises(CardNotFoundError) as exc_info:
            storage.append_to_card_file(card_path, "content")

        assert "nonexistent" in str(exc_info.value)


class TestCardExists:
    """Test card_exists function."""

    def test_exists(self, tmp_path: Path) -> None:
        """Test when card exists."""
        card_path = tmp_path / "1.md"
        card_path.write_text("content")

        assert storage.card_exists(card_path) is True

    def test_not_exists(self, tmp_path: Path) -> None:
        """Test when card doesn't exist."""
        card_path = tmp_path / "nonexistent.md"

        assert storage.card_exists(card_path) is False


class TestListFirstLevelDirs:
    """Test list_first_level_dirs function."""

    def test_lists_numeric_dirs(self, tmp_path: Path) -> None:
        """Test listing only numeric directories."""
        import lumancard.storage as storage_module

        original_cwd = storage_module.Path.cwd
        storage_module.Path.cwd = lambda: tmp_path

        try:
            # Create directories
            (tmp_path / "lumancard_data" / "1").mkdir(parents=True)
            (tmp_path / "lumancard_data" / "2").mkdir(parents=True)
            (tmp_path / "lumancard_data" / "10").mkdir(parents=True)
            (tmp_path / "lumancard_data" / "not_numeric").mkdir()

            result = storage.list_first_level_dirs()

            # Function returns numeric sorted list: 1, 2, 10
            assert result == ["1", "2", "10"]
        finally:
            storage_module.Path.cwd = original_cwd

    def test_not_initialized(self, tmp_path: Path) -> None:
        """Test when lumancard_data doesn't exist."""
        import lumancard.storage as storage_module

        original_cwd = storage_module.Path.cwd
        storage_module.Path.cwd = lambda: tmp_path

        try:
            result = storage.list_first_level_dirs()
            assert result == []
        finally:
            storage_module.Path.cwd = original_cwd

    def test_empty(self, tmp_path: Path) -> None:
        """Test when no cards exist."""
        import lumancard.storage as storage_module

        original_cwd = storage_module.Path.cwd
        storage_module.Path.cwd = lambda: tmp_path

        try:
            (tmp_path / "lumancard_data").mkdir()
            result = storage.list_first_level_dirs()
            assert result == []
        finally:
            storage_module.Path.cwd = original_cwd
