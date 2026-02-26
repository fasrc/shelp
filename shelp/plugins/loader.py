"""
Plugin loader for discovering and loading Shelp plugins.

This module provides the PluginLoader class which handles loading both
YAML-based plugin definitions and Python plugin modules, with robust
error handling to prevent individual plugin failures from crashing the
entire system.
"""

import importlib.util
import logging
import sys
from pathlib import Path
from typing import Any

import yaml

from shelp.errors import PluginError
from shelp.models import Command, CommandCategory
from shelp.plugins.base import ShelpPlugin

logger = logging.getLogger(__name__)


class PluginLoader:
    """
    Loader for discovering and loading Shelp plugins.

    This class handles loading plugins from multiple sources:
    - YAML files defining custom commands
    - Python modules implementing the ShelpPlugin interface

    The loader is designed to be resilient: if individual plugins fail
    to load, a warning is logged but the loading process continues,
    ensuring that the entire plugin system doesn't crash due to a single
    malformed or buggy plugin.

    Attributes:
        plugin_dirs (list[Path]): List of directories to search for plugins.
    """

    def __init__(self, plugin_dirs: list[Path]) -> None:
        """
        Initialize the PluginLoader.

        Args:
            plugin_dirs: List of Path objects pointing to directories
                        where plugins can be found. Directories should
                        contain either .yaml files (for YAML plugins)
                        or .py files (for Python plugins).
        """
        self.plugin_dirs = [Path(d) for d in plugin_dirs]

    def load_yaml_plugins(self) -> list[Command]:
        """
        Load commands from YAML plugin files.

        Scans all plugin directories for .yaml files and attempts to
        load command definitions from them. Each YAML file can define
        multiple commands.

        YAML format (example):
            commands:
              - name: custom_command
                category: custom_tools
                short_description: "Brief description"
                long_description: "Longer explanation"
                examples:
                  - "custom_command arg1"
                related_commands:
                  - "squeue"
                tips:
                  - "Use this for better performance"

        Returns:
            list[Command]: List of Command objects loaded from YAML files.
                          Returns empty list if no YAML files are found
                          or if all files fail to load.

        Note:
            - Malformed YAML files are logged as warnings but don't crash
            - Missing required command fields are logged as warnings
            - Invalid category names are logged as warnings
            - Each command's is_custom is set to True and source is set
              to the filename (without .yaml extension)
        """
        commands = []

        for plugin_dir in self.plugin_dirs:
            if not plugin_dir.exists():
                logger.debug(
                    f"Plugin directory does not exist: {plugin_dir}"
                )
                continue

            if not plugin_dir.is_dir():
                logger.debug(
                    f"Plugin path is not a directory: {plugin_dir}"
                )
                continue

            # Find all .yaml files in the directory
            yaml_files = list(plugin_dir.glob("*.yaml"))
            yaml_files.extend(plugin_dir.glob("*.yml"))

            for yaml_file in yaml_files:
                try:
                    commands.extend(self._load_yaml_file(yaml_file))
                except Exception as e:
                    logger.warning(
                        f"Failed to load YAML plugin '{yaml_file.name}': {e}"
                    )
                    continue

        return commands

    def _load_yaml_file(self, yaml_file: Path) -> list[Command]:
        """
        Load commands from a single YAML file.

        Args:
            yaml_file: Path to the YAML file to load.

        Returns:
            list[Command]: List of commands defined in the file.

        Raises:
            ValueError: If YAML is malformed or missing required fields.
            yaml.YAMLError: If YAML parsing fails.
        """
        with open(yaml_file, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        if not data:
            logger.warning(f"YAML file is empty: {yaml_file}")
            return []

        if not isinstance(data, dict):
            raise ValueError(
                f"YAML file must contain a dictionary at top level, "
                f"got {type(data).__name__}"
            )

        commands_data = data.get("commands", [])
        if not isinstance(commands_data, list):
            raise ValueError(
                f"'commands' key must map to a list, "
                f"got {type(commands_data).__name__}"
            )

        commands = []
        source = yaml_file.stem  # filename without extension

        for idx, cmd_data in enumerate(commands_data):
            try:
                cmd = self._parse_command_yaml(cmd_data, source)
                if cmd:
                    commands.append(cmd)
            except Exception as e:
                logger.warning(
                    f"Failed to parse command #{idx} in '{yaml_file.name}': {e}"
                )
                continue

        return commands

    def _parse_command_yaml(
        self, cmd_data: Any, source: str
    ) -> Command | None:
        """
        Parse a single command definition from YAML data.

        Args:
            cmd_data: Dictionary containing command definition.
            source: Source identifier (usually filename) for the command.

        Returns:
            Command: Parsed Command object, or None if parsing fails.

        Raises:
            ValueError: If required fields are missing or invalid.
        """
        if not isinstance(cmd_data, dict):
            raise ValueError(
                f"Command must be a dictionary, got {type(cmd_data).__name__}"
            )

        name = cmd_data.get("name", "").strip()
        if not name:
            raise ValueError("Command 'name' is required and cannot be empty")

        category_str = cmd_data.get("category", "").strip()
        if not category_str:
            raise ValueError(
                f"Command '{name}': 'category' is required and cannot be empty"
            )

        # Try to convert category string to CommandCategory enum
        try:
            category = CommandCategory[category_str.upper()]
        except KeyError:
            raise ValueError(
                f"Command '{name}': invalid category '{category_str}'. "
                f"Must be one of: {', '.join(c.name for c in CommandCategory)}"
            )

        short_desc = cmd_data.get("short_description", "").strip()
        if not short_desc:
            raise ValueError(
                f"Command '{name}': 'short_description' is required "
                "and cannot be empty"
            )

        long_desc = cmd_data.get("long_description", "").strip()
        if not long_desc:
            raise ValueError(
                f"Command '{name}': 'long_description' is required "
                "and cannot be empty"
            )

        examples = cmd_data.get("examples", [])
        if not isinstance(examples, list):
            logger.warning(
                f"Command '{name}': 'examples' should be a list, "
                f"got {type(examples).__name__}"
            )
            examples = []

        related = cmd_data.get("related_commands", [])
        if not isinstance(related, list):
            logger.warning(
                f"Command '{name}': 'related_commands' should be a list, "
                f"got {type(related).__name__}"
            )
            related = []

        tips = cmd_data.get("tips", [])
        if not isinstance(tips, list):
            logger.warning(
                f"Command '{name}': 'tips' should be a list, "
                f"got {type(tips).__name__}"
            )
            tips = []

        return Command(
            name=name,
            category=category,
            short_description=short_desc,
            long_description=long_desc,
            examples=examples,
            related_commands=related,
            tips=tips,
            is_custom=True,
            source=source,
        )

    def load_python_plugins(self) -> list[ShelpPlugin]:
        """
        Load Python plugin modules that implement ShelpPlugin.

        Scans all plugin directories for .py files and attempts to
        load them as Python modules. Each module is inspected for
        classes that subclass ShelpPlugin, and instances are created.

        Python plugins are expected to:
        - Be .py files in a plugin directory
        - Contain one or more classes that inherit from ShelpPlugin
        - Implement all abstract methods from ShelpPlugin

        Returns:
            list[ShelpPlugin]: List of ShelpPlugin instances successfully
                              instantiated from loaded modules. Returns
                              empty list if no Python plugins are found
                              or if all fail to load.

        Note:
            - Non-.py files are ignored
            - Files that fail to import are logged as warnings
            - Modules without any ShelpPlugin subclasses are skipped
            - Plugin instantiation errors are logged as warnings
            - If a plugin's on_load() hook fails, the plugin is
              considered failed and is not returned
        """
        plugins = []

        for plugin_dir in self.plugin_dirs:
            if not plugin_dir.exists() or not plugin_dir.is_dir():
                continue

            py_files = list(plugin_dir.glob("*.py"))

            for py_file in py_files:
                # Skip __pycache__ and other special files
                if py_file.name.startswith("_"):
                    continue

                try:
                    loaded_plugins = self._load_python_module(py_file)
                    plugins.extend(loaded_plugins)
                except Exception as e:
                    logger.warning(
                        f"Failed to load Python plugin '{py_file.name}': {e}"
                    )
                    continue

        return plugins

    def _load_python_module(self, py_file: Path) -> list[ShelpPlugin]:
        """
        Load ShelpPlugin instances from a single Python module.

        Args:
            py_file: Path to the .py file to load.

        Returns:
            list[ShelpPlugin]: List of plugin instances found and
                              successfully instantiated in the module.

        Raises:
            Exception: If module import fails or plugin instantiation fails.
        """
        module_name = f"shelp_plugin_{py_file.stem}"

        # Dynamically load the module
        spec = importlib.util.spec_from_file_location(module_name, py_file)
        if spec is None or spec.loader is None:
            raise PluginError(
                f"Cannot create module spec for {py_file.name}"
            )

        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module

        try:
            spec.loader.exec_module(module)
        except Exception as e:
            raise PluginError(
                f"Failed to execute module {py_file.name}: {e}"
            ) from e

        # Find all ShelpPlugin subclasses in the module
        plugins = []
        for attr_name in dir(module):
            attr = getattr(module, attr_name)

            # Check if it's a class and a subclass of ShelpPlugin
            # (but not ShelpPlugin itself)
            if (
                isinstance(attr, type)
                and issubclass(attr, ShelpPlugin)
                and attr is not ShelpPlugin
            ):
                try:
                    plugin_instance = attr()

                    # Call on_load hook
                    try:
                        plugin_instance.on_load()
                    except Exception as e:
                        logger.warning(
                            f"Plugin '{plugin_instance.name}' "
                            f"on_load() failed: {e}"
                        )
                        continue

                    plugins.append(plugin_instance)
                    logger.debug(
                        f"Loaded plugin: {plugin_instance.name} "
                        f"v{plugin_instance.version}"
                    )
                except Exception as e:
                    logger.warning(
                        f"Failed to instantiate plugin class "
                        f"'{attr_name}' from {py_file.name}: {e}"
                    )
                    continue

        return plugins

    def load_all(self) -> tuple[list[Command], list[ShelpPlugin]]:
        """
        Load all plugins from all configured directories.

        Loads both YAML-based and Python-based plugins, combining
        the results into a single return value.

        This is typically called once during application startup to
        discover all available custom commands and plugins.

        Returns:
            tuple[list[Command], list[ShelpPlugin]]: A tuple containing:
                - List of Command objects from YAML plugins
                - List of ShelpPlugin instances from Python plugins

        Note:
            - If no plugins are found, both lists will be empty
            - Failed plugins are skipped and logged as warnings
            - The function is designed to never crash, even if all
              plugins fail to load
        """
        yaml_commands = []
        python_plugins = []

        try:
            yaml_commands = self.load_yaml_plugins()
        except Exception as e:
            logger.warning(f"Error loading YAML plugins: {e}")

        try:
            python_plugins = self.load_python_plugins()
        except Exception as e:
            logger.warning(f"Error loading Python plugins: {e}")

        return yaml_commands, python_plugins
