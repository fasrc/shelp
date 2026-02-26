"""
Data models for the Shelp package.

This module defines the core data structures used throughout the application,
including command metadata, categories, and user configuration.
"""

from dataclasses import dataclass, field
from enum import Enum


class CommandCategory(Enum):
    """
    Enumeration of command categories in Shelp.

    Categories are used to organize and group related Slurm commands
    for easier discovery and navigation.
    """

    JOB_MANAGEMENT = "job_management"
    """Commands for submitting, managing, and canceling jobs."""

    INFORMATION = "information"
    """Commands for querying cluster status and information."""

    ACCOUNTING = "accounting"
    """Commands for job accounting and resource usage reporting."""

    CUSTOM_TOOLS = "custom_tools"
    """Custom helper tools built on top of Slurm commands."""

    USER_DEFINED = "user_defined"
    """User-defined custom commands loaded from plugins."""


@dataclass
class Command:
    """
    Represents a single command in the Shelp system.

    A command contains metadata about a Slurm command or custom tool,
    including its description, usage examples, related commands, and tips.

    Attributes:
        name: The command name (e.g., 'squeue', 'sbatch').
        category: The CommandCategory this command belongs to.
        short_description: A brief one-line description of the command.
        long_description: A detailed 2-3 sentence explanation of what
                         the command does and when to use it.
        examples: List of example command invocations with explanations.
        related_commands: List of names of related/similar commands.
        tips: List of helpful tips and best practices for using the command.
        is_custom: Whether this is a custom command (not a standard Slurm command).
        source: Optional source of the command (e.g., 'slurm', 'plugin_name').
    """

    name: str
    category: CommandCategory
    short_description: str
    long_description: str
    examples: list[str] = field(default_factory=list)
    related_commands: list[str] = field(default_factory=list)
    tips: list[str] = field(default_factory=list)
    is_custom: bool = False
    source: str | None = None

    def __post_init__(self) -> None:
        """
        Validate command data after initialization.

        Raises:
            ValueError: If required fields are empty or invalid.
        """
        if not self.name or not self.name.strip():
            raise ValueError("Command name cannot be empty")
        if not self.short_description or not self.short_description.strip():
            raise ValueError("Command short_description cannot be empty")
        if not self.long_description or not self.long_description.strip():
            raise ValueError("Command long_description cannot be empty")

    def __str__(self) -> str:
        """Return a string representation of the command."""
        return f"{self.name} ({self.category.value})"

    def __repr__(self) -> str:
        """Return a detailed representation of the command."""
        return (
            f"Command(name={self.name!r}, category={self.category}, "
            f"is_custom={self.is_custom})"
        )


@dataclass
class UserConfig:
    """
    Represents user configuration for the Shelp application.

    Configuration includes preferences for display, behavior, and
    custom command plugins.

    Attributes:
        theme: Display theme (e.g., 'default', 'dark', 'light').
        pager: Pager application to use for help display (e.g., 'less', 'more').
        auto_search: Whether to auto-search when entering queries.
        show_tips: Whether to display tips when showing command help.
        custom_command_dirs: List of directories containing custom command plugins.
        aliases: Dictionary mapping custom aliases to command names.
    """

    theme: str = "default"
    pager: str = "less"
    auto_search: bool = True
    show_tips: bool = True
    custom_command_dirs: list[str] = field(default_factory=list)
    aliases: dict[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """
        Validate configuration after initialization.

        Raises:
            ValueError: If configuration values are invalid.
        """
        if not self.theme or not self.theme.strip():
            raise ValueError("Theme cannot be empty")
        if not self.pager or not self.pager.strip():
            raise ValueError("Pager cannot be empty")

    def add_alias(self, alias: str, command: str) -> None:
        """
        Add or update a command alias.

        Args:
            alias: The alias name.
            command: The command name to alias to.

        Raises:
            ValueError: If alias or command is empty.
        """
        if not alias or not alias.strip():
            raise ValueError("Alias cannot be empty")
        if not command or not command.strip():
            raise ValueError("Command cannot be empty")
        self.aliases[alias] = command

    def get_alias(self, alias: str) -> str | None:
        """
        Retrieve a command alias.

        Args:
            alias: The alias name to look up.

        Returns:
            The command name if the alias exists, None otherwise.
        """
        return self.aliases.get(alias)
