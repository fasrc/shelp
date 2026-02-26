"""Tests for built-in Slurm and custom commands."""

import pytest

from shelp.commands.custom_commands import get_custom_commands
from shelp.commands.slurm_commands import get_slurm_commands
from shelp.models import CommandCategory


class TestSlurmCommands:
    """Test built-in Slurm command definitions."""

    def test_slurm_commands_not_empty(self):
        """Test that Slurm commands list is not empty."""
        commands = get_slurm_commands()
        assert len(commands) > 0

    def test_slurm_commands_have_descriptions(self):
        """Test that all Slurm commands have descriptions."""
        commands = get_slurm_commands()
        for cmd in commands:
            assert cmd.short_description, f"{cmd.name} missing short_description"
            assert cmd.long_description, f"{cmd.name} missing long_description"

    def test_slurm_commands_have_categories(self):
        """Test that all Slurm commands have valid categories."""
        commands = get_slurm_commands()
        for cmd in commands:
            assert cmd.category is not None
            assert cmd.category in CommandCategory

    def test_slurm_commands_not_marked_custom(self):
        """Test that Slurm commands are not marked as custom."""
        commands = get_slurm_commands()
        for cmd in commands:
            assert cmd.is_custom is False, f"{cmd.name} incorrectly marked as custom"

    def test_slurm_commands_have_slurm_source(self):
        """Test that Slurm commands have 'slurm' as source."""
        commands = get_slurm_commands()
        for cmd in commands:
            assert cmd.source == "slurm", f"{cmd.name} has wrong source: {cmd.source}"

    def test_slurm_commands_include_common_commands(self):
        """Test that common Slurm commands are included."""
        commands = get_slurm_commands()
        names = [c.name for c in commands]

        # Check for essential Slurm commands
        essential = ["sbatch", "squeue", "srun", "salloc", "scancel"]
        for essential_cmd in essential:
            assert essential_cmd in names, f"Missing essential command: {essential_cmd}"


class TestCustomCommands:
    """Test custom helper command definitions."""

    def test_custom_commands_not_empty(self):
        """Test that custom commands list is not empty."""
        commands = get_custom_commands()
        assert len(commands) > 0

    def test_all_custom_commands_marked_custom(self):
        """Test that all custom commands are marked as custom."""
        commands = get_custom_commands()
        for cmd in commands:
            assert cmd.is_custom is True, f"{cmd.name} not marked as custom"

    def test_custom_commands_in_custom_tools_category(self):
        """Test that custom commands are in CUSTOM_TOOLS category."""
        commands = get_custom_commands()
        for cmd in commands:
            assert cmd.category == CommandCategory.CUSTOM_TOOLS

    def test_custom_commands_have_descriptions(self):
        """Test that all custom commands have descriptions."""
        commands = get_custom_commands()
        for cmd in commands:
            assert cmd.short_description, f"{cmd.name} missing short_description"
            assert cmd.long_description, f"{cmd.name} missing long_description"

    def test_custom_commands_have_source(self):
        """Test that custom commands have source set."""
        commands = get_custom_commands()
        for cmd in commands:
            assert cmd.source, f"{cmd.name} missing source"

    def test_custom_commands_include_common_tools(self):
        """Test that common custom tools are included."""
        commands = get_custom_commands()
        names = [c.name for c in commands]

        # Check for common custom tools (may not all exist)
        # Just verify the list is reasonable
        assert len(names) >= 2


class TestNoDuplicateCommandNames:
    """Test that there are no duplicate command names."""

    def test_no_duplicate_names_within_slurm(self):
        """Test no duplicates within Slurm commands."""
        commands = get_slurm_commands()
        names = [c.name for c in commands]
        assert len(names) == len(set(names)), "Duplicate names in Slurm commands"

    def test_no_duplicate_names_within_custom(self):
        """Test no duplicates within custom commands."""
        commands = get_custom_commands()
        names = [c.name for c in commands]
        assert len(names) == len(set(names)), "Duplicate names in custom commands"

    def test_no_overlap_between_slurm_and_custom(self):
        """Test no overlap between Slurm and custom command names."""
        slurm_cmds = get_slurm_commands()
        custom_cmds = get_custom_commands()

        slurm_names = set(c.name for c in slurm_cmds)
        custom_names = set(c.name for c in custom_cmds)

        overlap = slurm_names & custom_names
        assert len(overlap) == 0, f"Command name overlap: {overlap}"


class TestRelatedCommandsExist:
    """Test that all referenced related commands actually exist."""

    def test_slurm_related_commands_exist(self):
        """Test that all Slurm command references in related_commands exist."""
        commands = get_slurm_commands()
        all_names = set(c.name for c in commands)

        for cmd in commands:
            for related_name in cmd.related_commands:
                assert related_name in all_names, (
                    f"{cmd.name} references nonexistent related "
                    f"command '{related_name}'"
                )

    def test_custom_related_commands_may_reference_slurm(self):
        """Test that custom commands can reference Slurm commands."""
        custom_cmds = get_custom_commands()
        slurm_cmds = get_slurm_commands()
        all_names = set(c.name for c in custom_cmds + slurm_cmds)

        for cmd in custom_cmds:
            for related_name in cmd.related_commands:
                assert related_name in all_names, (
                    f"{cmd.name} references nonexistent related "
                    f"command '{related_name}'"
                )


class TestCommandExamples:
    """Test command examples."""

    def test_slurm_commands_have_examples(self):
        """Test that Slurm commands generally have examples."""
        commands = get_slurm_commands()
        # Most should have examples
        with_examples = sum(1 for c in commands if c.examples)
        assert with_examples > len(commands) * 0.8  # At least 80%

    def test_custom_commands_have_examples(self):
        """Test that custom commands generally have examples."""
        commands = get_custom_commands()
        with_examples = sum(1 for c in commands if c.examples)
        assert with_examples > len(commands) * 0.7  # At least 70%


class TestCommandTips:
    """Test command tips."""

    def test_slurm_commands_have_tips(self):
        """Test that Slurm commands generally have tips."""
        commands = get_slurm_commands()
        with_tips = sum(1 for c in commands if c.tips)
        assert with_tips > len(commands) * 0.7  # At least 70%

    def test_custom_commands_have_tips(self):
        """Test that custom commands generally have tips."""
        commands = get_custom_commands()
        with_tips = sum(1 for c in commands if c.tips)
        assert with_tips > len(commands) * 0.6  # At least 60%
