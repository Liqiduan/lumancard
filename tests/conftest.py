"""Pytest fixtures and configuration."""

from __future__ import annotations

from pathlib import Path

import pytest


@pytest.fixture
def temp_root(tmp_path: Path) -> Path:
    """Provide a temporary root directory for testing."""
    return tmp_path
