"""
Command-line interface for Shelp using Click.

Provides both a rich interactive TUI mode and direct CLI subcommands
for querying Slurm command help.
"""

from pathlib import Path
from typing import Optional

import click
from rich.console import Console
from rich.table import Table

from shelp import __version__
from shelp.commands.custom_commands import get_custom_commands
from shelp.commands.slurm_commands import get_slurm_commands
from shelp.config import ConfigManager
from shelp.errors import ShelpError
from shelp.models import CommandCategory
from shelp.plugins.loader import PluginLoader
from shelp.registry import CommandRegistry
from shelp.ui.components import (
    create_category_tree,
    create_command_detail_panel,
    create_command_table,
)

console = Console()


def _build_registry(config: Optional[ConfigManager] = None) -> CommandRegistry:
    """Build and populate the command registry.

    Args:
        config: Optional ConfigManager for plugin loading.

    Returns:
        Fully populated CommandRegistry.
    """
    registry = CommandRegistry()

    # Load built-in commands
    for cmd in get_slurm_commands():
        registry.register(cmd)
    for cmd in get_custom_commands():
        registry.register(cmd)

    # Load plugins
    if config:
        try:
            loader = PluginLoader(config.get_plugin_dirs())
            yaml_commands, python_plugins = loader.load_all()
            for cmd in yaml_commands:
                try:
                    registry.register(cmd)
                except ValueError:
                    pass
            for plugin in python_plugins:
                for cmd in plugin.get_commands():
                    try:
                        registry.register(cmd)
                    except ValueError:
                        pass
        except Exception:
            pass  # Don't crash if plugins fail to load

    return registry


@click.group(invoke_without_command=True)
@click.version_option(version=__version__, prog_name="shelp")
@click.pass_context
def main(ctx: click.Context) -> None:
    """Shelp - Interactive Slurm Help System.

    Discover and learn about Slurm commands with a beautiful TUI,
    powerful search, and plugin support.
    """
    ctx.ensure_object(dict)

    if ctx.invoked_subcommand is None:
        # Default to interactive mode
        ctx.invoke(interactive)


@main.command()
def interactive() -> None:
    """Launch the interactive TUI mode (default)."""
    from shelp.ui.interactive import InteractiveMode

    config = ConfigManager()
    registry = _build_registry(config)
    tui = InteractiveMode(registry, config)

    try:
        tui.run()
    except ShelpError as e:
        console.print(f"[red]Error: {e}[/red]")
        raise SystemExit(1)


@main.command(name="list")
@click.option(
    "--category", "-c",
    type=click.Choice(
        [c.value for c in CommandCategory],
        case_sensitive=False,
    ),
    default=None,
    help="Filter by category.",
)
@click.option("--custom-only", is_flag=True, help="Show only custom commands.")
def list_commands(category: Optional[str], custom_only: bool) -> None:
    """List all available Slurm commands."""
    registry = _build_registry()
    commands = registry.list_all(sort_by="category")

    if category:
        cat_enum = CommandCategory(category)
        commands = [c for c in commands if c.category == cat_enum]

    if custom_only:
        commands = [c for c in commands if c.is_custom]

    if not commands:
        console.print("[yellow]No commands found matching filters.[/yellow]")
        return

    table = create_command_table(commands, title="Available Commands", show_category=True)
    console.print(table)
    console.print(f"\n[dim]{len(commands)} commands total[/dim]")


@main.command()
@click.argument("query")
@click.option("--limit", "-l", default=20, help="Maximum results to show.")
def search(query: str, limit: int) -> None:
    """Search for commands matching QUERY."""
    registry = _build_registry()
    results = registry.search(query)[:limit]

    if not results:
        console.print(f"[yellow]No commands found matching '{query}'[/yellow]")
        return

    table = create_command_table(results, title=f"Search: '{query}'", show_category=True)
    console.print(table)
    console.print(f"\n[dim]{len(results)} result(s)[/dim]")


@main.command()
@click.argument("command")
@click.option("--help-output", "-h", is_flag=True, help="Show system --help output.")
@click.option("--man", "-m", is_flag=True, help="Show man page.")
def show(command: str, help_output: bool, man: bool) -> None:
    """Show detailed help for a specific COMMAND."""
    registry = _build_registry()
    cmd = registry.get(command)

    if not cmd:
        console.print(f"[red]Command '{command}' not found.[/red]")
        raise SystemExit(1)

    console.print(create_command_detail_panel(cmd))

    if help_output:
        from shelp.utils.process import run_command_help, check_command_exists

        if check_command_exists(cmd.name):
            run_command_help(cmd.name)
        else:
            console.print(f"[yellow]{cmd.name} not found on system[/yellow]")

    if man:
        from shelp.utils.process import run_man_page, check_command_exists

        if check_command_exists(cmd.name):
            run_man_page(cmd.name)
        else:
            console.print(f"[yellow]{cmd.name} not found on system[/yellow]")


@main.command()
def categories() -> None:
    """Browse commands organized by category."""
    registry = _build_registry()
    tree = create_category_tree(registry)
    console.print(tree)


@main.command()
def config() -> None:
    """Show current Shelp configuration."""
    cfg = ConfigManager()

    table = Table(title="Shelp Configuration", show_header=True, header_style="bold cyan")
    table.add_column("Setting", style="bright_green", width=25)
    table.add_column("Value", style="white")

    table.add_row("Theme", cfg.config.theme)
    table.add_row("Pager", cfg.config.pager)
    table.add_row("Auto Search", str(cfg.config.auto_search))
    table.add_row("Show Tips", str(cfg.config.show_tips))
    table.add_row("Config File", str(cfg.config_path))
    table.add_row("Plugin Dir", str(cfg.DEFAULT_PLUGIN_DIR))

    if cfg.config.custom_command_dirs:
        table.add_row("Custom Dirs", ", ".join(cfg.config.custom_command_dirs))

    if cfg.config.aliases:
        aliases = ", ".join(f"{k}={v}" for k, v in cfg.config.aliases.items())
        table.add_row("Aliases", aliases)

    console.print(table)


if __name__ == "__main__":
    main()
