"""Tests for utils module."""

from __future__ import annotations

from pathlib import Path

import pytest

from lumancard.exceptions import InvalidLinkFormatError
from lumancard.utils import (
    get_root_dir,
    id_to_path,
    is_initialized,
    parse_card_header,
    validate_link_format,
)


class TestGetRootDir:
    """Test get_root_dir function."""

    def test_returns_path_object(self) -> None:
        """Test that function returns a Path object."""
        result = get_root_dir()
        assert isinstance(result, Path)

    def test_returns_lumancard_data(self) -> None:
        """Test that function returns lumancard_data directory."""
        result = get_root_dir()
        assert result.name == "lumancard_data"


class TestIdToPath:
    """Test id_to_path function."""

    def test_root_card(self) -> None:
        """Test 0 card ID."""
        result = id_to_path("0")
        # Check path ends with expected structure
        assert result.name == "0.md"
        assert result.parent.name == "0"
        assert result.parent.parent.name == "lumancard_data"

    def test_first_level_card(self) -> None:
        """Test 1st level card ID."""
        result = id_to_path("1")
        assert result.name == "1.md"
        assert result.parent.name == "1"
        assert result.parent.parent.name == "lumancard_data"

    def test_second_level_card(self) -> None:
        """Test 2nd level card ID."""
        result = id_to_path("1.1")
        assert result.name == "1.1.md"
        assert result.parent.name == "1.1"
        assert result.parent.parent.name == "1"
        assert result.parent.parent.parent.name == "lumancard_data"

    def test_third_level_card(self) -> None:
        """Test 3rd level card ID."""
        result = id_to_path("1.1.1")
        assert result.name == "1.1.1.md"
        assert result.parent.name == "1.1.1"
        assert result.parent.parent.name == "1.1"
        assert result.parent.parent.parent.name == "1"
        assert result.parent.parent.parent.parent.name == "lumancard_data"

    def test_card_with_suffix(self) -> None:
        """Test card ID with letter suffix."""
        result = id_to_path("1.1a")
        assert result.name == "1.1a.md"
        assert result.parent.name == "1.1"
        assert result.parent.parent.name == "1"

    def test_returns_path_object(self) -> None:
        """Test that function returns a Path object."""
        result = id_to_path("1")
        assert isinstance(result, Path)


class TestIsInitialized:
    """Test is_initialized function."""

    def test_not_initialized(self, tmp_path: Path) -> None:
        """Test when lumancard_data doesn't exist."""
        import lumancard.utils as utils

        original_cwd = utils.Path.cwd
        utils.Path.cwd = lambda: tmp_path

        try:
            assert is_initialized() is False
        finally:
            utils.Path.cwd = original_cwd

    def test_initialized(self, tmp_path: Path) -> None:
        """Test when lumancard_data exists."""
        import lumancard.utils as utils

        original_cwd = utils.Path.cwd
        utils.Path.cwd = lambda: tmp_path

        try:
            (tmp_path / "lumancard_data").mkdir()
            assert is_initialized() is True
        finally:
            utils.Path.cwd = original_cwd


class TestValidateLinkFormat:
    """Test validate_link_format function."""

    def test_valid_link_with_brackets(self) -> None:
        """Test valid link format with brackets."""
        result = validate_link_format("[1]: Description")
        assert result == ("1", "Description")

    def test_valid_link_with_multiple_colons(self) -> None:
        """Test valid link with multiple colons in description."""
        result = validate_link_format("[1.1]: This: has: colons")
        assert result == ("1.1", "This: has: colons")

    def test_valid_link_with_spaces(self) -> None:
        """Test valid link with spaces."""
        result = validate_link_format("[2]: Some description here")
        assert result == ("2", "Some description here")

    def test_invalid_no_colon(self) -> None:
        """Test invalid link without colon."""
        with pytest.raises(InvalidLinkFormatError):
            validate_link_format("invalid link")

    def test_invalid_empty_id(self) -> None:
        """Test invalid link with empty ID."""
        with pytest.raises(InvalidLinkFormatError):
            validate_link_format("[]: Description only")

    def test_invalid_empty_description(self) -> None:
        """Test invalid link with empty description."""
        with pytest.raises(InvalidLinkFormatError):
            validate_link_format("[1]:")


class TestParseCardHeader:
    """Test parse_card_header function."""

    def test_simple_header(self) -> None:
        """Test parsing simple header."""
        # Use actual newline, not escaped
        content = "# 1 Title\nBody content"
        result = parse_card_header(content)
        assert result == ("1", "Title")

    def test_header_with_spaces_in_title(self) -> None:
        """Test parsing header with multi-word title."""
        content = "# 1.1 AI Research\nBody"
        result = parse_card_header(content)
        assert result == ("1.1", "AI Research")

    def test_header_with_special_chars_in_title(self) -> None:
        """Test parsing header with special characters."""
        content = "# 2 Project: AI & ML\nBody"
        result = parse_card_header(content)
        assert result == ("2", "Project: AI & ML")

    def test_header_only_no_body(self) -> None:
        """Test parsing header without body."""
        content = "# 0 Global Index"
        result = parse_card_header(content)
        assert result == ("0", "Global Index")

    def test_invalid_no_hash(self) -> None:
        """Test parsing content without hash."""
        content = "1 Title\nBody"
        result = parse_card_header(content)
        assert result is None

    def test_invalid_no_id(self) -> None:
        """Test parsing content without ID (no digits)."""
        content = "# Title only"
        result = parse_card_header(content)
        assert result is None

    def test_empty_content(self) -> None:
        """Test parsing empty content."""
        result = parse_card_header("")
        assert result is None
