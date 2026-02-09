"""Tests for ID generator module."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from lumancard.id_generator import (
    generate_fork_id,
    generate_seq_id,
    generate_sub_id,
)
from lumancard.exceptions import CardNotFoundError


@pytest.fixture
def temp_dir(tmp_path: Path) -> Path:
    """Provide a temporary directory for testing."""
    original_cwd = os.getcwd()
    os.chdir(tmp_path)
    yield tmp_path
    os.chdir(original_cwd)


@pytest.fixture
def initialized_repo(temp_dir: Path) -> Path:
    """Initialize a lumancard repository."""
    from lumancard.card import init
    init()
    # Create a base card 1 for testing
    from lumancard.card import create_card
    create_card("1", "Test Card 1")
    return temp_dir


class TestForkId:
    """Test generate_fork_id function."""

    def test_fork_from_new_parent(self, initialized_repo: Path) -> None:
        """Test forking from a parent with no existing branches."""
        new_id = generate_fork_id("1")
        assert new_id == "1.1"

    def test_fork_with_existing_branches(self, initialized_repo: Path) -> None:
        """Test forking when branches already exist."""
        from lumancard.card import create_card
        # Create existing branches
        create_card("1.1", "Branch 1")
        create_card("1.2", "Branch 2")
        
        new_id = generate_fork_id("1")
        assert new_id == "1.3"

    def test_fork_with_gaps(self, initialized_repo: Path) -> None:
        """Test forking when there are gaps in branch numbers."""
        from lumancard.card import create_card
        # Create branches with a gap
        create_card("1.1", "Branch 1")
        create_card("1.3", "Branch 3")
        
        # Should get the next number after the highest
        new_id = generate_fork_id("1")
        assert new_id == "1.4"

    def test_fork_nested_parent(self, initialized_repo: Path) -> None:
        """Test forking from a nested parent."""
        from lumancard.card import create_card
        create_card("1.1", "Nested Card")
        
        new_id = generate_fork_id("1.1")
        assert new_id == "1.1.1"

    def test_fork_nonexistent_parent(self, initialized_repo: Path) -> None:
        """Test forking from a non-existent parent raises error."""
        with pytest.raises(CardNotFoundError):
            generate_fork_id("999")


class TestSeqId:
    """Test generate_seq_id function."""

    def test_seq_from_new_parent(self, initialized_repo: Path) -> None:
        """Test sequence from a parent with no existing sequences."""
        new_id = generate_seq_id("1")
        assert new_id == "1a"

    def test_seq_with_existing_sequences(self, initialized_repo: Path) -> None:
        """Test sequence when sequences already exist."""
        from lumancard.card import create_card
        # Create existing sequences
        create_card("1a", "Seq 1")
        create_card("1b", "Seq 2")
        
        new_id = generate_seq_id("1")
        assert new_id == "1c"

    def test_seq_with_gaps(self, initialized_repo: Path) -> None:
        """Test sequence when there are gaps."""
        from lumancard.card import create_card
        # Create sequences with a gap
        create_card("1a", "Seq 1")
        create_card("1c", "Seq 3")
        
        # Should get the next letter after the highest
        new_id = generate_seq_id("1")
        assert new_id == "1d"

    def test_seq_nested_parent(self, initialized_repo: Path) -> None:
        """Test sequence from a nested parent."""
        from lumancard.card import create_card
        create_card("1.1", "Nested Card")
        
        new_id = generate_seq_id("1.1")
        assert new_id == "1.1a"

    def test_seq_nonexistent_parent(self, initialized_repo: Path) -> None:
        """Test sequence from a non-existent parent raises error."""
        with pytest.raises(CardNotFoundError):
            generate_seq_id("999")


class TestSubId:
    """Test generate_sub_id function."""

    def test_sub_from_new_parent(self, initialized_repo: Path) -> None:
        """Test sub-card from a parent with no existing sub-cards."""
        new_id = generate_sub_id("1")
        assert new_id == "1.1"

    def test_sub_with_existing_subcards(self, initialized_repo: Path) -> None:
        """Test sub-card when sub-cards already exist."""
        from lumancard.card import create_card
        # Create existing sub-cards
        create_card("1.1", "Sub 1")
        create_card("1.2", "Sub 2")
        
        new_id = generate_sub_id("1")
        assert new_id == "1.3"

    def test_sub_nested_parent(self, initialized_repo: Path) -> None:
        """Test sub-card from a nested parent."""
        from lumancard.card import create_card
        create_card("1.1", "Nested Card")
        
        new_id = generate_sub_id("1.1")
        assert new_id == "1.1.1"

    def test_sub_nonexistent_parent(self, initialized_repo: Path) -> None:
        """Test sub-card from a non-existent parent raises error."""
        with pytest.raises(CardNotFoundError):
            generate_sub_id("999")


class TestIntegration:
    """Integration tests combining multiple ID generators."""

    def test_complex_hierarchy(self, initialized_repo: Path) -> None:
        """Test creating a complex hierarchy."""
        from lumancard.card import create_card
        
        # Create initial structure
        create_card("1.1", "Branch 1")
        create_card("1.1a", "Seq 1")
        create_card("1.1b", "Seq 2")
        create_card("1.2", "Branch 2")
        
        # Test fork - should get 1.3
        fork_id = generate_fork_id("1")
        assert fork_id == "1.3"
        
        # Test seq on 1.1 - should get 1.1c
        seq_id = generate_seq_id("1.1")
        assert seq_id == "1.1c"
        
        # Test sub on 1.1 - should get 1.1.1
        sub_id = generate_sub_id("1.1")
        assert sub_id == "1.1.1"
