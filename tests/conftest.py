"""Shared pytest fixtures for Shelp tests."""

import tempfile
from pathlib import Path

import pytest

from shelp.config import ConfigManager
from shelp.models import Command, CommandCategory, UserConfig
from shelp.registry import CommandRegistry


@pytest.fixture
def sample_command():
    """Fixture: A single sample Command object."""
    return Command(
        name="test-command",
        category=CommandCategory.JOB_MANAGEMENT,
        short_description="A test command",
        long_description="This is a test command for unit testing.",
        examples=["test-command --help", "test-command --version"],
        related_commands=["squeue"],
        tips=["This is a helpful tip"],
        is_custom=False,
        source="test",
    )


@pytest.fixture
def sample_commands():
    """Fixture: A diverse list of Command objects across different categories."""
    return [
        Command(
            name="sbatch",
            category=CommandCategory.JOB_MANAGEMENT,
            short_description="Submit batch job",
            long_description="Submit a batch job to the scheduler.",
            examples=["sbatch script.sh"],
            related_commands=["squeue"],
            tips=["Use sbatch for long-running jobs"],
            is_custom=False,
            source="slurm",
        ),
        Command(
            name="squeue",
            category=CommandCategory.JOB_MANAGEMENT,
            short_description="View job queue",
            long_description="Display the current job queue.",
            examples=["squeue", "squeue --user=$USER"],
            related_commands=["sbatch"],
            tips=["Check queue before submitting"],
            is_custom=False,
            source="slurm",
        ),
        Command(
            name="sinfo",
            category=CommandCategory.INFORMATION,
            short_description="View cluster information",
            long_description="Display cluster status and node information.",
            examples=["sinfo", "sinfo --all"],
            related_commands=["squeue"],
            tips=["Use sinfo to check available partitions"],
            is_custom=False,
            source="slurm",
        ),
        Command(
            name="sacct",
            category=CommandCategory.ACCOUNTING,
            short_description="View job accounting data",
            long_description="Display completed job accounting information.",
            examples=["sacct", "sacct --user=$USER"],
            related_commands=["sbatch"],
            tips=["Check job history with sacct"],
            is_custom=False,
            source="slurm",
        ),
        Command(
            name="spart",
            category=CommandCategory.CUSTOM_TOOLS,
            short_description="Show available partitions",
            long_description="Display partition details in user-friendly format.",
            examples=["spart"],
            related_commands=["sinfo"],
            tips=["Use spart to identify available partitions"],
            is_custom=True,
            source="shelp",
        ),
    ]


@pytest.fixture
def registry(sample_commands):
    """Fixture: A pre-populated CommandRegistry."""
    reg = CommandRegistry()
    for cmd in sample_commands:
        reg.register(cmd)
    return reg


@pytest.fixture
def tmp_config_dir(tmp_path):
    """Fixture: Temporary directory for config tests."""
    config_dir = tmp_path / ".config" / "shelp"
    config_dir.mkdir(parents=True)
    return config_dir


@pytest.fixture
def tmp_plugin_dir(tmp_path):
    """Fixture: Temporary directory with sample YAML plugins."""
    plugin_dir = tmp_path / "plugins"
    plugin_dir.mkdir()

    # Create a sample YAML plugin
    yaml_plugin = plugin_dir / "test_plugin.yaml"
    yaml_plugin.write_text(
        """commands:
  - name: custom-test
    category: CUSTOM_TOOLS
    short_description: "A custom test command"
    long_description: "This is a test custom command loaded from YAML."
    examples:
      - "custom-test --help"
    related_commands:
      - "sbatch"
    tips:
      - "This is a custom command tip"
"""
    )

    # Create another YAML plugin with multiple commands
    yaml_plugin2 = plugin_dir / "utilities.yaml"
    yaml_plugin2.write_text(
        """commands:
  - name: util-one
    category: CUSTOM_TOOLS
    short_description: "First utility"
    long_description: "First utility command."
    examples:
      - "util-one"
    related_commands: []
    tips: []
  - name: util-two
    category: CUSTOM_TOOLS
    short_description: "Second utility"
    long_description: "Second utility command."
    examples:
      - "util-two"
    related_commands: []
    tips: []
"""
    )

    return plugin_dir


@pytest.fixture
def config_with_custom_dirs(tmp_config_dir, tmp_plugin_dir):
    """Fixture: ConfigManager with custom plugin directories configured."""
    config_file = tmp_config_dir / "config.yaml"
    config_file.write_text(
        f"""theme: default
pager: less
auto_search: true
show_tips: true
custom_command_dirs:
  - {tmp_plugin_dir}
aliases: {{}}
"""
    )
    return ConfigManager(config_file)
