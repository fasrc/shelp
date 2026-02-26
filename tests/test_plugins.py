"""Tests for plugin loading functionality."""

from pathlib import Path

import pytest

from shelp.models import CommandCategory
from shelp.plugins.loader import PluginLoader


class TestLoadYamlPlugins:
    """Test loading YAML-based plugins."""

    def test_load_yaml_plugin(self, tmp_plugin_dir):
        """Test loading a single YAML plugin file."""
        loader = PluginLoader([tmp_plugin_dir])
        commands = loader.load_yaml_plugins()

        # Should load at least 3 commands (test_plugin.yaml + utilities.yaml)
        assert len(commands) >= 3

    def test_load_yaml_plugin_command_properties(self, tmp_plugin_dir):
        """Test that loaded YAML plugin commands have correct properties."""
        loader = PluginLoader([tmp_plugin_dir])
        commands = loader.load_yaml_plugins()

        # Find the custom-test command
        cmd = next((c for c in commands if c.name == "custom-test"), None)
        assert cmd is not None
        assert cmd.category == CommandCategory.CUSTOM_TOOLS
        assert cmd.short_description == "A custom test command"
        assert cmd.is_custom is True
        assert cmd.source == "test_plugin"

    def test_load_multiple_yaml_files(self, tmp_plugin_dir):
        """Test loading multiple YAML plugin files."""
        loader = PluginLoader([tmp_plugin_dir])
        commands = loader.load_yaml_plugins()

        # Should have commands from both test_plugin.yaml and utilities.yaml
        names = [c.name for c in commands]
        assert "custom-test" in names
        assert "util-one" in names
        assert "util-two" in names

    def test_load_yaml_empty_directory(self, tmp_path):
        """Test loading from empty directory returns empty list."""
        empty_dir = tmp_path / "empty"
        empty_dir.mkdir()
        loader = PluginLoader([empty_dir])
        commands = loader.load_yaml_plugins()
        assert commands == []

    def test_load_yaml_nonexistent_directory(self, tmp_path):
        """Test loading from nonexistent directory returns empty list."""
        nonexistent = tmp_path / "does_not_exist"
        loader = PluginLoader([nonexistent])
        commands = loader.load_yaml_plugins()
        assert commands == []

    def test_load_yaml_malformed_yaml_warns(self, tmp_path, caplog):
        """Test that malformed YAML file is logged but doesn't crash."""
        plugin_dir = tmp_path / "plugins"
        plugin_dir.mkdir()

        bad_yaml = plugin_dir / "bad.yaml"
        bad_yaml.write_text("{ invalid yaml [ }")

        loader = PluginLoader([plugin_dir])
        commands = loader.load_yaml_plugins()

        # Should return empty list but not crash
        assert commands == []
        # Check that warning was logged
        assert "Failed to load YAML plugin" in caplog.text

    def test_load_yaml_missing_required_field_warns(self, tmp_path, caplog):
        """Test that missing required field is logged but doesn't crash."""
        plugin_dir = tmp_path / "plugins"
        plugin_dir.mkdir()

        # Missing 'short_description'
        bad_plugin = plugin_dir / "incomplete.yaml"
        bad_plugin.write_text(
            """commands:
  - name: incomplete-command
    category: CUSTOM_TOOLS
    long_description: "Missing short description"
"""
        )

        loader = PluginLoader([plugin_dir])
        commands = loader.load_yaml_plugins()

        # Should not crash, but command shouldn't be loaded
        incomplete = next((c for c in commands if c.name == "incomplete-command"), None)
        assert incomplete is None


class TestLoadPythonPlugins:
    """Test loading Python-based plugins."""

    def test_load_python_plugins_empty_directory(self, tmp_path):
        """Test loading Python plugins from empty directory."""
        empty_dir = tmp_path / "empty"
        empty_dir.mkdir()
        loader = PluginLoader([empty_dir])
        plugins = loader.load_python_plugins()
        assert plugins == []

    def test_load_python_plugins_nonexistent_directory(self, tmp_path):
        """Test loading Python plugins from nonexistent directory."""
        nonexistent = tmp_path / "does_not_exist"
        loader = PluginLoader([nonexistent])
        plugins = loader.load_python_plugins()
        assert plugins == []

    def test_load_python_plugins_skips_special_files(self, tmp_path):
        """Test that special files starting with _ are skipped."""
        plugin_dir = tmp_path / "plugins"
        plugin_dir.mkdir()

        # Create a __special.py file
        special = plugin_dir / "__special.py"
        special.write_text("# This should be skipped\n")

        loader = PluginLoader([plugin_dir])
        plugins = loader.load_python_plugins()
        # Should not raise, just skip the file
        assert plugins == []


class TestLoadAll:
    """Test loading all plugins."""

    def test_load_all_combines_sources(self, tmp_plugin_dir):
        """Test that load_all combines YAML and Python plugins."""
        loader = PluginLoader([tmp_plugin_dir])
        yaml_commands, python_plugins = loader.load_all()

        # Should have YAML commands
        assert len(yaml_commands) >= 3

        # Python plugins may be empty since we don't have test Python plugins
        assert isinstance(python_plugins, list)

    def test_load_all_with_nonexistent_dirs(self, tmp_path):
        """Test load_all with mix of existent and nonexistent dirs."""
        valid_dir = tmp_path / "valid"
        valid_dir.mkdir()
        invalid_dir = tmp_path / "invalid"

        loader = PluginLoader([valid_dir, invalid_dir])
        yaml_commands, python_plugins = loader.load_all()

        # Should not crash with nonexistent directories
        assert isinstance(yaml_commands, list)
        assert isinstance(python_plugins, list)


class TestLoadAllYmlExtension:
    """Test that both .yaml and .yml extensions are recognized."""

    def test_load_yaml_and_yml_files(self, tmp_path):
        """Test that both .yaml and .yml files are loaded."""
        plugin_dir = tmp_path / "plugins"
        plugin_dir.mkdir()

        # Create .yaml file
        yaml_file = plugin_dir / "commands.yaml"
        yaml_file.write_text(
            """commands:
  - name: from-yaml
    category: CUSTOM_TOOLS
    short_description: "From YAML"
    long_description: "Loaded from .yaml file"
"""
        )

        # Create .yml file
        yml_file = plugin_dir / "tools.yml"
        yml_file.write_text(
            """commands:
  - name: from-yml
    category: CUSTOM_TOOLS
    short_description: "From YML"
    long_description: "Loaded from .yml file"
"""
        )

        loader = PluginLoader([plugin_dir])
        commands = loader.load_yaml_plugins()

        names = [c.name for c in commands]
        assert "from-yaml" in names
        assert "from-yml" in names


class TestLoadMultipleDirectories:
    """Test loading plugins from multiple directories."""

    def test_load_from_multiple_plugin_dirs(self, tmp_path):
        """Test loading plugins from multiple configured directories."""
        dir1 = tmp_path / "plugins1"
        dir1.mkdir()
        dir2 = tmp_path / "plugins2"
        dir2.mkdir()

        # Add plugin to dir1
        plugin1 = dir1 / "plugin1.yaml"
        plugin1.write_text(
            """commands:
  - name: cmd1
    category: CUSTOM_TOOLS
    short_description: "Command 1"
    long_description: "From directory 1"
"""
        )

        # Add plugin to dir2
        plugin2 = dir2 / "plugin2.yaml"
        plugin2.write_text(
            """commands:
  - name: cmd2
    category: CUSTOM_TOOLS
    short_description: "Command 2"
    long_description: "From directory 2"
"""
        )

        loader = PluginLoader([dir1, dir2])
        commands = loader.load_yaml_plugins()

        names = [c.name for c in commands]
        assert "cmd1" in names
        assert "cmd2" in names


class TestPluginYamlValidation:
    """Test validation of plugin YAML content."""

    def test_empty_yaml_file(self, tmp_path, caplog):
        """Test that empty YAML file is handled gracefully."""
        plugin_dir = tmp_path / "plugins"
        plugin_dir.mkdir()

        empty = plugin_dir / "empty.yaml"
        empty.write_text("")

        loader = PluginLoader([plugin_dir])
        commands = loader.load_yaml_plugins()

        # Should handle empty file without crashing
        assert commands == []

    def test_yaml_with_non_list_commands(self, tmp_path, caplog):
        """Test that non-list 'commands' key is handled."""
        plugin_dir = tmp_path / "plugins"
        plugin_dir.mkdir()

        bad_plugin = plugin_dir / "badlist.yaml"
        bad_plugin.write_text(
            """commands:
  name: single-command
  category: CUSTOM_TOOLS
  short_description: "Not a list"
  long_description: "This is not a list"
"""
        )

        loader = PluginLoader([plugin_dir])
        commands = loader.load_yaml_plugins()

        # Should log warning but not crash
        assert commands == []
        assert "Failed to load YAML plugin" in caplog.text

    def test_yaml_with_invalid_category(self, tmp_path, caplog):
        """Test that invalid category name is logged but doesn't crash."""
        plugin_dir = tmp_path / "plugins"
        plugin_dir.mkdir()

        bad_plugin = plugin_dir / "badcat.yaml"
        bad_plugin.write_text(
            """commands:
  - name: bad-category-cmd
    category: INVALID_CATEGORY
    short_description: "Invalid category"
    long_description: "This has invalid category"
"""
        )

        import logging
        with caplog.at_level(logging.WARNING):
            loader = PluginLoader([plugin_dir])
            commands = loader.load_yaml_plugins()

        # Should log warning but not crash
        assert commands == []
        assert "invalid category" in caplog.text.lower() or "Failed to parse" in caplog.text
