"""
Process execution utilities for running external commands.

This module handles subprocess execution for displaying command help,
man pages, and verifying command availability.
"""

import shutil
import subprocess
from subprocess import CompletedProcess

from shelp.errors import ProcessError


def check_command_exists(command: str) -> bool:
    """
    Check if a command exists and is executable in the system PATH.

    Uses shutil.which() for reliable cross-platform compatibility.

    Args:
        command: The command name to check (e.g., 'squeue', 'less').

    Returns:
        True if the command is found and executable, False otherwise.

    Example:
        >>> check_command_exists("ls")
        True
        >>> check_command_exists("nonexistent_command_xyz")
        False
    """
    return shutil.which(command) is not None


def run_command_help(
    command: str,
    pager: str = "less",
    timeout: int = 10,
) -> str:
    """
    Run a command with --help flag and optionally display in a pager.

    Executes the command with --help argument and captures output.
    If a pager is specified and available, pipes output through the pager.

    Args:
        command: The command name to get help for (e.g., 'squeue').
        pager: The pager program to use (e.g., 'less', 'more'). Set to
               None or empty string to skip pager.
        timeout: Maximum seconds to wait for command execution.

    Returns:
        The help output as a string.

    Raises:
        ProcessError: If command execution fails or times out.

    Example:
        >>> help_text = run_command_help("squeue")
        >>> print(help_text[:100])
        usage: squeue...
    """
    if not command or not command.strip():
        raise ProcessError(command, message="Command name cannot be empty")

    cmd = [command, "--help"]

    try:
        # Run the command and capture output
        result: CompletedProcess[str] = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=timeout,
            check=False,
        )

        if result.returncode != 0:
            error_msg = result.stderr or result.stdout
            raise ProcessError(
                " ".join(cmd),
                return_code=result.returncode,
                message=f"Command failed: {error_msg[:200]}",
            )

        output = result.stdout

        # If a pager is specified and available, pipe through it
        if pager and pager.strip() and check_command_exists(pager):
            try:
                pager_process: CompletedProcess[str] = subprocess.run(
                    [pager],
                    input=output,
                    text=True,
                    timeout=timeout,
                    check=False,
                )
                # Return original output even if pager succeeds
                return output
            except (subprocess.TimeoutExpired, OSError) as e:
                # If pager fails, just return the output without paging
                return output

        return output

    except subprocess.TimeoutExpired:
        raise ProcessError(
            " ".join(cmd),
            message=f"Command timed out after {timeout} seconds",
        )
    except FileNotFoundError:
        raise ProcessError(
            command,
            message=f"Command '{command}' not found in PATH",
        )
    except OSError as e:
        raise ProcessError(
            command,
            message=f"Failed to execute command: {e}",
        )


def run_man_page(
    command: str,
    pager: str = "less",
    timeout: int = 10,
) -> str:
    """
    Display the manual page for a command.

    Attempts to display the man page for the specified command using
    the system man utility. If a pager is specified, output is displayed
    through the pager.

    Args:
        command: The command name to display man page for (e.g., 'squeue').
        pager: The pager program to use (e.g., 'less', 'more'). The man
               command will use its own pager handling if available.
        timeout: Maximum seconds to wait for command execution.

    Returns:
        The man page content as a string, or error message if man page
        is not available.

    Raises:
        ProcessError: If man command execution fails (but not if man page
                      is simply unavailable - this returns a helpful message).

    Example:
        >>> man_content = run_man_page("squeue")
        >>> if "No manual entry" in man_content:
        ...     print("Man page not available")
    """
    if not command or not command.strip():
        raise ProcessError(command, message="Command name cannot be empty")

    if not check_command_exists("man"):
        raise ProcessError(
            "man",
            message="'man' command not found in PATH",
        )

    try:
        # Run man command
        result: CompletedProcess[str] = subprocess.run(
            ["man", command],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=timeout,
            check=False,
        )

        # man returns non-zero if page doesn't exist, but we still want output
        output = result.stdout or result.stderr

        # If no output, provide helpful message
        if not output:
            output = (
                f"No manual entry found for '{command}'.\n"
                f"Try running: {command} --help"
            )

        # If pager is available, attempt to display through it
        if pager and pager.strip() and check_command_exists(pager):
            try:
                subprocess.run(
                    [pager],
                    input=output,
                    text=True,
                    timeout=timeout,
                    check=False,
                )
            except (subprocess.TimeoutExpired, OSError):
                # If pager fails, just return the output
                pass

        return output

    except subprocess.TimeoutExpired:
        raise ProcessError(
            "man",
            message=f"Man command timed out after {timeout} seconds",
        )
    except OSError as e:
        raise ProcessError(
            "man",
            message=f"Failed to execute man command: {e}",
        )
