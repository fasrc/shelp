"""Tests for theme functionality."""

import pytest

from shelp.ui.themes import Theme, get_theme, THEMES


class TestThemeDataclass:
    """Test Theme dataclass."""

    def test_theme_creation(self):
        """Test creating a Theme object."""
        theme = Theme(
            primary="red",
            secondary="blue",
            accent="yellow",
            error="red",
            warning="yellow",
            success="green",
            muted="gray",
        )
        assert theme.primary == "red"
        assert theme.secondary == "blue"
        assert theme.accent == "yellow"

    def test_theme_all_attributes(self):
        """Test that Theme has all expected attributes."""
        theme = Theme(
            primary="p",
            secondary="s",
            accent="a",
            error="e",
            warning="w",
            success="su",
            muted="m",
        )
        assert hasattr(theme, "primary")
        assert hasattr(theme, "secondary")
        assert hasattr(theme, "accent")
        assert hasattr(theme, "error")
        assert hasattr(theme, "warning")
        assert hasattr(theme, "success")
        assert hasattr(theme, "muted")


class TestGetTheme:
    """Test theme retrieval."""

    def test_get_default_theme(self):
        """Test getting the default theme."""
        theme = get_theme("default")
        assert theme is not None
        assert theme.primary == "cyan"

    def test_get_solarized_theme(self):
        """Test getting the solarized theme."""
        theme = get_theme("solarized")
        assert theme is not None
        assert theme.primary == "bright_cyan"

    def test_get_monokai_theme(self):
        """Test getting the monokai theme."""
        theme = get_theme("monokai")
        assert theme is not None
        assert theme.primary == "cyan"

    def test_get_invalid_theme_raises_valueerror(self):
        """Test that invalid theme name raises ValueError."""
        with pytest.raises(ValueError, match="Unknown theme"):
            get_theme("nonexistent")

    def test_get_theme_case_sensitive(self):
        """Test that theme names are case-sensitive."""
        with pytest.raises(ValueError, match="Unknown theme"):
            get_theme("DEFAULT")

    def test_get_theme_empty_string_raises_error(self):
        """Test that empty string raises ValueError."""
        with pytest.raises(ValueError, match="Unknown theme"):
            get_theme("")

    def test_invalid_theme_error_message_includes_available(self):
        """Test that error message lists available themes."""
        with pytest.raises(ValueError) as exc_info:
            get_theme("invalid")
        error_msg = str(exc_info.value)
        assert "default" in error_msg or "Available" in error_msg


class TestThemesDict:
    """Test THEMES dictionary."""

    def test_themes_dict_not_empty(self):
        """Test that THEMES dictionary has themes."""
        assert len(THEMES) > 0

    def test_themes_dict_has_default(self):
        """Test that THEMES has default theme."""
        assert "default" in THEMES

    def test_themes_dict_has_solarized(self):
        """Test that THEMES has solarized theme."""
        assert "solarized" in THEMES

    def test_themes_dict_has_monokai(self):
        """Test that THEMES has monokai theme."""
        assert "monokai" in THEMES

    def test_all_themes_are_theme_objects(self):
        """Test that all values in THEMES are Theme objects."""
        for name, theme in THEMES.items():
            assert isinstance(theme, Theme), f"Theme '{name}' is not a Theme object"

    def test_all_themes_have_required_colors(self):
        """Test that all themes have required color attributes."""
        required_colors = [
            "primary",
            "secondary",
            "accent",
            "error",
            "warning",
            "success",
            "muted",
        ]
        for name, theme in THEMES.items():
            for color in required_colors:
                assert hasattr(theme, color), (
                    f"Theme '{name}' missing color attribute '{color}'"
                )


class TestThemeColors:
    """Test individual theme color definitions."""

    def test_default_theme_colors(self):
        """Test default theme color values."""
        theme = THEMES["default"]
        assert theme.primary == "cyan"
        assert theme.secondary == "blue"
        assert theme.accent == "magenta"
        assert theme.error == "red"
        assert theme.warning == "yellow"
        assert theme.success == "green"
        assert theme.muted == "white"

    def test_solarized_theme_colors(self):
        """Test solarized theme color values."""
        theme = THEMES["solarized"]
        assert theme.primary == "bright_cyan"
        assert theme.secondary == "bright_blue"
        assert theme.accent == "bright_magenta"
        assert theme.error == "bright_red"
        assert theme.warning == "bright_yellow"
        assert theme.success == "bright_green"
        assert theme.muted == "bright_white"

    def test_monokai_theme_colors(self):
        """Test monokai theme color values."""
        theme = THEMES["monokai"]
        assert theme.primary == "cyan"
        assert theme.secondary == "magenta"
        assert theme.accent == "yellow"
        assert theme.error == "bright_red"
        assert theme.warning == "yellow"
        assert theme.success == "bright_green"
        assert theme.muted == "white"


class TestThemeConsistency:
    """Test consistency across themes."""

    def test_all_themes_have_same_attributes(self):
        """Test that all themes have the same attributes."""
        if not THEMES:
            pytest.skip("No themes defined")

        first_theme = next(iter(THEMES.values()))
        first_attrs = set(vars(first_theme).keys())

        for name, theme in THEMES.items():
            theme_attrs = set(vars(theme).keys())
            assert (
                theme_attrs == first_attrs
            ), f"Theme '{name}' has different attributes"

    def test_all_colors_are_strings(self):
        """Test that all color values are strings."""
        for theme_name, theme in THEMES.items():
            for attr_name in [
                "primary",
                "secondary",
                "accent",
                "error",
                "warning",
                "success",
                "muted",
            ]:
                color_value = getattr(theme, attr_name)
                assert isinstance(
                    color_value, str
                ), (
                    f"Theme '{theme_name}' attribute '{attr_name}' "
                    f"is not a string"
                )
