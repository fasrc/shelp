"""
Command registry for managing Shelp commands.

This module provides the CommandRegistry class for registering, retrieving,
searching, and managing commands in the Shelp system.
"""

import re
from collections import defaultdict
from typing import Literal

from shelp.errors import CommandNotFoundError
from shelp.models import Command, CommandCategory


class CommandRegistry:
    """
    Central registry for managing Shelp commands.

    The CommandRegistry maintains a collection of Command objects with
    efficient lookup and search capabilities. It provides methods for
    registering commands, retrieving them by various criteria, and
    searching across command metadata.

    Attributes:
        _commands: Dictionary mapping command names to Command objects.
        _category_index: Dictionary mapping categories to lists of command names.
    """

    def __init__(self) -> None:
        """Initialize an empty command registry."""
        self._commands: dict[str, Command] = {}
        self._category_index: dict[CommandCategory, list[str]] = defaultdict(list)

    def register(self, command: Command) -> None:
        """
        Register a command in the registry.

        Args:
            command: The Command object to register.

        Raises:
            ValueError: If a command with the same name is already registered.
            TypeError: If command is not a Command instance.
        """
        if not isinstance(command, Command):
            raise TypeError(f"Expected Command instance, got {type(command)}")

        if command.name in self._commands:
            raise ValueError(
                f"Command '{command.name}' is already registered"
            )

        self._commands[command.name] = command
        self._category_index[command.category].append(command.name)

    def get(self, name: str) -> Command | None:
        """
        Retrieve a command by name.

        Args:
            name: The name of the command to retrieve.

        Returns:
            The Command object if found, None otherwise.
        """
        return self._commands.get(name)

    def get_strict(self, name: str) -> Command:
        """
        Retrieve a command by name, raising an error if not found.

        Args:
            name: The name of the command to retrieve.

        Returns:
            The Command object.

        Raises:
            CommandNotFoundError: If the command is not found.
        """
        command = self._commands.get(name)
        if command is None:
            raise CommandNotFoundError(name)
        return command

    def search(
        self, query: str, case_sensitive: bool = False
    ) -> list[Command]:
        """
        Search commands using regex patterns across command metadata.

        Searches across command name, short_description, long_description,
        examples, and tips. Results are returned in the order they are found.

        Args:
            query: A regex pattern to search for.
            case_sensitive: Whether the search should be case-sensitive.

        Returns:
            List of Command objects matching the search query.

        Raises:
            re.error: If the query is not a valid regex pattern.
        """
        flags = 0 if case_sensitive else re.IGNORECASE

        try:
            pattern = re.compile(query, flags)
        except re.error as e:
            raise re.error(f"Invalid regex pattern: {query}") from e

        results: list[Command] = []

        for command in self._commands.values():
            # Search in multiple fields
            search_text = (
                f"{command.name} {command.short_description} "
                f"{command.long_description} "
                f"{' '.join(command.examples)} {' '.join(command.tips)}"
            )

            if pattern.search(search_text):
                results.append(command)

        return results

    def get_by_category(self, category: CommandCategory) -> list[Command]:
        """
        Retrieve all commands in a specific category.

        Args:
            category: The CommandCategory to filter by.

        Returns:
            List of Command objects in the specified category,
            sorted by command name.
        """
        command_names = self._category_index.get(category, [])
        commands = [self._commands[name] for name in command_names]
        return sorted(commands, key=lambda c: c.name)

    def list_all(
        self, sort_by: Literal["name", "category"] = "name"
    ) -> list[Command]:
        """
        List all registered commands.

        Args:
            sort_by: How to sort results: "name" or "category".

        Returns:
            List of all Command objects, sorted as specified.

        Raises:
            ValueError: If sort_by is not "name" or "category".
        """
        if sort_by not in ("name", "category"):
            raise ValueError(
                f"sort_by must be 'name' or 'category', got {sort_by!r}"
            )

        all_commands = list(self._commands.values())

        if sort_by == "name":
            return sorted(all_commands, key=lambda c: c.name)
        else:  # sort_by == "category"
            return sorted(
                all_commands,
                key=lambda c: (c.category.value, c.name),
            )

    def get_related(self, command_name: str) -> list[Command]:
        """
        Get all commands related to a specific command.

        Args:
            command_name: The name of the command to find relations for.

        Returns:
            List of related Command objects.

        Raises:
            CommandNotFoundError: If the command is not found.
        """
        command = self.get_strict(command_name)
        related = []

        for related_name in command.related_commands:
            related_cmd = self.get(related_name)
            if related_cmd is not None:
                related.append(related_cmd)

        return related

    def size(self) -> int:
        """
        Get the total number of registered commands.

        Returns:
            The number of commands in the registry.
        """
        return len(self._commands)

    def exists(self, name: str) -> bool:
        """
        Check if a command is registered.

        Args:
            name: The name of the command to check.

        Returns:
            True if the command is registered, False otherwise.
        """
        return name in self._commands

    def get_categories(self) -> list[CommandCategory]:
        """
        Get all categories that have registered commands.

        Returns:
            List of CommandCategory enums with registered commands.
        """
        return sorted(
            self._category_index.keys(),
            key=lambda c: c.value,
        )
