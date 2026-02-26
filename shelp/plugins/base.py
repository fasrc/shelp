"""
Abstract base class for Shelp plugins.

This module defines the interface that all Shelp plugins must implement,
including optional lifecycle hooks for plugin initialization and cleanup.
"""

from abc import ABC, abstractmethod

from shelp.models import Command


class ShelpPlugin(ABC):
    """
    Abstract base class for all Shelp plugins.

    Plugins extending this class can provide custom commands, tools, and
    extensions to the Shelp system. They must implement the required
    abstract methods and can optionally override lifecycle hooks.

    A plugin is responsible for defining and managing a collection of
    custom commands that extend the functionality of Shelp.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """
        Return the name of the plugin.

        This should be a unique, descriptive identifier for the plugin.
        Example: "custom_slurm_tools" or "hpc_utilities"

        Returns:
            str: The plugin name.
        """
        pass

    @property
    @abstractmethod
    def version(self) -> str:
        """
        Return the version of the plugin.

        Should follow semantic versioning (e.g., "1.0.0", "0.2.5").

        Returns:
            str: The plugin version string.
        """
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """
        Return a brief description of the plugin.

        This should explain what the plugin does and what custom
        commands or features it provides.

        Returns:
            str: A brief description of the plugin's purpose.
        """
        pass

    @abstractmethod
    def get_commands(self) -> list[Command]:
        """
        Return the list of commands provided by this plugin.

        Each Command returned should have all required fields populated
        and is_custom set to True. The source field should be set to
        the plugin name for easy tracking.

        Returns:
            list[Command]: A list of Command objects provided by this plugin.
                          Can be empty if the plugin provides no commands.

        Raises:
            Exception: Subclasses may raise exceptions if command
                      initialization fails. These are caught and logged
                      by the plugin loader.
        """
        pass

    def on_load(self) -> None:
        """
        Called when the plugin is successfully loaded.

        Subclasses can override this method to perform initialization tasks
        such as validating dependencies, reading configuration files,
        or setting up internal state.

        This method is called after the plugin instance is created but before
        get_commands() is called during the loading process.

        Raises:
            Exception: If initialization fails, any exception raised here
                      will be caught and logged, and the plugin will be
                      considered failed to load.
        """
        pass

    def on_unload(self) -> None:
        """
        Called when the plugin is being unloaded.

        Subclasses can override this method to perform cleanup tasks
        such as closing file handles, stopping background processes,
        or flushing cached data.

        This method is called when Shelp is shutting down or when the
        plugin is being removed from the system.

        Raises:
            Exception: If cleanup fails, any exception raised here
                      should be logged and should not prevent other
                      plugins from being unloaded.
        """
        pass
