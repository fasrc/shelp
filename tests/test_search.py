"""Tests for search functionality."""

import pytest

from shelp.models import CommandCategory
from shelp.utils.search import SearchEngine, SearchResult


class TestFuzzyMatch:
    """Test fuzzy matching functionality."""

    def test_fuzzy_match_exact(self):
        """Test exact match returns high score."""
        matched, score = SearchEngine.fuzzy_match("queue", "queue")
        assert matched is True
        assert score == 1.0

    def test_fuzzy_match_substring(self):
        """Test substring match returns True."""
        matched, score = SearchEngine.fuzzy_match("queue", "squeue")
        assert matched is True
        assert score == 1.0  # Substring match gets highest priority

    def test_fuzzy_match_partial(self):
        """Test partial match returns True if above threshold."""
        matched, score = SearchEngine.fuzzy_match("queue", "queu", threshold=0.6)
        assert matched is True
        assert 0.6 <= score <= 1.0

    def test_fuzzy_match_below_threshold(self):
        """Test that low similarity returns False."""
        matched, score = SearchEngine.fuzzy_match("xyz", "abc", threshold=0.6)
        assert matched is False
        assert score < 0.6

    def test_fuzzy_match_case_insensitive(self):
        """Test case-insensitive matching."""
        matched1, score1 = SearchEngine.fuzzy_match("SQUEUE", "squeue")
        matched2, score2 = SearchEngine.fuzzy_match("squeue", "SQUEUE")
        assert matched1 is True
        assert matched2 is True
        assert score1 == score2

    def test_fuzzy_match_custom_threshold(self):
        """Test custom threshold affects matching."""
        query = "job"
        text = "sj"

        matched_low, score_low = SearchEngine.fuzzy_match(
            query, text, threshold=0.3
        )
        matched_high, score_high = SearchEngine.fuzzy_match(
            query, text, threshold=0.8
        )

        # Same score, but different matching based on threshold
        assert score_low == score_high
        assert matched_low is not matched_high


class TestSearchCommands:
    """Test multi-filter command search."""

    def test_search_by_name(self, sample_commands):
        """Test searching by command name."""
        results = SearchEngine.search_commands(sample_commands, "sbatch")
        assert len(results) > 0
        assert results[0].command.name == "sbatch"

    def test_search_by_description(self, sample_commands):
        """Test searching by description."""
        results = SearchEngine.search_commands(sample_commands, "batch")
        # Should find sbatch
        assert len(results) > 0

    def test_search_case_insensitive(self, sample_commands):
        """Test case-insensitive search."""
        results_lower = SearchEngine.search_commands(
            sample_commands, "sbatch"
        )
        results_upper = SearchEngine.search_commands(
            sample_commands, "SBATCH"
        )
        assert len(results_lower) == len(results_upper)

    def test_search_with_category_filter(self, sample_commands):
        """Test search with category filter."""
        results = SearchEngine.search_commands(
            sample_commands, "queue", category=CommandCategory.JOB_MANAGEMENT
        )
        assert len(results) > 0
        for result in results:
            assert result.command.category == CommandCategory.JOB_MANAGEMENT

    def test_search_with_custom_only_filter(self, sample_commands):
        """Test search with custom_only=True filter."""
        results = SearchEngine.search_commands(
            sample_commands, "spart", custom_only=True
        )
        assert len(results) > 0
        for result in results:
            assert result.command.is_custom is True

    def test_search_with_standard_only_filter(self, sample_commands):
        """Test search with custom_only=False filter."""
        results = SearchEngine.search_commands(
            sample_commands, "sbatch", custom_only=False
        )
        assert len(results) > 0
        for result in results:
            assert result.command.is_custom is False

    def test_search_no_results(self, sample_commands):
        """Test search with no matches returns empty list."""
        results = SearchEngine.search_commands(
            sample_commands, "xyz_nonexistent_xyz"
        )
        assert results == []

    def test_search_empty_query(self, sample_commands):
        """Test search with empty query returns empty list."""
        results = SearchEngine.search_commands(sample_commands, "")
        assert results == []

    def test_search_results_sorted_by_score(self, sample_commands):
        """Test that results are sorted by score (highest first)."""
        results = SearchEngine.search_commands(sample_commands, "batch")
        if len(results) > 1:
            scores = [r.score for r in results]
            assert scores == sorted(scores, reverse=True)

    def test_search_results_are_search_result_objects(self, sample_commands):
        """Test that results are SearchResult namedtuples."""
        results = SearchEngine.search_commands(sample_commands, "sbatch")
        assert len(results) > 0
        for result in results:
            assert isinstance(result, SearchResult)
            assert hasattr(result, "command")
            assert hasattr(result, "score")
            assert 0.0 <= result.score <= 1.0


class TestSearchScoring:
    """Test search result scoring logic."""

    def test_name_match_scores_higher(self, sample_commands):
        """Test that name matches score higher than description matches."""
        # Search for "sbatch" - should match by name first
        results = SearchEngine.search_commands(sample_commands, "sbatch")
        if results:
            # sbatch command should be first because it's a name match
            assert results[0].command.name == "sbatch"

    def test_multiple_field_matches(self):
        """Test that commands matching multiple fields score higher."""
        from shelp.models import Command

        cmd_multi = Command(
            name="job-scheduler",
            category=CommandCategory.JOB_MANAGEMENT,
            short_description="schedule jobs",
            long_description="This command schedules jobs for execution",
            examples=["job-scheduler schedule"],
        )

        cmd_single = Command(
            name="queue-viewer",
            category=CommandCategory.INFORMATION,
            short_description="view the queue",
            long_description="Shows waiting items",
            examples=["queue-viewer show"],
        )

        results = SearchEngine.search_commands([cmd_multi, cmd_single], "job")

        # Should find job-scheduler first (matches name and description)
        assert results[0].command == cmd_multi


class TestSearchFilters:
    """Test search filter combinations."""

    def test_category_and_custom_filters_combined(self, sample_commands):
        """Test combining category and custom_only filters."""
        results = SearchEngine.search_commands(
            sample_commands,
            "custom",
            category=CommandCategory.CUSTOM_TOOLS,
            custom_only=True,
        )

        for result in results:
            assert result.command.category == CommandCategory.CUSTOM_TOOLS
            assert result.command.is_custom is True

    def test_empty_results_with_conflicting_filters(self, sample_commands):
        """Test that conflicting filters can result in no matches."""
        # Search for custom commands in JOB_MANAGEMENT category
        # (custom commands are in CUSTOM_TOOLS)
        results = SearchEngine.search_commands(
            sample_commands,
            "custom",
            category=CommandCategory.JOB_MANAGEMENT,
            custom_only=True,
        )

        # Might be empty if custom commands aren't in job management
        assert isinstance(results, list)


class TestSearchEdgeCases:
    """Test edge cases in search."""

    def test_search_whitespace_query(self, sample_commands):
        """Test search with whitespace-only query."""
        results = SearchEngine.search_commands(sample_commands, "   ")
        assert results == []

    def test_search_very_long_query(self, sample_commands):
        """Test search with very long query."""
        long_query = "a" * 1000
        results = SearchEngine.search_commands(sample_commands, long_query)
        assert results == []

    def test_search_special_characters(self, sample_commands):
        """Test search with special characters."""
        results = SearchEngine.search_commands(sample_commands, "squeue-*")
        # Should handle special chars without crashing
        assert isinstance(results, list)

    def test_search_empty_command_list(self):
        """Test search with empty command list."""
        results = SearchEngine.search_commands([], "sbatch")
        assert results == []

    def test_fuzzy_match_threshold_edge_cases(self):
        """Test fuzzy match with extreme threshold values."""
        matched1, score1 = SearchEngine.fuzzy_match("test", "test", threshold=0.0)
        assert matched1 is True

        matched2, score2 = SearchEngine.fuzzy_match("test", "test", threshold=1.0)
        assert matched2 is True

        matched3, score3 = SearchEngine.fuzzy_match("abc", "xyz", threshold=1.0)
        assert matched3 is False
