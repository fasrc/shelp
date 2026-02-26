"""Help text formatting utilities for Shelp."""

import re
from typing import List, Optional

from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax
from rich.text import Text


class HelpFormatter:
    """Format and enhance help output for better readability."""

    def __init__(self, console: Optional[Console] = None):
        """Initialize formatter.

        Args:
            console: Optional Rich Console instance
        """
        self.console = console or Console()

    def format_help_output(self, text: str) -> Text:
        """Clean and format raw --help text.

        Enhances readability with colors and structure.

        Args:
            text: Raw help text from command

        Returns:
            Rich Text object with formatting applied
        """
        if not text:
            return Text()

        lines = text.split("\n")
        result = Text()
        in_options = False

        for line in lines:
            # Detect section headers (all caps with optional parentheses)
            if re.match(r"^\s*[A-Z][A-Z\s]+:?$", line.strip()):
                if result.plain and result.plain[-1] != "\n":
                    result.append("\n")
                result.append(f"{line.strip()}\n", style="bold yellow")
                in_options = "OPTION" in line.upper()
                continue

            # Detect option lines (start with -)
            if line.strip().startswith("-"):
                in_options = True
                # Highlight the flag itself
                match = re.match(r"^(\s*)((?:--?[\w-]+(?:,\s*)?)+)(.*)", line)
                if match:
                    indent, flags, rest = match.groups()
                    result.append(indent)
                    result.append(flags, style="bright_cyan bold")
                    result.append(rest + "\n")
                else:
                    result.append(line + "\n", style="bright_cyan")
                continue

            # Regular text
            if line.strip():
                result.append("  " if in_options and line.startswith("  ") else "")
                result.append(line.lstrip() + "\n")
            else:
                result.append("\n")

        return result

    def highlight_flags(self, text: str) -> Text:
        """Highlight --flags and -options in help text.

        Args:
            text: Help text

        Returns:
            Rich Text with flags highlighted
        """
        result = Text()

        # Pattern to match flags: -x, --xxx, --xxx=value
        pattern = r"(--?[\w-]+(?:=\w+)?)"

        pos = 0
        for match in re.finditer(pattern, text):
            # Add text before match
            result.append(text[pos : match.start()])
            # Add flag with color
            result.append(match.group(1), style="bright_cyan bold")
            pos = match.end()

        # Add remaining text
        result.append(text[pos:])

        return result

    def create_examples_panel(self, examples: List[str]) -> Panel:
        """Create a formatted examples panel.

        Args:
            examples: List of example command lines

        Returns:
            Rich Panel with formatted examples
        """
        if not examples:
            return Panel(
                Text("No examples available", style="muted"),
                title="Examples",
                border_style="muted",
            )

        content = Text()
        for i, example in enumerate(examples, 1):
            content.append(f"{i}. ", style="yellow bold")
            content.append(f"$ {example}\n", style="bright_cyan")

        return Panel(
            content,
            title="[bold yellow]Examples[/bold yellow]",
            border_style="yellow",
        )
