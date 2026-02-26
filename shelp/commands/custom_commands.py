"""
Custom Slurm helper command definitions.

This module provides metadata for custom helper commands that wrap or extend
standard Slurm functionality to improve usability.
"""

from shelp.models import Command, CommandCategory


def get_custom_commands() -> list[Command]:
    """
    Get all custom helper command definitions.

    Returns:
        List of Command objects representing custom helper tools that
        extend Slurm functionality.
    """
    return [
        Command(
            name="spart",
            category=CommandCategory.CUSTOM_TOOLS,
            short_description="Show available partitions and their properties",
            long_description=(
                "A convenient wrapper around sinfo that displays partition details "
                "in a user-friendly format. Shows partition names, node counts, time limits, "
                "and configuration options to help you choose the right partition for your job."
            ),
            examples=[
                "spart",
                "spart --available",
            ],
            related_commands=["sinfo", "sbatch"],
            tips=[
                "Use spart to quickly identify which partitions have resources available",
                "Different partitions may have different memory limits and time restrictions",
            ],
            is_custom=True,
            source="shelp",
        ),
        Command(
            name="showq",
            category=CommandCategory.CUSTOM_TOOLS,
            short_description="Display queue status with better formatting",
            long_description=(
                "An enhanced queue viewer that provides a cleaner visualization of job "
                "queue status compared to raw squeue output. Shows running, queued, and "
                "blocked jobs with improved readability."
            ),
            examples=[
                "showq",
                "showq --user=$USER",
            ],
            related_commands=["squeue"],
            tips=[
                "showq groups jobs by status (running, queued, blocked) for easier interpretation",
                "Use showq before sbatch to understand current queue load",
            ],
            is_custom=True,
            source="shelp",
        ),
        Command(
            name="scalc",
            category=CommandCategory.CUSTOM_TOOLS,
            short_description="Calculate resource requirements and job costs",
            long_description=(
                "A calculator utility that helps estimate job execution time, resource "
                "requirements, and potential CPU hour costs. Useful for job planning and "
                "understanding resource utilization."
            ),
            examples=[
                "scalc --nodes=4 --tasks=32 --time=02:00:00",
                "scalc --help",
            ],
            related_commands=["sbatch", "sinfo"],
            tips=[
                "Use scalc before submitting large jobs to verify resource requests",
                "Understanding your actual resource needs improves queue wait times",
            ],
            is_custom=True,
            source="shelp",
        ),
        Command(
            name="find-best-partition",
            category=CommandCategory.CUSTOM_TOOLS,
            short_description="Find the best partition for your job requirements",
            long_description=(
                "Analyzes your job requirements (CPU count, memory, GPU, time limit) and "
                "recommends the most suitable partition. Saves time in partition selection "
                "and helps optimize job placement for faster turnaround."
            ),
            examples=[
                "find-best-partition --cpus=8 --mem=16G",
                "find-best-partition --gpus=2 --time=04:00:00",
            ],
            related_commands=["spart", "sinfo", "sbatch"],
            tips=[
                "Use find-best-partition to avoid queue wait times on wrong partitions",
                "Partitions with fewer resources often have shorter wait times",
            ],
            is_custom=True,
            source="shelp",
        ),
    ]
