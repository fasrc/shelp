"""Tests for CommandRegistry."""

import re

import pytest

from shelp.errors import CommandNotFoundError
from shelp.models import Command, CommandCategory
from shelp.registry import CommandRegistry


class TestRegistryRegisterAndGet:
    """Test basic registration and retrieval."""

    def test_register_and_get_command(self, sample_command):
        """Test registering and retrieving a command."""
        registry = CommandRegistry()
        registry.register(sample_command)
        assert registry.get("test-command") == sample_command

    def test_get_nonexistent_returns_none(self, registry):
        """Test that getting nonexistent command returns None."""
        result = registry.get("nonexistent")
        assert result is None

    def test_register_duplicate_raises_valueerror(self, sample_command):
        """Test that registering duplicate command name raises ValueError."""
        registry = CommandRegistry()
        registry.register(sample_command)
        with pytest.raises(ValueError, match="already registered"):
            registry.register(sample_command)

    def test_register_non_command_raises_typeerror(self):
        """Test that registering non-Command object raises TypeError."""
        registry = CommandRegistry()
        with pytest.raises(TypeError, match="Expected Command instance"):
            registry.register("not a command")

    def test_register_dict_raises_typeerror(self):
        """Test that registering dict raises TypeError."""
        registry = CommandRegistry()
        with pytest.raises(TypeError, match="Expected Command instance"):
            registry.register({})

    def test_get_strict_existing_command(self, sample_command):
        """Test get_strict with existing command."""
        registry = CommandRegistry()
        registry.register(sample_command)
        result = registry.get_strict("test-command")
        assert result == sample_command

    def test_get_strict_nonexistent_raises_error(self, registry):
        """Test that get_strict raises CommandNotFoundError for missing command."""
        with pytest.raises(CommandNotFoundError):
            registry.get_strict("nonexistent")


class TestSearchByName:
    """Test search functionality by command name."""

    def test_search_exact_name(self, registry):
        """Test searching for exact command name."""
        results = registry.search("sbatch")
        assert len(results) >= 1
        assert any(r.name == "sbatch" for r in results)

    def test_search_partial_name(self, registry):
        """Test searching for partial command name."""
        results = registry.search("queue")
        assert len(results) >= 1

    def test_search_case_insensitive(self, registry):
        """Test case-insensitive search."""
        results_lower = registry.search("sbatch")
        results_upper = registry.search("SBATCH")
        assert len(results_lower) == len(results_upper)

    def test_search_empty_query_returns_all(self, registry):
        """Test that empty search query returns all commands (matches everything)."""
        results = registry.search("")
        assert len(results) == registry.size()

    def test_search_invalid_regex_raises_error(self, registry):
        """Test that invalid regex pattern raises error."""
        with pytest.raises(re.error):
            registry.search("[invalid(regex")


class TestSearchByDescription:
    """Test searching by description fields."""

    def test_search_short_description(self, registry):
        """Test searching in short descriptions."""
        results = registry.search("batch")
        assert len(results) > 0

    def test_search_long_description(self, registry):
        """Test searching in long descriptions."""
        results = registry.search("job")
        assert len(results) > 0

    def test_search_no_matches(self, registry):
        """Test search with no matches returns empty list."""
        results = registry.search("xyz_nonexistent_xyz")
        assert results == []


class TestGetByCategory:
    """Test retrieving commands by category."""

    def test_get_by_job_management_category(self, registry):
        """Test getting all job management commands."""
        results = registry.get_by_category(
            CommandCategory.JOB_MANAGEMENT
        )
        assert len(results) >= 2
        assert all(c.category == CommandCategory.JOB_MANAGEMENT for c in results)

    def test_get_by_information_category(self, registry):
        """Test getting all information commands."""
        results = registry.get_by_category(CommandCategory.INFORMATION)
        assert len(results) >= 1
        assert all(c.category == CommandCategory.INFORMATION for c in results)

    def test_get_by_accounting_category(self, registry):
        """Test getting all accounting commands."""
        results = registry.get_by_category(CommandCategory.ACCOUNTING)
        assert len(results) >= 1

    def test_get_by_custom_tools_category(self, registry):
        """Test getting all custom tools."""
        results = registry.get_by_category(CommandCategory.CUSTOM_TOOLS)
        assert len(results) >= 1
        assert all(c.is_custom for c in results)

    def test_get_by_category_sorted_by_name(self, registry):
        """Test that results are sorted by command name."""
        results = registry.get_by_category(
            CommandCategory.JOB_MANAGEMENT
        )
        names = [c.name for c in results]
        assert names == sorted(names)

    def test_get_by_empty_category(self):
        """Test getting commands from category with no commands."""
        registry = CommandRegistry()
        results = registry.get_by_category(CommandCategory.JOB_MANAGEMENT)
        assert results == []


class TestListAll:
    """Test listing all commands."""

    def test_list_all_sorted_by_name(self, registry):
        """Test listing all commands sorted by name."""
        results = registry.list_all(sort_by="name")
        names = [c.name for c in results]
        assert names == sorted(names)

    def test_list_all_sorted_by_category(self, registry):
        """Test listing all commands sorted by category."""
        results = registry.list_all(sort_by="category")
        categories = [c.category.value for c in results]
        # Check that category values are non-decreasing
        assert categories == sorted(categories)

    def test_list_all_invalid_sort_raises_valueerror(self, registry):
        """Test that invalid sort_by raises ValueError."""
        with pytest.raises(ValueError, match="sort_by must be"):
            registry.list_all(sort_by="invalid")

    def test_list_all_returns_all_commands(self, sample_commands):
        """Test that list_all returns all registered commands."""
        registry = CommandRegistry()
        for cmd in sample_commands:
            registry.register(cmd)
        results = registry.list_all()
        assert len(results) == len(sample_commands)

    def test_list_all_empty_registry(self):
        """Test list_all on empty registry."""
        registry = CommandRegistry()
        results = registry.list_all()
        assert results == []


class TestGetRelated:
    """Test retrieving related commands."""

    def test_get_related_commands(self):
        """Test retrieving related commands."""
        registry = CommandRegistry()
        cmd1 = Command(
            name="cmd1",
            category=CommandCategory.JOB_MANAGEMENT,
            short_description="First",
            long_description="First desc",
            related_commands=["cmd2", "cmd3"],
        )
        cmd2 = Command(
            name="cmd2",
            category=CommandCategory.JOB_MANAGEMENT,
            short_description="Second",
            long_description="Second desc",
        )
        cmd3 = Command(
            name="cmd3",
            category=CommandCategory.JOB_MANAGEMENT,
            short_description="Third",
            long_description="Third desc",
        )
        registry.register(cmd1)
        registry.register(cmd2)
        registry.register(cmd3)

        related = registry.get_related("cmd1")
        assert len(related) == 2
        assert cmd2 in related
        assert cmd3 in related

    def test_get_related_nonexistent_command_raises_error(self, registry):
        """Test that get_related for nonexistent command raises error."""
        with pytest.raises(CommandNotFoundError):
            registry.get_related("nonexistent")

    def test_get_related_with_missing_related_command(self):
        """Test get_related when some related commands don't exist."""
        registry = CommandRegistry()
        cmd = Command(
            name="cmd1",
            category=CommandCategory.JOB_MANAGEMENT,
            short_description="First",
            long_description="First desc",
            related_commands=["existing", "nonexistent"],
        )
        existing = Command(
            name="existing",
            category=CommandCategory.JOB_MANAGEMENT,
            short_description="Existing",
            long_description="Existing desc",
        )
        registry.register(cmd)
        registry.register(existing)

        related = registry.get_related("cmd1")
        assert len(related) == 1
        assert related[0] == existing

    def test_get_related_empty_list(self):
        """Test get_related when command has no related commands."""
        registry = CommandRegistry()
        cmd = Command(
            name="lonely",
            category=CommandCategory.JOB_MANAGEMENT,
            short_description="Lonely",
            long_description="Lonely desc",
        )
        registry.register(cmd)
        related = registry.get_related("lonely")
        assert related == []


class TestSize:
    """Test registry size tracking."""

    def test_size_empty_registry(self):
        """Test size of empty registry."""
        registry = CommandRegistry()
        assert registry.size() == 0

    def test_size_after_registration(self, sample_commands):
        """Test size after registering commands."""
        registry = CommandRegistry()
        for i, cmd in enumerate(sample_commands):
            registry.register(cmd)
            assert registry.size() == i + 1

    def test_size_populated_registry(self, registry, sample_commands):
        """Test size of populated registry."""
        assert registry.size() == len(sample_commands)


class TestExists:
    """Test command existence checking."""

    def test_exists_registered_command(self, sample_command):
        """Test that exists returns True for registered command."""
        registry = CommandRegistry()
        registry.register(sample_command)
        assert registry.exists("test-command") is True

    def test_exists_unregistered_command(self, registry):
        """Test that exists returns False for unregistered command."""
        assert registry.exists("nonexistent") is False

    def test_exists_empty_registry(self):
        """Test exists on empty registry."""
        registry = CommandRegistry()
        assert registry.exists("anything") is False


class TestGetCategories:
    """Test category retrieval."""

    def test_get_categories_sorted(self, registry):
        """Test that get_categories returns sorted categories."""
        categories = registry.get_categories()
        assert len(categories) > 0
        # Check that categories are sorted by value
        values = [c.value for c in categories]
        assert values == sorted(values)

    def test_get_categories_no_duplicates(self, registry):
        """Test that each category appears only once."""
        categories = registry.get_categories()
        assert len(categories) == len(set(categories))

    def test_get_categories_empty_registry(self):
        """Test get_categories on empty registry."""
        registry = CommandRegistry()
        categories = registry.get_categories()
        assert categories == []

    def test_get_categories_all_present(self, sample_commands):
        """Test that all categories in registry are returned."""
        registry = CommandRegistry()
        for cmd in sample_commands:
            registry.register(cmd)
        categories = registry.get_categories()
        # Should have categories for all the different commands
        assert len(categories) >= 4  # JOB_MANAGEMENT, INFO, ACCT, CUSTOM_TOOLS
