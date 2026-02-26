"""
Configuration management for Shelp.

This module provides the ConfigManager class which handles loading,
saving, and managing user configuration for the Shelp application,
including management of configuration and plugin directories.
"""

import logging
from pathlib import Path

import yaml

from shelp.errors import ConfigError
from shelp.models import UserConfig

logger = logging.getLogger(__name__)


class ConfigManager:
    """
    Manages loading, saving, and accessing Shelp user configuration.

    Configuration is stored in YAML format and includes settings for
    display preferences, pager selection, and custom command directories.

    Class Attributes:
        DEFAULT_CONFIG_DIR: Default directory for configuration files.
                           Expands to ~/.config/shelp
        DEFAULT_CONFIG_FILE: Default configuration filename (config.yaml).
        DEFAULT_PLUGIN_DIR: Default directory for plugins.
                           Expands to ~/.config/shelp/plugins

    The manager ensures that necessary directories are created on first
    use and provides methods to reset configuration to defaults.

    Attributes:
        config_path (Path): Path to the configuration file being used.
        config (UserConfig): The current user configuration object.
    """

    DEFAULT_CONFIG_DIR = Path.home() / ".config" / "shelp"
    DEFAULT_CONFIG_FILE = "config.yaml"
    DEFAULT_PLUGIN_DIR = DEFAULT_CONFIG_DIR / "plugins"

    def __init__(self, config_path: Path | str | None = None) -> None:
        """
        Initialize the ConfigManager.

        If no config_path is provided, uses DEFAULT_CONFIG_DIR /
        DEFAULT_CONFIG_FILE. If the configuration file doesn't exist,
        uses default configuration values.

        Args:
            config_path: Optional path to configuration file. Can be a
                        Path object or string. If provided, this path
                        is used; otherwise defaults are used.

        Raises:
            ConfigError: If the configuration path is invalid or
                        unreadable (for existing files).
        """
        if config_path is None:
            self.config_path = (
                self.DEFAULT_CONFIG_DIR / self.DEFAULT_CONFIG_FILE
            )
        else:
            self.config_path = Path(config_path)

        # Load configuration
        self.config = self._load_config()

    def _load_config(self) -> UserConfig:
        """
        Load user configuration from YAML file or use defaults.

        If the configuration file exists, it is parsed and merged with
        defaults (defaults are used for any missing keys). If the file
        doesn't exist, default configuration is used.

        Returns:
            UserConfig: Loaded or default user configuration.

        Raises:
            ConfigError: If the configuration file is malformed or
                        cannot be read.
        """
        if not self.config_path.exists():
            logger.debug(
                f"Configuration file not found at {self.config_path}, "
                "using defaults"
            )
            return UserConfig()

        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
        except yaml.YAMLError as e:
            raise ConfigError(
                f"Failed to parse configuration file {self.config_path}: {e}"
            ) from e
        except IOError as e:
            raise ConfigError(
                f"Failed to read configuration file {self.config_path}: {e}"
            ) from e

        if not data:
            logger.debug(
                f"Configuration file {self.config_path} is empty, "
                "using defaults"
            )
            return UserConfig()

        if not isinstance(data, dict):
            raise ConfigError(
                f"Configuration file must contain a YAML dictionary, "
                f"got {type(data).__name__}"
            )

        # Parse configuration fields, using defaults for missing ones
        try:
            config = UserConfig(
                theme=data.get("theme", UserConfig().theme),
                pager=data.get("pager", UserConfig().pager),
                auto_search=data.get("auto_search", UserConfig().auto_search),
                show_tips=data.get("show_tips", UserConfig().show_tips),
                custom_command_dirs=data.get(
                    "custom_command_dirs", UserConfig().custom_command_dirs
                ),
                aliases=data.get("aliases", UserConfig().aliases),
            )
            logger.debug(f"Loaded configuration from {self.config_path}")
            return config
        except ValueError as e:
            raise ConfigError(
                f"Invalid configuration values: {e}"
            ) from e

    def save_config(self) -> None:
        """
        Save the current configuration to the configuration file.

        Creates the configuration directory if it doesn't exist.
        Configuration is written as properly formatted YAML.

        Raises:
            ConfigError: If the configuration directory cannot be
                        created or if writing fails.
        """
        try:
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
        except OSError as e:
            raise ConfigError(
                f"Failed to create configuration directory: {e}"
            ) from e

        config_data = {
            "theme": self.config.theme,
            "pager": self.config.pager,
            "auto_search": self.config.auto_search,
            "show_tips": self.config.show_tips,
            "custom_command_dirs": self.config.custom_command_dirs,
            "aliases": self.config.aliases,
        }

        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                yaml.dump(
                    config_data,
                    f,
                    default_flow_style=False,
                    allow_unicode=True,
                    sort_keys=False,
                )
            logger.debug(f"Saved configuration to {self.config_path}")
        except IOError as e:
            raise ConfigError(
                f"Failed to write configuration file {self.config_path}: {e}"
            ) from e

    def get_plugin_dirs(self) -> list[Path]:
        """
        Get all plugin directories for the current configuration.

        Returns a list containing both the default plugin directory and
        any custom directories specified in the configuration.

        Returns:
            list[Path]: List of plugin directory paths. The default
                       plugin directory is always included first, followed
                       by any custom directories from the configuration.
                       Paths are not checked for existence; callers should
                       verify if needed.
        """
        dirs = [self.DEFAULT_PLUGIN_DIR]

        # Add custom directories from config
        for custom_dir in self.config.custom_command_dirs:
            dirs.append(Path(custom_dir))

        return dirs

    def ensure_dirs(self) -> None:
        """
        Create configuration and plugin directories if they don't exist.

        Creates the DEFAULT_CONFIG_DIR and DEFAULT_PLUGIN_DIR with
        parent directories as needed. If directories already exist,
        this is a no-op.

        Raises:
            OSError: If directory creation fails due to permission
                    or other filesystem errors.
        """
        self.DEFAULT_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        self.DEFAULT_PLUGIN_DIR.mkdir(parents=True, exist_ok=True)
        logger.debug(
            f"Ensured configuration directories exist at "
            f"{self.DEFAULT_CONFIG_DIR}"
        )

    def reset_to_defaults(self) -> None:
        """
        Reset the configuration to default values.

        Replaces the current configuration with a fresh UserConfig instance
        with all default values. This does not delete the configuration
        file; call save_config() to persist the reset to disk, or the
        reset will only be in memory.

        Note:
            - This only affects the in-memory configuration
            - Use save_config() afterwards to persist the reset to disk
            - To revert, reload the configuration from disk without saving
        """
        self.config = UserConfig()
        logger.debug("Reset configuration to defaults (not saved to disk)")

    def add_custom_command_dir(self, directory: Path | str) -> None:
        """
        Add a custom command directory to the configuration.

        Adds the specified directory to the list of custom command
        directories. If the directory is already in the list, it is
        not added again.

        Args:
            directory: Path to the custom command directory.

        Raises:
            ValueError: If the directory path is empty or invalid.
        """
        if not str(directory).strip():
            raise ValueError("Directory path cannot be empty")

        dir_path = Path(directory)
        dir_str = str(dir_path)

        if dir_str not in self.config.custom_command_dirs:
            self.config.custom_command_dirs.append(dir_str)
            logger.debug(f"Added custom command directory: {dir_path}")

    def remove_custom_command_dir(self, directory: Path | str) -> None:
        """
        Remove a custom command directory from the configuration.

        Removes the specified directory from the list of custom command
        directories. If the directory is not in the list, this is a no-op.

        Args:
            directory: Path to the custom command directory to remove.
        """
        dir_str = str(Path(directory))

        if dir_str in self.config.custom_command_dirs:
            self.config.custom_command_dirs.remove(dir_str)
            logger.debug(f"Removed custom command directory: {dir_str}")
