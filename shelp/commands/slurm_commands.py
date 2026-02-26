"""
Standard Slurm command definitions.

This module provides comprehensive metadata for all standard Slurm commands,
including descriptions, examples, related commands, and usage tips.
"""

from shelp.models import Command, CommandCategory


def get_slurm_commands() -> list[Command]:
    """
    Get all standard Slurm command definitions.

    Returns:
        List of Command objects representing standard Slurm commands,
        organized by category with rich metadata.
    """
    return [
        # Job Management Commands
        Command(
            name="sbatch",
            category=CommandCategory.JOB_MANAGEMENT,
            short_description="Submit a batch script to the scheduler",
            long_description=(
                "Submits a batch script for execution. The script contains "
                "resource requests and job steps to execute. Jobs are queued "
                "and run when resources become available."
            ),
            examples=[
                "sbatch script.sh",
                "sbatch --time=01:00:00 --ntasks=4 script.sh",
                "sbatch --array=1-10 --mem=4G script.sh",
            ],
            related_commands=["squeue", "scancel", "salloc", "srun"],
            tips=[
                "Use #SBATCH directives in your script to specify resource requirements",
                "Use --array to submit job arrays and process multiple inputs efficiently",
            ],
            source="slurm",
        ),
        Command(
            name="squeue",
            category=CommandCategory.JOB_MANAGEMENT,
            short_description="Display the job queue",
            long_description=(
                "Shows information about jobs in the queue. You can filter by user, "
                "job state, partition, or priority. This command is essential for "
                "monitoring job status and queue activity."
            ),
            examples=[
                "squeue",
                "squeue --user=$USER",
                "squeue --state=RUNNING --sort=-starttime",
            ],
            related_commands=["sbatch", "scancel", "sacct"],
            tips=[
                "Use --state=PENDING to see only queued jobs, or --state=RUNNING for active jobs",
                "The ST (Status) column shows job state: PD (pending), R (running), CA (cancelled)",
            ],
            source="slurm",
        ),
        Command(
            name="salloc",
            category=CommandCategory.JOB_MANAGEMENT,
            short_description="Allocate resources for interactive use",
            long_description=(
                "Allocates compute resources for interactive job execution. "
                "Unlike sbatch, salloc keeps you in control of the job in real-time, "
                "making it ideal for interactive work and testing."
            ),
            examples=[
                "salloc --nodes=2 --ntasks-per-node=4",
                "salloc --time=01:00:00 --mem=8G bash",
                "salloc --partition=gpu --gpus=1 interactive",
            ],
            related_commands=["sbatch", "srun", "squeue"],
            tips=[
                "After allocation, use srun to execute commands within the allocation",
                "Ctrl+D or exit command releases the allocation",
            ],
            source="slurm",
        ),
        Command(
            name="srun",
            category=CommandCategory.JOB_MANAGEMENT,
            short_description="Execute job steps within a resource allocation",
            long_description=(
                "Launches task/job steps within a resource allocation or submits a "
                "job for execution. Can be used within sbatch scripts or after salloc "
                "to run commands on allocated nodes."
            ),
            examples=[
                "srun hostname",
                "srun --ntasks=8 ./program",
                "srun --ntasks-per-node=2 mpirun ./simulation",
            ],
            related_commands=["sbatch", "salloc", "squeue"],
            tips=[
                "srun manages process distribution across allocated nodes automatically",
                "Use --ntasks and --ntasks-per-node to control parallelism",
            ],
            source="slurm",
        ),
        Command(
            name="scancel",
            category=CommandCategory.JOB_MANAGEMENT,
            short_description="Cancel a queued or running job",
            long_description=(
                "Terminates a running job or removes a queued job. You can cancel "
                "a single job by ID, multiple jobs by pattern, or all your jobs. "
                "Be careful as this operation is immediate and irreversible."
            ),
            examples=[
                "scancel 12345",
                "scancel --user=$USER",
                "scancel --state=PENDING --user=$USER",
            ],
            related_commands=["squeue", "sbatch"],
            tips=[
                "Use scancel without arguments to cancel all your running jobs",
                "Cancelled jobs may take a moment to exit; check squeue to confirm",
            ],
            source="slurm",
        ),
        # Information Commands
        Command(
            name="sinfo",
            category=CommandCategory.INFORMATION,
            short_description="View cluster partition and node information",
            long_description=(
                "Displays the state and resource availability of compute nodes and "
                "partitions. This is essential for understanding cluster configuration, "
                "available resources, and node status."
            ),
            examples=[
                "sinfo",
                "sinfo --long",
                "sinfo --Node",
            ],
            related_commands=["squeue", "scontrol"],
            tips=[
                "States: idle (available), alloc (allocated), down (unavailable), mix (partial allocation)",
                "Use --format to customize output columns for specific information needs",
            ],
            source="slurm",
        ),
        Command(
            name="scontrol",
            category=CommandCategory.INFORMATION,
            short_description="Show or modify job and partition information",
            long_description=(
                "A versatile command for viewing and modifying detailed job and node "
                "information. Provides access to low-level cluster configuration and "
                "job properties that are not available through other commands."
            ),
            examples=[
                "scontrol show job 12345",
                "scontrol show node node01",
                "scontrol show partition gpu",
            ],
            related_commands=["squeue", "sinfo", "sacct"],
            tips=[
                "scontrol show job provides much more detail than squeue",
                "Use scontrol update to modify job and partition settings",
            ],
            source="slurm",
        ),
        # Accounting Commands
        Command(
            name="sacct",
            category=CommandCategory.ACCOUNTING,
            short_description="Show job and job step accounting information",
            long_description=(
                "Displays detailed accounting information for completed jobs, including "
                "resource usage (CPU, memory), timing, and performance metrics. Essential "
                "for understanding job efficiency and resource utilization."
            ),
            examples=[
                "sacct --user=$USER",
                "sacct --jobs=12345 --format=JobID,JobName,Elapsed,CPU,MaxRSS",
                "sacct --state=COMPLETED --starttime=2024-02-01",
            ],
            related_commands=["squeue", "sreport", "sacctmgr"],
            tips=[
                "Use --format to display specific metrics like CPU time, memory, and efficiency",
                "Compare Elapsed vs CPUTime to identify CPU efficiency",
            ],
            source="slurm",
        ),
        Command(
            name="sreport",
            category=CommandCategory.ACCOUNTING,
            short_description="Generate cluster usage reports",
            long_description=(
                "Generates comprehensive reports on cluster usage, including job "
                "statistics by user, partition, and time period. Useful for capacity "
                "planning and understanding cluster utilization patterns."
            ),
            examples=[
                "sreport cluster utilization",
                "sreport user topusage start=2024-02-01",
                "sreport job accountingfilter=completed --parsable",
            ],
            related_commands=["sacct", "sacctmgr"],
            tips=[
                "sreport can export data in various formats for further analysis",
                "Use start= and end= to limit reports to specific time periods",
            ],
            source="slurm",
        ),
        Command(
            name="sacctmgr",
            category=CommandCategory.ACCOUNTING,
            short_description="Manage Slurm user accounts and resource allocation",
            long_description=(
                "Administrative tool for managing user accounts, associations, limits, "
                "and QoS policies. Typically used by cluster administrators to configure "
                "user resources and fairshare parameters."
            ),
            examples=[
                "sacctmgr show user",
                "sacctmgr show account",
                "sacctmgr show qos",
            ],
            related_commands=["sacct", "sreport"],
            tips=[
                "sacctmgr typically requires admin privileges to modify settings",
                "Use 'help' subcommand within sacctmgr for interactive help",
            ],
            source="slurm",
        ),
    ]
