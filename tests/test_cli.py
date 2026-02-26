"""Tests for the Click-based CLI interface."""

from unittest import mock

import pytest
from click.testing import CliRunner

from shelp.cli import main, _build_registry
from shelp.models import Command, CommandCategory


@pytest.fixture
def runner():
    """Create a Click test runner."""
    return CliRunner()


class TestCLIVersion:
    """Test version output."""

    def test_version_flag(self, runner):
        """Test --version flag shows version."""
        result = runner.invoke(main, ["--version"])
        assert result.exit_code == 0
        assert "2.0.0" in result.output


class TestCLIList:
    """Test the list subcommand."""

    def test_list_all_commands(self, runner):
        """Test listing all commands."""
        result = runner.invoke(main, ["list"])
        assert result.exit_code == 0
        assert "sbatch" in result.output
        assert "squeue" in result.output
        assert "14 commands total" in result.output

    def test_list_with_category_filter(self, runner):
        """Test filtering by category."""
        result = runner.invoke(main, ["list", "--category", "accounting"])
        assert result.exit_code == 0
        assert "sacct" in result.output
        assert "sbatch" not in result.output

    def test_list_custom_only(self, runner):
        """Test --custom-only flag."""
        result = runner.invoke(main, ["list", "--custom-only"])
        assert result.exit_code == 0
        assert "spart" in result.output
        assert "sbatch" not in result.output


class TestCLISearch:
    """Test the search subcommand."""

    def test_search_finds_results(self, runner):
        """Test searching for commands."""
        result = runner.invoke(main, ["search", "batch"])
        assert result.exit_code == 0
        assert "sbatch" in result.output

    def test_search_no_results(self, runner):
        """Test search with no matches."""
        result = runner.invoke(main, ["search", "xyznonexistent"])
        assert result.exit_code == 0
        assert "No commands found" in result.output

    def test_search_case_insensitive(self, runner):
        """Test case-insensitive search."""
        result = runner.invoke(main, ["search", "BATCH"])
        assert result.exit_code == 0
        assert "sbatch" in result.output


class TestCLIShow:
    """Test the show subcommand."""

    def test_show_existing_command(self, runner):
        """Test showing details of existing command."""
        result = runner.invoke(main, ["show", "sbatch"])
        assert result.exit_code == 0
        assert "sbatch" in result.output

    def test_show_nonexistent_command(self, runner):
        """Test showing nonexistent command."""
        result = runner.invoke(main, ["show", "nonexistent"])
        assert result.exit_code == 1
        assert "not found" in result.output


class TestCLICategories:
    """Test the categories subcommand."""

    def test_categories_shows_tree(self, runner):
        """Test categories shows a tree view."""
        result = runner.invoke(main, ["categories"])
        assert result.exit_code == 0
        assert "Slurm Commands" in result.output


class TestCLIConfig:
    """Test the config subcommand."""

    def test_config_shows_settings(self, runner):
        """Test config displays current settings."""
        result = runner.invoke(main, ["config"])
        assert result.exit_code == 0
        assert "Theme" in result.output
        assert "Pager" in result.output


class TestBuildRegistry:
    """Test the _build_registry helper."""

    def test_build_registry_returns_populated_registry(self):
        """Test that _build_registry creates a populated registry."""
        registry = _build_registry()
        assert registry.size() == 14

    def test_build_registry_includes_slurm_commands(self):
        """Test registry includes standard Slurm commands."""
        registry = _build_registry()
        assert registry.get("sbatch") is not None
        assert registry.get("squeue") is not None

    def test_build_registry_includes_custom_commands(self):
        """Test registry includes custom commands."""
        registry = _build_registry()
        assert registry.get("spart") is not None
        assert registry.get("find-best-partition") is not None
