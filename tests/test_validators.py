"""Tests for input validation utilities."""

import pytest

from shelp.utils.validators import (
    validate_command_name,
    validate_search_query,
)


class TestValidateCommandName:
    """Test command name validation."""

    def test_valid_command_names(self):
        """Test that valid command names pass validation."""
        valid_names = [
            "sbatch",
            "squeue",
            "srun",
            "salloc",
            "find-best-partition",
            "my-command",
            "cmd123",
            "a",
        ]
        for name in valid_names:
            assert validate_command_name(name) is True, f"Failed: {name}"

    def test_invalid_empty_command_name(self):
        """Test that empty command name fails validation."""
        assert validate_command_name("") is False

    def test_invalid_whitespace_command_name(self):
        """Test that whitespace-only command name fails validation."""
        assert validate_command_name("   ") is False

    def test_invalid_uppercase_command_name(self):
        """Test that uppercase letters fail validation."""
        assert validate_command_name("SQUEUE") is False
        assert validate_command_name("SQueue") is False

    def test_invalid_special_chars_command_name(self):
        """Test that special characters fail validation."""
        invalid_names = [
            "cmd!",
            "cmd@test",
            "cmd$",
            "cmd#",
            "cmd.",
            "cmd,",
            "cmd;",
            "cmd:cmd",
        ]
        for name in invalid_names:
            assert validate_command_name(name) is False, f"Failed: {name}"

    def test_invalid_spaces_in_command_name(self):
        """Test that spaces fail validation."""
        assert validate_command_name("my command") is False
        assert validate_command_name("cmd name") is False

    def test_invalid_command_name_starts_with_digit(self):
        """Test that command names starting with digits fail."""
        assert validate_command_name("123cmd") is False
        assert validate_command_name("1squeue") is False

    def test_invalid_command_name_starts_with_hyphen(self):
        """Test that command names starting with hyphen fail."""
        assert validate_command_name("-cmd") is False
        assert validate_command_name("-") is False

    def test_invalid_command_name_too_long(self):
        """Test that names longer than 50 characters fail."""
        long_name = "a" * 51
        assert validate_command_name(long_name) is False

    def test_valid_command_name_max_length(self):
        """Test that names of exactly 50 characters pass."""
        max_length_name = "a" + "b" * 49
        assert validate_command_name(max_length_name) is True

    def test_invalid_command_name_not_string(self):
        """Test that non-string values fail validation."""
        assert validate_command_name(123) is False
        assert validate_command_name(None) is False
        assert validate_command_name([]) is False
        assert validate_command_name({}) is False

    def test_valid_command_with_hyphens(self):
        """Test that hyphens in valid positions work."""
        assert validate_command_name("find-best-partition") is True
        assert validate_command_name("my-cmd-123") is True
        assert validate_command_name("cmd-") is True  # Hyphen at end is valid


class TestValidateSearchQuery:
    """Test search query validation."""

    def test_valid_search_queries(self):
        """Test that valid search queries pass validation."""
        valid_queries = [
            "squeue",
            "find jobs",
            "batch job",
            "cancel running",
            "a",
            "sbatch --help",
            "job management",
        ]
        for query in valid_queries:
            assert validate_search_query(query) is True, f"Failed: {query}"

    def test_invalid_empty_search_query(self):
        """Test that empty search query fails validation."""
        assert validate_search_query("") is False

    def test_invalid_whitespace_search_query(self):
        """Test that whitespace-only search query fails validation."""
        assert validate_search_query("   ") is False
        assert validate_search_query("\t\t") is False

    def test_invalid_search_query_too_long(self):
        """Test that queries longer than max_length fail."""
        long_query = "a" * 101  # Default max is 100
        assert validate_search_query(long_query) is False

    def test_valid_search_query_max_length(self):
        """Test that queries of exactly max_length pass."""
        max_length_query = "a" * 100
        assert validate_search_query(max_length_query) is True

    def test_custom_max_length(self):
        """Test custom max_length parameter."""
        query_50 = "a" * 50
        assert validate_search_query(query_50, max_length=50) is True
        assert validate_search_query(query_50, max_length=49) is False

    def test_invalid_search_query_null_byte(self):
        """Test that null bytes fail validation."""
        assert validate_search_query("query\x00test") is False

    def test_invalid_search_query_control_characters(self):
        """Test that control characters fail validation."""
        assert validate_search_query("query\x01test") is False
        assert validate_search_query("query\x1ftest") is False

    def test_valid_search_query_tabs_and_newlines(self):
        """Test that tabs and newlines are allowed."""
        assert validate_search_query("query\ttest") is True
        assert validate_search_query("query\ntest") is True
        assert validate_search_query("query\rtest") is True

    def test_valid_search_query_special_chars(self):
        """Test that special characters (except control chars) are allowed."""
        valid_with_special = [
            "query!",
            "query@test",
            "query#test",
            "query$percent",
            "query&test",
            "query*test",
            "query(test)",
            "query-test",
            "query_test",
            "query.test",
            "query,test",
        ]
        for query in valid_with_special:
            assert validate_search_query(query) is True, f"Failed: {query}"

    def test_invalid_search_query_not_string(self):
        """Test that non-string values fail validation."""
        assert validate_search_query(123) is False
        assert validate_search_query(None) is False
        assert validate_search_query([]) is False
        assert validate_search_query({}) is False

    def test_valid_search_query_unicode(self):
        """Test that unicode characters are allowed."""
        # Unicode characters should be printable and allowed
        assert validate_search_query("query café") is True
        assert validate_search_query("query 日本語") is True


class TestValidatorEdgeCases:
    """Test edge cases in validators."""

    def test_validate_command_name_with_leading_trailing_spaces(self):
        """Test that leading/trailing spaces are stripped before validation."""
        # The validator strips whitespace, so padded valid names pass
        assert validate_command_name(" sbatch") is True
        assert validate_command_name("sbatch ") is True
        assert validate_command_name(" sbatch ") is True

    def test_validate_search_query_with_only_spaces(self):
        """Test search query with various space combinations."""
        assert validate_search_query("   ") is False
        assert validate_search_query("\t") is False
        assert validate_search_query("\n") is False

    def test_validate_command_name_unicode(self):
        """Test that unicode characters fail in command names."""
        assert validate_command_name("café") is False
        assert validate_command_name("日本語") is False
