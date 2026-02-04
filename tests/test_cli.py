"""Tests for CLI module."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from click.testing import CliRunner

from lumancard.cli import main


@pytest.fixture
def runner() -> CliRunner:
    """Provide a CliRunner instance."""
    return CliRunner()


@pytest.fixture
def isolated_dir(tmp_path: Path) -> Path:
    """Provide an isolated directory for CLI testing."""
    original_cwd = os.getcwd()
    os.chdir(tmp_path)
    yield tmp_path
    os.chdir(original_cwd)


class TestInitCommand:
    """Test lcard init command."""

    def test_init_success(self, runner: CliRunner, isolated_dir: Path) -> None:
        """Test successful initialization."""
        result = runner.invoke(main, ["init"])

        assert result.exit_code == 0
        assert "Successfully initialized" in result.output
        assert (isolated_dir / "lumancard_data").exists()
        assert (isolated_dir / "lumancard_data" / "0" / "0.md").exists()

    def test_init_already_initialized(
        self, runner: CliRunner, isolated_dir: Path
    ) -> None:
        """Test init when already initialized."""
        # First init
        runner.invoke(main, ["init"])

        # Second init
        result = runner.invoke(main, ["init"])

        assert result.exit_code == 0
        assert "already initialized" in result.output.lower()


class TestNewCommand:
    """Test lcard new command."""

    def test_new_not_initialized(self, runner: CliRunner, isolated_dir: Path) -> None:
        """Test new command when not initialized."""
        result = runner.invoke(main, ["new", "1", "Test Title"])

        assert result.exit_code != 0
        assert "Not initialized" in result.output

    def test_new_simple_card(self, runner: CliRunner, isolated_dir: Path) -> None:
        """Test creating a simple card."""
        # Initialize first
        runner.invoke(main, ["init"])

        result = runner.invoke(main, ["new", "1", "Test Title"])

        assert result.exit_code == 0
        assert "Successfully created card" in result.output
        assert (isolated_dir / "lumancard_data" / "1" / "1.md").exists()

    def test_new_with_body(self, runner: CliRunner, isolated_dir: Path) -> None:
        """Test creating card with body."""
        runner.invoke(main, ["init"])

        result = runner.invoke(
            main, ["new", "1", "Test Title", "-b", "Card body content"]
        )

        assert result.exit_code == 0
        card_path = isolated_dir / "lumancard_data" / "1" / "1.md"
        content = card_path.read_text()
        assert "Card body content" in content

    def test_new_with_links(self, runner: CliRunner, isolated_dir: Path) -> None:
        """Test creating card with links."""
        runner.invoke(main, ["init"])

        result = runner.invoke(
            main, ["new", "1", "Test Title", "-l", "[0]: Index", "-l", "[2]: Related"]
        )

        assert result.exit_code == 0
        card_path = isolated_dir / "lumancard_data" / "1" / "1.md"
        content = card_path.read_text()
        assert "[0]: Index" in content
        assert "[2]: Related" in content

    def test_new_missing_arguments(self, runner: CliRunner, isolated_dir: Path) -> None:
        """Test new command with missing arguments."""
        runner.invoke(main, ["init"])

        result = runner.invoke(main, ["new"])

        assert result.exit_code != 0
        assert "Missing argument" in result.output

    def test_new_card_already_exists(
        self, runner: CliRunner, isolated_dir: Path
    ) -> None:
        """Test creating card that already exists."""
        runner.invoke(main, ["init"])
        runner.invoke(main, ["new", "1", "First Title"])

        result = runner.invoke(main, ["new", "1", "Second Title"])

        assert result.exit_code != 0
        assert "already exists" in result.output


class TestGetCommand:
    """Test lcard get command."""

    def test_get_not_initialized(self, runner: CliRunner, isolated_dir: Path) -> None:
        """Test get command when not initialized."""
        result = runner.invoke(main, ["get", "1"])

        assert result.exit_code != 0
        assert "Not initialized" in result.output

    def test_get_existing_card(self, runner: CliRunner, isolated_dir: Path) -> None:
        """Test getting existing card."""
        runner.invoke(main, ["init"])
        runner.invoke(main, ["new", "1", "Test Title", "-b", "Body content"])

        result = runner.invoke(main, ["get", "1"])

        assert result.exit_code == 0
        assert "# 1 Test Title" in result.output
        assert "Body content" in result.output

    def test_get_nonexistent_card(self, runner: CliRunner, isolated_dir: Path) -> None:
        """Test getting card that doesn't exist."""
        runner.invoke(main, ["init"])

        result = runner.invoke(main, ["get", "999"])

        assert result.exit_code != 0
        assert "not found" in result.output.lower()


class TestLsCommand:
    """Test lcard ls command."""

    def test_ls_not_initialized(self, runner: CliRunner, isolated_dir: Path) -> None:
        """Test ls command when not initialized."""
        result = runner.invoke(main, ["ls"])

        assert result.exit_code != 0
        assert "Not initialized" in result.output

    def test_ls_all_first_level(self, runner: CliRunner, isolated_dir: Path) -> None:
        """Test listing all first-level cards."""
        runner.invoke(main, ["init"])
        runner.invoke(main, ["new", "1", "First Card"])
        runner.invoke(main, ["new", "2", "Second Card"])

        result = runner.invoke(main, ["ls"])

        assert result.exit_code == 0
        assert "1: First Card" in result.output
        assert "2: Second Card" in result.output

    def test_ls_empty(self, runner: CliRunner, isolated_dir: Path) -> None:
        """Test listing when only 0 card exists."""
        runner.invoke(main, ["init"])

        result = runner.invoke(main, ["ls"])

        assert result.exit_code == 0
        # Should show 0 card from init
        assert "0: Global Index" in result.output

    def test_ls_specific_card(self, runner: CliRunner, isolated_dir: Path) -> None:
        """Test listing subcards under a specific card."""
        runner.invoke(main, ["init"])
        runner.invoke(main, ["new", "1", "Test Card"])
        runner.invoke(main, ["new", "1.1", "Subcard 1.1"])
        runner.invoke(main, ["new", "1.2", "Subcard 1.2"])

        result = runner.invoke(main, ["ls", "1"])

        assert result.exit_code == 0
        assert "1.1: Subcard 1.1" in result.output
        assert "1.2: Subcard 1.2" in result.output

    def test_ls_nonexistent_card(self, runner: CliRunner, isolated_dir: Path) -> None:
        """Test listing card that doesn't exist."""
        runner.invoke(main, ["init"])

        result = runner.invoke(main, ["ls", "999"])

        assert result.exit_code != 0
        assert "not found" in result.output.lower()


class TestAppendCommand:
    """Test lcard append command."""

    def test_append_not_initialized(
        self, runner: CliRunner, isolated_dir: Path
    ) -> None:
        """Test append command when not initialized."""
        result = runner.invoke(main, ["append", "1", "-b", "Content"])

        assert result.exit_code != 0
        assert "Not initialized" in result.output

    def test_append_body(self, runner: CliRunner, isolated_dir: Path) -> None:
        """Test appending body content."""
        runner.invoke(main, ["init"])
        runner.invoke(main, ["new", "1", "Test Title", "-b", "Initial"])

        result = runner.invoke(main, ["append", "1", "-b", "\nAdditional"])

        assert result.exit_code == 0
        assert "Successfully appended" in result.output

        # Verify content
        get_result = runner.invoke(main, ["get", "1"])
        assert "Initial" in get_result.output
        assert "Additional" in get_result.output

    def test_append_links(self, runner: CliRunner, isolated_dir: Path) -> None:
        """Test appending links."""
        runner.invoke(main, ["init"])
        runner.invoke(main, ["new", "1", "Test Title"])

        result = runner.invoke(main, ["append", "1", "-l", "[2]: Related"])

        assert result.exit_code == 0

        # Verify content
        get_result = runner.invoke(main, ["get", "1"])
        assert "[2]: Related" in get_result.output

    def test_append_nonexistent_card(
        self, runner: CliRunner, isolated_dir: Path
    ) -> None:
        """Test appending to card that doesn't exist."""
        runner.invoke(main, ["init"])

        result = runner.invoke(main, ["append", "999", "-b", "Content"])

        assert result.exit_code != 0
        assert "not found" in result.output.lower()

    def test_append_invalid_link_format(
        self, runner: CliRunner, isolated_dir: Path
    ) -> None:
        """Test appending with invalid link format."""
        runner.invoke(main, ["init"])
        runner.invoke(main, ["new", "1", "Test Title"])

        result = runner.invoke(main, ["append", "1", "-l", "invalid link"])

        assert result.exit_code != 0
        assert "Invalid link format" in result.output


class TestHelp:
    """Test CLI help messages."""

    def test_main_help(self, runner: CliRunner) -> None:
        """Test main help message."""
        result = runner.invoke(main, ["--help"])

        assert result.exit_code == 0
        assert "Usage:" in result.output

    def test_init_help(self, runner: CliRunner) -> None:
        """Test init help message."""
        result = runner.invoke(main, ["init", "--help"])

        assert result.exit_code == 0
        assert "initialize" in result.output.lower()

    def test_new_help(self, runner: CliRunner) -> None:
        """Test new help message."""
        result = runner.invoke(main, ["new", "--help"])

        assert result.exit_code == 0
        assert "Create" in result.output
