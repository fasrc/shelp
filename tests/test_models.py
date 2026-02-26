"""Tests for Shelp data models (Command and UserConfig)."""

import pytest

from shelp.models import Command, CommandCategory, UserConfig


class TestCommandDefaults:
    """Test Command with default values."""

    def test_command_default_values(self):
        """Test that Command defaults work correctly."""
        cmd = Command(
            name="test",
            category=CommandCategory.JOB_MANAGEMENT,
            short_description="A test command",
            long_description="Test long description",
        )
        assert cmd.name == "test"
        assert cmd.category == CommandCategory.JOB_MANAGEMENT
        assert cmd.examples == []
        assert cmd.related_commands == []
        assert cmd.tips == []
        assert cmd.is_custom is False
        assert cmd.source is None

    def test_command_with_all_fields(self):
        """Test Command creation with all fields populated."""
        cmd = Command(
            name="squeue",
            category=CommandCategory.JOB_MANAGEMENT,
            short_description="Display job queue",
            long_description="Shows current jobs in the queue.",
            examples=["squeue", "squeue --user=$USER"],
            related_commands=["sbatch", "scancel"],
            tips=["Check queue status", "Filter by user"],
            is_custom=False,
            source="slurm",
        )
        assert cmd.name == "squeue"
        assert len(cmd.examples) == 2
        assert len(cmd.related_commands) == 2
        assert len(cmd.tips) == 2
        assert cmd.source == "slurm"


class TestCommandValidation:
    """Test Command validation in __post_init__."""

    def test_command_empty_name_raises_valueerror(self):
        """Test that empty command name raises ValueError."""
        with pytest.raises(ValueError, match="Command name cannot be empty"):
            Command(
                name="",
                category=CommandCategory.JOB_MANAGEMENT,
                short_description="Test",
                long_description="Test",
            )

    def test_command_whitespace_name_raises_valueerror(self):
        """Test that whitespace-only name raises ValueError."""
        with pytest.raises(ValueError, match="Command name cannot be empty"):
            Command(
                name="   ",
                category=CommandCategory.JOB_MANAGEMENT,
                short_description="Test",
                long_description="Test",
            )

    def test_command_empty_short_description_raises_valueerror(self):
        """Test that empty short_description raises ValueError."""
        with pytest.raises(ValueError, match="short_description cannot be empty"):
            Command(
                name="test",
                category=CommandCategory.JOB_MANAGEMENT,
                short_description="",
                long_description="Test",
            )

    def test_command_empty_long_description_raises_valueerror(self):
        """Test that empty long_description raises ValueError."""
        with pytest.raises(ValueError, match="long_description cannot be empty"):
            Command(
                name="test",
                category=CommandCategory.JOB_MANAGEMENT,
                short_description="Short",
                long_description="",
            )


class TestCommandCategory:
    """Test CommandCategory enum."""

    def test_all_categories_exist(self):
        """Test that all expected categories are defined."""
        categories = [
            CommandCategory.JOB_MANAGEMENT,
            CommandCategory.INFORMATION,
            CommandCategory.ACCOUNTING,
            CommandCategory.CUSTOM_TOOLS,
            CommandCategory.USER_DEFINED,
        ]
        assert len(categories) == 5

    def test_category_values(self):
        """Test category enum values."""
        assert CommandCategory.JOB_MANAGEMENT.value == "job_management"
        assert CommandCategory.INFORMATION.value == "information"
        assert CommandCategory.ACCOUNTING.value == "accounting"
        assert CommandCategory.CUSTOM_TOOLS.value == "custom_tools"
        assert CommandCategory.USER_DEFINED.value == "user_defined"

    def test_command_with_different_categories(self):
        """Test Command creation with different categories."""
        for category in CommandCategory:
            cmd = Command(
                name=f"test-{category.value}",
                category=category,
                short_description="Test",
                long_description="Test",
            )
            assert cmd.category == category


class TestCommandStringRepresentation:
    """Test Command string representations."""

    def test_command_str(self):
        """Test Command __str__ method."""
        cmd = Command(
            name="sbatch",
            category=CommandCategory.JOB_MANAGEMENT,
            short_description="Submit batch",
            long_description="Submit batch job",
        )
        assert str(cmd) == "sbatch (job_management)"

    def test_command_repr(self):
        """Test Command __repr__ method."""
        cmd = Command(
            name="squeue",
            category=CommandCategory.INFORMATION,
            short_description="Show queue",
            long_description="Show queue status",
            is_custom=False,
        )
        repr_str = repr(cmd)
        assert "squeue" in repr_str
        assert "INFORMATION" in repr_str
        assert "is_custom=False" in repr_str


class TestUserConfigDefaults:
    """Test UserConfig with default values."""

    def test_userconfig_defaults(self):
        """Test that UserConfig has correct defaults."""
        config = UserConfig()
        assert config.theme == "default"
        assert config.pager == "less"
        assert config.auto_search is True
        assert config.show_tips is True
        assert config.custom_command_dirs == []
        assert config.aliases == {}

    def test_userconfig_custom_values(self):
        """Test UserConfig creation with custom values."""
        config = UserConfig(
            theme="solarized",
            pager="more",
            auto_search=False,
            show_tips=False,
            custom_command_dirs=["/path/to/plugins"],
            aliases={"sq": "squeue"},
        )
        assert config.theme == "solarized"
        assert config.pager == "more"
        assert config.auto_search is False
        assert config.show_tips is False
        assert config.custom_command_dirs == ["/path/to/plugins"]
        assert config.aliases == {"sq": "squeue"}


class TestUserConfigValidation:
    """Test UserConfig validation in __post_init__."""

    def test_userconfig_empty_theme_raises_valueerror(self):
        """Test that empty theme raises ValueError."""
        with pytest.raises(ValueError, match="Theme cannot be empty"):
            UserConfig(theme="")

    def test_userconfig_whitespace_theme_raises_valueerror(self):
        """Test that whitespace-only theme raises ValueError."""
        with pytest.raises(ValueError, match="Theme cannot be empty"):
            UserConfig(theme="   ")

    def test_userconfig_empty_pager_raises_valueerror(self):
        """Test that empty pager raises ValueError."""
        with pytest.raises(ValueError, match="Pager cannot be empty"):
            UserConfig(pager="")

    def test_userconfig_whitespace_pager_raises_valueerror(self):
        """Test that whitespace-only pager raises ValueError."""
        with pytest.raises(ValueError, match="Pager cannot be empty"):
            UserConfig(pager="   ")


class TestUserConfigAliases:
    """Test UserConfig alias management."""

    def test_add_alias(self):
        """Test adding an alias."""
        config = UserConfig()
        config.add_alias("sq", "squeue")
        assert config.aliases["sq"] == "squeue"
        assert config.get_alias("sq") == "squeue"

    def test_add_multiple_aliases(self):
        """Test adding multiple aliases."""
        config = UserConfig()
        config.add_alias("sq", "squeue")
        config.add_alias("sb", "sbatch")
        config.add_alias("sc", "scancel")
        assert len(config.aliases) == 3

    def test_update_existing_alias(self):
        """Test that add_alias can update existing aliases."""
        config = UserConfig()
        config.add_alias("sq", "squeue")
        config.add_alias("sq", "sbatch")
        assert config.get_alias("sq") == "sbatch"

    def test_get_nonexistent_alias(self):
        """Test that get_alias returns None for nonexistent aliases."""
        config = UserConfig()
        assert config.get_alias("nonexistent") is None

    def test_add_alias_empty_alias_raises_valueerror(self):
        """Test that adding empty alias raises ValueError."""
        config = UserConfig()
        with pytest.raises(ValueError, match="Alias cannot be empty"):
            config.add_alias("", "squeue")

    def test_add_alias_empty_command_raises_valueerror(self):
        """Test that adding alias to empty command raises ValueError."""
        config = UserConfig()
        with pytest.raises(ValueError, match="Command cannot be empty"):
            config.add_alias("sq", "")

    def test_add_alias_whitespace_alias_raises_valueerror(self):
        """Test that whitespace-only alias raises ValueError."""
        config = UserConfig()
        with pytest.raises(ValueError, match="Alias cannot be empty"):
            config.add_alias("   ", "squeue")

    def test_add_alias_whitespace_command_raises_valueerror(self):
        """Test that whitespace-only command raises ValueError."""
        config = UserConfig()
        with pytest.raises(ValueError, match="Command cannot be empty"):
            config.add_alias("sq", "   ")
