"""Reusable Rich UI components for Shelp."""

from typing import List, Optional

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.tree import Tree

from shelp.models import Command, CommandCategory

console = Console()


def create_command_table(
    commands: List[Command],
    title: str = "",
    show_category: bool = True,
) -> Table:
    """Create a Rich table of commands.

    Args:
        commands: List of Command objects
        title: Optional table title
        show_category: Whether to show category column

    Returns:
        Rich Table object
    """
    table = Table(title=title, show_header=True, header_style="bold cyan")

    if show_category:
        table.add_column("Category", style="magenta", width=15)

    table.add_column("Command", style="bright_green", width=20)
    table.add_column("Description", style="white", no_wrap=False)

    for cmd in commands:
        if show_category:
            table.add_row(
                cmd.category.value if cmd.category else "other",
                cmd.name,
                cmd.short_description,
            )
        else:
            table.add_row(cmd.name, cmd.short_description)

    return table


def create_command_detail_panel(command: Command) -> Panel:
    """Create a detailed panel for a single command.

    Args:
        command: Command object

    Returns:
        Rich Panel with command details
    """
    content = Text()

    # Command name and category
    content.append(f"Command: ", style="bold cyan")
    content.append(f"{command.name}\n", style="bright_green bold")

    if command.category:
        content.append(f"Category: ", style="bold cyan")
        content.append(f"{command.category.value}\n", style="magenta")

    # Description
    content.append(f"\n{command.short_description}\n", style="white")

    if command.long_description and command.long_description != command.short_description:
        content.append(f"\n{command.long_description}\n", style="dim white")

    # Examples
    if command.examples:
        content.append(f"\nExamples:\n", style="bold yellow")
        for example in command.examples:
            content.append(f"  $ {example}\n", style="bright_cyan")

    # Tips
    if command.tips:
        content.append(f"\nTips:\n", style="bold yellow")
        for tip in command.tips:
            content.append(f"  • {tip}\n", style="bright_white")

    # Related commands
    if command.related_commands:
        content.append(f"\nRelated Commands:\n", style="bold yellow")
        related = ", ".join(command.related_commands)
        content.append(f"  {related}\n", style="bright_cyan")

    return Panel(
        content,
        title=f"[bold cyan]{command.name}[/bold cyan]",
        expand=False,
        border_style="cyan",
    )


def create_category_tree(registry) -> Tree:
    """Create a Tree view of commands organized by category.

    Args:
        registry: CommandRegistry object

    Returns:
        Rich Tree object
    """
    root = Tree("[bold cyan]Slurm Commands[/bold cyan]", guide_style="cyan")

    # Group commands by category
    by_category = {}
    for cmd in registry.list_all():
        cat = cmd.category.value if cmd.category else "other"
        if cat not in by_category:
            by_category[cat] = []
        by_category[cat].append(cmd)

    # Add categories to tree
    for cat in sorted(by_category.keys()):
        cat_node = root.add(f"[magenta]{cat.title()}[/magenta]")
        for cmd in sorted(by_category[cat], key=lambda c: c.name):
            cat_node.add(f"[bright_green]{cmd.name}[/bright_green]")

    return root


def create_welcome_banner() -> Panel:
    """Create ASCII art welcome banner.

    Returns:
        Rich Panel with banner
    """
    banner = """
     ██████╗ ██╗  ██╗███████╗██╗     ██████╗
    ██╔════╝ ██║  ██║██╔════╝██║     ██╔══██╗
    ██║  █████╗███████║█████╗  ██║     ██████╔╝
    ██║  ╚════╝██╔══██║██╔══╝  ██║     ██╔═══╝
    ╚██████╗   ██║  ██║███████╗███████╗██║
     ╚═════╝   ╚═╝  ╚═╝╚══════╝╚══════╝╚═╝

    Interactive Slurm Help System
    """

    return Panel(
        Text(banner, style="bright_cyan bold", justify="center"),
        expand=False,
        border_style="cyan",
    )


def create_search_results(results: List[Command], query: str) -> Panel:
    """Create formatted search results panel.

    Args:
        results: List of Command objects matching query
        query: Original search query

    Returns:
        Rich Panel with search results
    """
    if not results:
        content = Text(
            f"No commands found matching '{query}'",
            style="yellow",
        )
        return Panel(
            content,
            title=f"[bold yellow]Search Results[/bold yellow]",
            border_style="yellow",
        )

    table = create_command_table(results, show_category=True)
    return Panel(
        table,
        title=f"[bold cyan]Search Results for '{query}'[/bold cyan]",
        border_style="cyan",
    )
