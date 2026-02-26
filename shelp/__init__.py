"""
Shelp: Interactive Slurm Help System

A Python package providing an interactive help system for Slurm commands,
designed to help users discover and learn about Slurm capabilities.
"""

__version__ = "2.0.0"
__author__ = "Shelp Contributors"
__all__ = [
    "CommandRegistry",
    "Command",
    "CommandCategory",
    "UserConfig",
    "ShelpError",
    "CommandNotFoundError",
    "PluginError",
    "ConfigError",
    "ProcessError",
]

from shelp.errors import (
    ConfigError,
    CommandNotFoundError,
    PluginError,
    ProcessError,
    ShelpError,
)
from shelp.models import Command, CommandCategory, UserConfig
from shelp.registry import CommandRegistry

__all__ = [
    "CommandRegistry",
    "Command",
    "CommandCategory",
    "UserConfig",
    "ShelpError",
    "CommandNotFoundError",
    "PluginError",
    "ConfigError",
    "ProcessError",
]
