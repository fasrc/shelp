"""Theme definitions for Shelp UI."""

from dataclasses import dataclass
from typing import Dict, Optional


@dataclass
class Theme:
    """Color theme for Shelp UI."""

    primary: str
    secondary: str
    accent: str
    error: str
    warning: str
    success: str
    muted: str


# Theme definitions
THEMES: Dict[str, Theme] = {
    "default": Theme(
        primary="cyan",
        secondary="blue",
        accent="magenta",
        error="red",
        warning="yellow",
        success="green",
        muted="white",
    ),
    "solarized": Theme(
        primary="bright_cyan",
        secondary="bright_blue",
        accent="bright_magenta",
        error="bright_red",
        warning="bright_yellow",
        success="bright_green",
        muted="bright_white",
    ),
    "monokai": Theme(
        primary="cyan",
        secondary="magenta",
        accent="yellow",
        error="bright_red",
        warning="yellow",
        success="bright_green",
        muted="white",
    ),
}


def get_theme(name: str) -> Theme:
    """Get a theme by name.

    Args:
        name: Theme name (default, solarized, monokai)

    Returns:
        Theme object with color definitions

    Raises:
        ValueError: If theme name not found
    """
    if name not in THEMES:
        raise ValueError(
            f"Unknown theme '{name}'. Available: {', '.join(THEMES.keys())}"
        )
    return THEMES[name]
