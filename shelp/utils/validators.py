"""
Validation utilities for Shelp input data.

This module provides validation functions for command names, search queries,
and other user input to ensure data integrity.
"""

import re


def validate_command_name(name: str) -> bool:
    """
    Validate that a command name is properly formatted.

    Valid command names contain only lowercase letters, digits, and hyphens.
    They must start with a letter and be between 1 and 50 characters.

    Args:
        name: The command name to validate.

    Returns:
        True if the command name is valid, False otherwise.

    Example:
        >>> validate_command_name("squeue")
        True
        >>> validate_command_name("find-best-partition")
        True
        >>> validate_command_name("SQUEUE")
        False
        >>> validate_command_name("")
        False
    """
    if not isinstance(name, str):
        return False

    if not name or not name.strip():
        return False

    # Command names: lowercase letters, digits, hyphens
    # Must start with a letter, 1-50 characters
    pattern = r"^[a-z][a-z0-9-]{0,49}$"

    return bool(re.match(pattern, name.strip()))


def validate_search_query(query: str, max_length: int = 100) -> bool:
    """
    Validate that a search query is properly formatted.

    A valid search query is a non-empty string that:
    - Contains only printable characters
    - Is not longer than max_length characters
    - Does not contain null bytes or control characters

    Args:
        query: The search query to validate.
        max_length: Maximum allowed query length. Default is 100.

    Returns:
        True if the search query is valid, False otherwise.

    Example:
        >>> validate_search_query("squeue")
        True
        >>> validate_search_query("find jobs")
        True
        >>> validate_search_query("")
        False
        >>> validate_search_query("x" * 101)
        False
    """
    if not isinstance(query, str):
        return False

    if not query or not query.strip():
        return False

    if len(query) > max_length:
        return False

    # Check for null bytes and control characters
    if "\x00" in query:
        return False

    # All characters should be printable or whitespace
    for char in query:
        if ord(char) < 32 and char not in "\t\n\r":
            return False

    return True
