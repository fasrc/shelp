"""
Custom exceptions for the Shelp package.

This module defines all custom exception classes used throughout the shelp
application for error handling and reporting.
"""


class ShelpError(Exception):
    """
    Base exception class for all Shelp-specific errors.

    All custom exceptions in the Shelp package inherit from this class,
    allowing for unified error handling.
    """

    pass


class CommandNotFoundError(ShelpError):
    """
    Raised when a requested command is not found in the registry.

    Attributes:
        command_name (str): The name of the command that was not found.
        message (str): Detailed error message.
    """

    def __init__(self, command_name: str, message: str | None = None) -> None:
        """
        Initialize CommandNotFoundError.

        Args:
            command_name: The name of the command that was not found.
            message: Optional detailed error message. If not provided,
                     a default message is generated.
        """
        self.command_name = command_name
        if message is None:
            message = f"Command '{command_name}' not found in registry"
        super().__init__(message)


class PluginError(ShelpError):
    """
    Raised when there is an error loading or executing a plugin.

    This exception is used for issues related to custom command plugins,
    including load failures and execution errors.
    """

    pass


class ConfigError(ShelpError):
    """
    Raised when there is an error with configuration loading or validation.

    This exception indicates issues with user configuration files, settings,
    or configuration validation.
    """

    pass


class ProcessError(ShelpError):
    """
    Raised when a subprocess command fails or times out.

    Attributes:
        command (str): The command that failed.
        return_code (int | None): The return code from the process.
        message (str): Detailed error message.
    """

    def __init__(
        self,
        command: str,
        return_code: int | None = None,
        message: str | None = None,
    ) -> None:
        """
        Initialize ProcessError.

        Args:
            command: The command that failed.
            return_code: The return code from the failed process.
            message: Optional detailed error message.
        """
        self.command = command
        self.return_code = return_code
        if message is None:
            if return_code is not None:
                message = (
                    f"Process '{command}' failed with return code {return_code}"
                )
            else:
                message = f"Process '{command}' failed"
        super().__init__(message)
