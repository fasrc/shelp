"""Tests for ConfigManager."""

from pathlib import Path

import pytest
import yaml

from shelp.config import ConfigManager
from shelp.errors import ConfigError
from shelp.models import UserConfig


class TestConfigManagerDefaults:
    """Test ConfigManager with default configuration."""

    def test_default_config_when_file_missing(self, tmp_path):
        """Test that defaults are used when config file doesn't exist."""
        config_path = tmp_path / "config.yaml"
        manager = ConfigManager(config_path)
        assert manager.config.theme == "default"
        assert manager.config.pager == "less"
        assert manager.config.auto_search is True
        assert manager.config.show_tips is True

    def test_config_path_attribute(self, tmp_path):
        """Test that config_path is set correctly."""
        config_path = tmp_path / "config.yaml"
        manager = ConfigManager(config_path)
        assert manager.config_path == config_path


class TestLoadFromFile:
    """Test loading configuration from file."""

    def test_load_valid_yaml_config(self, tmp_path):
        """Test loading valid YAML configuration."""
        config_file = tmp_path / "config.yaml"
        config_file.write_text(
            """theme: solarized
pager: more
auto_search: false
show_tips: false
custom_command_dirs:
  - /path/to/plugins
aliases:
  sq: squeue
  sb: sbatch
"""
        )
        manager = ConfigManager(config_file)
        assert manager.config.theme == "solarized"
        assert manager.config.pager == "more"
        assert manager.config.auto_search is False
        assert manager.config.show_tips is False
        assert manager.config.custom_command_dirs == ["/path/to/plugins"]
        assert manager.config.aliases == {"sq": "squeue", "sb": "sbatch"}

    def test_load_partial_config_uses_defaults(self, tmp_path):
        """Test that missing keys use defaults."""
        config_file = tmp_path / "config.yaml"
        config_file.write_text(
            """theme: monokai
pager: vim
"""
        )
        manager = ConfigManager(config_file)
        assert manager.config.theme == "monokai"
        assert manager.config.pager == "vim"
        assert manager.config.auto_search is True  # default
        assert manager.config.show_tips is True  # default

    def test_load_empty_yaml_file_uses_defaults(self, tmp_path):
        """Test that empty YAML file uses defaults."""
        config_file = tmp_path / "config.yaml"
        config_file.write_text("")
        manager = ConfigManager(config_file)
        assert manager.config.theme == "default"
        assert manager.config.pager == "less"


class TestSaveConfig:
    """Test saving configuration."""

    def test_save_config_creates_file(self, tmp_path):
        """Test that save_config creates the config file."""
        config_dir = tmp_path / ".config" / "shelp"
        config_file = config_dir / "config.yaml"
        assert not config_file.exists()

        manager = ConfigManager(config_file)
        manager.config.theme = "solarized"
        manager.save_config()

        assert config_file.exists()

    def test_save_config_writes_correct_content(self, tmp_path):
        """Test that save_config writes correct YAML content."""
        config_file = tmp_path / "config.yaml"
        manager = ConfigManager(config_file)
        manager.config.theme = "monokai"
        manager.config.pager = "vim"
        manager.config.auto_search = False
        manager.config.show_tips = False
        manager.config.custom_command_dirs = ["/custom/path"]
        manager.config.aliases = {"sq": "squeue"}

        manager.save_config()

        # Load and verify content
        with open(config_file) as f:
            data = yaml.safe_load(f)

        assert data["theme"] == "monokai"
        assert data["pager"] == "vim"
        assert data["auto_search"] is False
        assert data["show_tips"] is False
        assert data["custom_command_dirs"] == ["/custom/path"]
        assert data["aliases"] == {"sq": "squeue"}

    def test_save_and_reload_config(self, tmp_path):
        """Test saving and reloading configuration."""
        config_file = tmp_path / "config.yaml"
        manager1 = ConfigManager(config_file)
        manager1.config.theme = "monokai"
        manager1.config.auto_search = False
        manager1.save_config()

        manager2 = ConfigManager(config_file)
        assert manager2.config.theme == "monokai"
        assert manager2.config.auto_search is False


class TestConfigMalformed:
    """Test handling of malformed configuration."""

    def test_invalid_yaml_raises_configerror(self, tmp_path):
        """Test that invalid YAML raises ConfigError."""
        config_file = tmp_path / "config.yaml"
        config_file.write_text("{ invalid yaml [ }")
        with pytest.raises(ConfigError, match="Failed to parse"):
            ConfigManager(config_file)

    def test_config_not_dict_raises_configerror(self, tmp_path):
        """Test that non-dict YAML raises ConfigError."""
        config_file = tmp_path / "config.yaml"
        config_file.write_text("- item1\n- item2\n")
        with pytest.raises(ConfigError, match="must contain a YAML dictionary"):
            ConfigManager(config_file)

    def test_invalid_config_values_raises_configerror(self, tmp_path):
        """Test that invalid config values raise ConfigError."""
        config_file = tmp_path / "config.yaml"
        config_file.write_text("theme: ''\n")  # Empty theme
        with pytest.raises(ConfigError, match="Invalid configuration values"):
            ConfigManager(config_file)


class TestEnsureDirs:
    """Test directory creation."""

    def test_ensure_dirs_creates_directories(self, tmp_path, monkeypatch):
        """Test that ensure_dirs creates config and plugin directories."""
        # Temporarily change DEFAULT_CONFIG_DIR
        config_dir = tmp_path / ".config" / "shelp"
        monkeypatch.setattr(
            ConfigManager, "DEFAULT_CONFIG_DIR", config_dir
        )
        monkeypatch.setattr(
            ConfigManager, "DEFAULT_PLUGIN_DIR", config_dir / "plugins"
        )

        assert not config_dir.exists()
        manager = ConfigManager()
        manager.ensure_dirs()

        assert config_dir.exists()
        assert (config_dir / "plugins").exists()

    def test_ensure_dirs_idempotent(self, tmp_path, monkeypatch):
        """Test that ensure_dirs can be called multiple times."""
        config_dir = tmp_path / ".config" / "shelp"
        monkeypatch.setattr(
            ConfigManager, "DEFAULT_CONFIG_DIR", config_dir
        )
        monkeypatch.setattr(
            ConfigManager, "DEFAULT_PLUGIN_DIR", config_dir / "plugins"
        )

        manager = ConfigManager()
        manager.ensure_dirs()
        manager.ensure_dirs()  # Should not raise

        assert config_dir.exists()


class TestGetPluginDirs:
    """Test plugin directory retrieval."""

    def test_get_plugin_dirs_default(self, tmp_path, monkeypatch):
        """Test get_plugin_dirs with default configuration."""
        config_dir = tmp_path / ".config" / "shelp"
        plugin_dir = config_dir / "plugins"
        monkeypatch.setattr(
            ConfigManager, "DEFAULT_PLUGIN_DIR", plugin_dir
        )

        manager = ConfigManager()
        dirs = manager.get_plugin_dirs()
        assert plugin_dir in dirs
        assert dirs[0] == plugin_dir  # Default is first

    def test_get_plugin_dirs_with_custom_dirs(self, tmp_path):
        """Test get_plugin_dirs includes custom directories."""
        config_file = tmp_path / "config.yaml"
        custom_dir1 = tmp_path / "custom1"
        custom_dir2 = tmp_path / "custom2"

        config_file.write_text(
            f"""custom_command_dirs:
  - {custom_dir1}
  - {custom_dir2}
"""
        )

        manager = ConfigManager(config_file)
        dirs = manager.get_plugin_dirs()

        assert custom_dir1 in dirs
        assert custom_dir2 in dirs

    def test_get_plugin_dirs_order(self, tmp_path):
        """Test that default plugin dir comes first."""
        config_file = tmp_path / "config.yaml"
        custom_dir = tmp_path / "custom"

        config_file.write_text(
            f"""custom_command_dirs:
  - {custom_dir}
"""
        )

        manager = ConfigManager(config_file)
        dirs = manager.get_plugin_dirs()

        # Default dir should be first
        assert dirs[0] == ConfigManager.DEFAULT_PLUGIN_DIR
        assert dirs[1] == custom_dir


class TestAddCustomDir:
    """Test adding custom command directories."""

    def test_add_custom_command_dir(self, tmp_path):
        """Test adding a custom command directory."""
        config_file = tmp_path / "config.yaml"
        manager = ConfigManager(config_file)
        custom_dir = tmp_path / "custom"

        manager.add_custom_command_dir(custom_dir)
        assert str(custom_dir) in manager.config.custom_command_dirs

    def test_add_duplicate_custom_dir_not_added_twice(self, tmp_path):
        """Test that duplicate directories aren't added twice."""
        config_file = tmp_path / "config.yaml"
        manager = ConfigManager(config_file)
        custom_dir = tmp_path / "custom"

        manager.add_custom_command_dir(custom_dir)
        manager.add_custom_command_dir(custom_dir)

        count = manager.config.custom_command_dirs.count(str(custom_dir))
        assert count == 1

    def test_add_custom_dir_empty_raises_valueerror(self, tmp_path):
        """Test that empty directory path raises ValueError."""
        config_file = tmp_path / "config.yaml"
        manager = ConfigManager(config_file)

        with pytest.raises(ValueError, match="Directory path cannot be empty"):
            manager.add_custom_command_dir("")


class TestRemoveCustomDir:
    """Test removing custom command directories."""

    def test_remove_custom_command_dir(self, tmp_path):
        """Test removing a custom command directory."""
        config_file = tmp_path / "config.yaml"
        manager = ConfigManager(config_file)
        custom_dir = tmp_path / "custom"

        manager.add_custom_command_dir(custom_dir)
        assert str(custom_dir) in manager.config.custom_command_dirs

        manager.remove_custom_command_dir(custom_dir)
        assert str(custom_dir) not in manager.config.custom_command_dirs

    def test_remove_nonexistent_dir_is_noop(self, tmp_path):
        """Test that removing nonexistent dir is a no-op."""
        config_file = tmp_path / "config.yaml"
        manager = ConfigManager(config_file)
        custom_dir = tmp_path / "custom"

        # Should not raise
        manager.remove_custom_command_dir(custom_dir)
        assert len(manager.config.custom_command_dirs) == 0


class TestResetToDefaults:
    """Test resetting configuration to defaults."""

    def test_reset_to_defaults(self, tmp_path):
        """Test resetting configuration to default values."""
        config_file = tmp_path / "config.yaml"
        manager = ConfigManager(config_file)
        manager.config.theme = "monokai"
        manager.config.pager = "vim"
        manager.config.auto_search = False

        manager.reset_to_defaults()

        assert manager.config.theme == "default"
        assert manager.config.pager == "less"
        assert manager.config.auto_search is True

    def test_reset_does_not_save_to_disk(self, tmp_path):
        """Test that reset_to_defaults doesn't save to disk."""
        config_file = tmp_path / "config.yaml"
        config_file.write_text("theme: monokai\n")

        manager = ConfigManager(config_file)
        manager.reset_to_defaults()

        # Reload from disk to verify it wasn't saved
        manager2 = ConfigManager(config_file)
        assert manager2.config.theme == "monokai"
