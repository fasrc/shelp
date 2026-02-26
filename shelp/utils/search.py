"""
Search functionality for Shelp commands.

This module provides fuzzy matching and multi-filter search capabilities
for finding commands by name, description, and other metadata.
"""

from difflib import SequenceMatcher
from typing import NamedTuple

from shelp.models import Command, CommandCategory


class SearchResult(NamedTuple):
    """
    Represents a search result with relevance scoring.

    Attributes:
        command: The matched Command object.
        score: Relevance score between 0.0 and 1.0, higher is more relevant.
    """

    command: Command
    score: float


class SearchEngine:
    """
    Search engine for finding Shelp commands with fuzzy matching.

    Provides fuzzy matching capabilities and multi-filter search across
    command metadata including name, descriptions, examples, and tips.
    """

    @staticmethod
    def fuzzy_match(
        query: str,
        text: str,
        threshold: float = 0.6,
    ) -> tuple[bool, float]:
        """
        Perform fuzzy matching between a query and text.

        Uses difflib.SequenceMatcher to calculate similarity ratio.
        Case-insensitive matching for better user experience.

        Args:
            query: The search query string.
            text: The text to match against.
            threshold: Minimum similarity ratio (0.0 to 1.0) to consider
                      a match. Default is 0.6 (60% match).

        Returns:
            Tuple of (is_match: bool, score: float) where is_match is True
            if score >= threshold, and score is the similarity ratio.

        Example:
            >>> matched, score = SearchEngine.fuzzy_match("queue", "squeue")
            >>> matched
            True
            >>> score > 0.5
            True
        """
        query_lower = query.lower()
        text_lower = text.lower()

        # Exact substring match gets highest priority
        if query_lower in text_lower:
            return True, 1.0

        # Calculate similarity ratio
        matcher = SequenceMatcher(None, query_lower, text_lower)
        ratio = matcher.ratio()

        return ratio >= threshold, ratio

    @staticmethod
    def search_commands(
        commands: list[Command],
        query: str,
        category: CommandCategory | None = None,
        custom_only: bool | None = None,
        threshold: float = 0.6,
    ) -> list[SearchResult]:
        """
        Search commands with multi-filter support and fuzzy matching.

        Searches across command name, descriptions, examples, and tips.
        Results are scored and sorted by relevance (highest score first).

        Args:
            commands: List of Command objects to search through.
            query: The search query string.
            category: Optional CommandCategory filter. Only commands in this
                     category will be searched.
            custom_only: Optional filter for custom commands:
                        True = only custom commands
                        False = only standard commands
                        None = all commands
            threshold: Minimum fuzzy match threshold (0.0 to 1.0).

        Returns:
            List of SearchResult objects sorted by score (highest first).
            Returns empty list if no matches found.

        Example:
            >>> from shelp.commands.slurm_commands import get_slurm_commands
            >>> commands = get_slurm_commands()
            >>> results = SearchEngine.search_commands(
            ...     commands, "job", threshold=0.6
            ... )
            >>> len(results) > 0
            True
        """
        if not query or not query.strip():
            return []

        query = query.strip()

        # Apply category filter
        filtered = commands
        if category is not None:
            filtered = [c for c in filtered if c.category == category]

        # Apply custom_only filter
        if custom_only is not None:
            filtered = [c for c in filtered if c.is_custom == custom_only]

        results: list[SearchResult] = []

        for command in filtered:
            # Calculate scores across multiple fields
            scores: list[float] = []

            # Highest weight for name match
            name_matched, name_score = SearchEngine.fuzzy_match(
                query,
                command.name,
                threshold,
            )
            if name_matched:
                scores.append(name_score * 1.5)  # Boost for name match

            # Medium weight for descriptions
            short_matched, short_score = SearchEngine.fuzzy_match(
                query,
                command.short_description,
                threshold,
            )
            if short_matched:
                scores.append(short_score)

            long_matched, long_score = SearchEngine.fuzzy_match(
                query,
                command.long_description,
                threshold,
            )
            if long_matched:
                scores.append(long_score * 0.8)

            # Lower weight for examples and tips
            for example in command.examples:
                ex_matched, ex_score = SearchEngine.fuzzy_match(
                    query,
                    example,
                    threshold,
                )
                if ex_matched:
                    scores.append(ex_score * 0.5)
                    break  # Only use first match for efficiency

            for tip in command.tips:
                tip_matched, tip_score = SearchEngine.fuzzy_match(
                    query,
                    tip,
                    threshold,
                )
                if tip_matched:
                    scores.append(tip_score * 0.4)
                    break  # Only use first match for efficiency

            # If any field matched, add result
            if scores:
                average_score = sum(scores) / len(scores)
                results.append(SearchResult(command=command, score=average_score))

        # Sort by score (highest first)
        results.sort(key=lambda r: r.score, reverse=True)

        return results
