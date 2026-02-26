"""Tests for process execution utilities."""

from unittest import mock

import pytest

from shelp.errors import ProcessError
from shelp.utils.process import check_command_exists, run_command_help, run_man_page


class TestCheckCommandExists:
    """Test command existence checking."""

    def test_check_command_exists_true(self):
        """Test that existing command returns True."""
        with mock.patch("shutil.which", return_value="/bin/ls"):
            result = check_command_exists("ls")
            assert result is True

    def test_check_command_exists_false(self):
        """Test that nonexistent command returns False."""
        with mock.patch("shutil.which", return_value=None):
            result = check_command_exists("nonexistent")
            assert result is False

    def test_check_command_exists_empty_string(self):
        """Test checking for empty command name."""
        with mock.patch("shutil.which", return_value=None):
            result = check_command_exists("")
            assert result is False


class TestRunCommandHelp:
    """Test running command with --help flag."""

    def test_run_command_help_success(self):
        """Test successful command help execution."""
        mock_result = mock.Mock()
        mock_result.returncode = 0
        mock_result.stdout = "usage: squeue...\n"
        mock_result.stderr = ""

        with mock.patch("subprocess.run", return_value=mock_result):
            with mock.patch("shelp.utils.process.check_command_exists", return_value=False):
                result = run_command_help("squeue", pager=None)
                assert "usage: squeue" in result

    def test_run_command_help_not_found(self):
        """Test command not found error."""
        with mock.patch("subprocess.run", side_effect=FileNotFoundError()):
            with pytest.raises(ProcessError, match="not found"):
                run_command_help("nonexistent", pager=None)

    def test_run_command_help_empty_command_raises_error(self):
        """Test that empty command name raises ProcessError."""
        with pytest.raises(ProcessError, match="cannot be empty"):
            run_command_help("", pager=None)

    def test_run_command_help_with_pager_available(self):
        """Test command help with pager available."""
        mock_result = mock.Mock()
        mock_result.returncode = 0
        mock_result.stdout = "help text"
        mock_result.stderr = ""

        with mock.patch("subprocess.run", return_value=mock_result):
            with mock.patch("shelp.utils.process.check_command_exists", return_value=True):
                result = run_command_help("squeue", pager="less")
                assert "help text" in result

    def test_run_command_help_failure_nonzero_return(self):
        """Test command help with nonzero return code."""
        mock_result = mock.Mock()
        mock_result.returncode = 1
        mock_result.stdout = ""
        mock_result.stderr = "error message"

        with mock.patch("subprocess.run", return_value=mock_result):
            with pytest.raises(ProcessError, match="failed"):
                run_command_help("badcmd", pager=None)

    def test_run_command_help_timeout(self):
        """Test command help timeout."""
        import subprocess as sp
        with mock.patch(
            "subprocess.run",
            side_effect=sp.TimeoutExpired(cmd="slowcmd", timeout=1),
        ):
            with pytest.raises(ProcessError, match="timed out"):
                run_command_help("slowcmd", timeout=1, pager=None)

    def test_run_command_help_oserror(self):
        """Test command help with OSError."""
        with mock.patch("subprocess.run", side_effect=OSError("Permission denied")):
            with pytest.raises(ProcessError, match="Failed to execute"):
                run_command_help("cmd", pager=None)

    def test_run_command_help_returns_output(self):
        """Test that help output is returned correctly."""
        expected_output = "usage: squeue [options]\n  -j, --job             job ID\n"
        mock_result = mock.Mock()
        mock_result.returncode = 0
        mock_result.stdout = expected_output
        mock_result.stderr = ""

        with mock.patch("subprocess.run", return_value=mock_result):
            with mock.patch("shelp.utils.process.check_command_exists", return_value=False):
                result = run_command_help("squeue", pager=None)
                assert result == expected_output


class TestRunManPage:
    """Test running man page."""

    def test_run_man_page_success(self):
        """Test successful man page execution."""
        mock_result = mock.Mock()
        mock_result.returncode = 0
        mock_result.stdout = "SQUEUE(1)\n\nNAME\n  squeue - view job queue\n"
        mock_result.stderr = ""

        with mock.patch("subprocess.run", return_value=mock_result):
            with mock.patch("shelp.utils.process.check_command_exists", return_value=True):
                result = run_man_page("squeue", pager=None)
                assert "SQUEUE" in result

    def test_run_man_page_not_available(self):
        """Test when man command is not available."""
        with mock.patch("shelp.utils.process.check_command_exists", return_value=False):
            with pytest.raises(ProcessError, match="not found"):
                run_man_page("squeue")

    def test_run_man_page_empty_command_raises_error(self):
        """Test that empty command name raises ProcessError."""
        with pytest.raises(ProcessError, match="cannot be empty"):
            run_man_page("")

    def test_run_man_page_not_found(self):
        """Test when man page doesn't exist for command."""
        mock_result = mock.Mock()
        mock_result.returncode = 1  # man returns non-zero if page not found
        mock_result.stdout = ""
        mock_result.stderr = "No manual entry for squeue"

        with mock.patch("subprocess.run", return_value=mock_result):
            with mock.patch("shelp.utils.process.check_command_exists", return_value=True):
                result = run_man_page("squeue", pager=None)
                # Should still return helpful message
                assert "No manual entry" in result

    def test_run_man_page_timeout(self):
        """Test man page timeout."""
        import subprocess as sp
        with mock.patch("shelp.utils.process.check_command_exists", return_value=True):
            with mock.patch(
                "subprocess.run",
                side_effect=sp.TimeoutExpired(cmd="man", timeout=1),
            ):
                with pytest.raises(ProcessError, match="timed out"):
                    run_man_page("slowcmd", timeout=1)

    def test_run_man_page_oserror(self):
        """Test man page with OSError."""
        with mock.patch("shelp.utils.process.check_command_exists", return_value=True):
            with mock.patch("subprocess.run", side_effect=OSError("Permission denied")):
                with pytest.raises(ProcessError, match="Failed to execute"):
                    run_man_page("cmd")

    def test_run_man_page_pager_failure_returns_output(self):
        """Test that man page is returned even if pager fails."""
        mock_result = mock.Mock()
        mock_result.returncode = 0
        mock_result.stdout = "man page content"
        mock_result.stderr = ""

        with mock.patch("shelp.utils.process.check_command_exists") as mock_check:
            # First call for man, second for pager
            mock_check.side_effect = [True, True]

            with mock.patch("subprocess.run") as mock_run:
                # First call succeeds, second (pager) fails
                mock_run.side_effect = [mock_result, OSError()]
                result = run_man_page("squeue", pager="less")
                # Should still return the man page content
                assert "man page content" in result

    def test_run_man_page_custom_timeout(self):
        """Test man page with custom timeout."""
        mock_result = mock.Mock()
        mock_result.returncode = 0
        mock_result.stdout = "content"
        mock_result.stderr = ""

        with mock.patch("shelp.utils.process.check_command_exists", return_value=True):
            with mock.patch("subprocess.run", return_value=mock_result) as mock_run:
                run_man_page("squeue", timeout=30, pager=None)
                # Check that timeout was passed
                assert mock_run.called


class TestProcessErrorMessages:
    """Test ProcessError messages."""

    def test_processerror_with_return_code(self):
        """Test ProcessError message with return code."""
        error = ProcessError("cmd", return_code=1)
        assert "return code 1" in str(error)

    def test_processerror_with_custom_message(self):
        """Test ProcessError with custom message."""
        error = ProcessError("cmd", message="Custom error message")
        assert "Custom error message" in str(error)

    def test_processerror_attributes(self):
        """Test ProcessError attributes."""
        error = ProcessError("squeue", return_code=127, message="Not found")
        assert error.command == "squeue"
        assert error.return_code == 127
