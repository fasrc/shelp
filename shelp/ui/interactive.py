"""Interactive TUI mode for Shelp."""

import random
import sys
from typing import List, Optional

from rich.columns import Columns
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.table import Table
from rich.text import Text

from shelp.models import Command, CommandCategory
from shelp.registry import CommandRegistry
from shelp.config import ConfigManager
from shelp.utils.process import (
    run_command_help,
    run_man_page,
    check_command_exists,
)
from shelp.errors import ShelpError
from shelp.ui.components import (
    create_command_table,
    create_command_detail_panel,
    create_category_tree,
    create_welcome_banner,
    create_search_results,
)
from shelp.ui.formatter import HelpFormatter


class InteractiveMode:
    """Main interactive TUI for Shelp."""

    def __init__(self, registry: CommandRegistry, config: ConfigManager):
        """Initialize interactive mode.

        Args:
            registry: CommandRegistry instance
            config: ConfigManager instance
        """
        self.registry = registry
        self.config = config
        self.console = Console()
        self.formatter = HelpFormatter(self.console)
        self.running = True

    def run(self) -> None:
        """Run the interactive mode main loop."""
        try:
            self._show_welcome()
            self._main_menu_loop()
        except KeyboardInterrupt:
            self.console.print("\n[yellow]Goodbye![/yellow]")
            sys.exit(0)
        except Exception as e:
            self.console.print(f"[red]Error: {e}[/red]")
            sys.exit(1)

    def _show_welcome(self) -> None:
        """Display welcome banner and tip of the day."""
        self.console.clear()
        self.console.print(create_welcome_banner())

        # Show tip of the day
        all_commands = self.registry.list_all()
        commands_with_tips = [c for c in all_commands if c.tips]

        if commands_with_tips:
            tip_command = random.choice(commands_with_tips)
            tip = random.choice(tip_command.tips)
            tip_panel = Panel(
                f"[bold]{tip_command.name}[/bold cyan]: {tip}",
                title="[bold cyan]Tip of the Day[/bold cyan]",
                border_style="cyan",
            )
            self.console.print(tip_panel)

        self.console.print(
            "\n[cyan]Loading[/cyan] [bright_green]"
            f"{len(all_commands)}[/bright_green] [cyan]commands...[/cyan]\n"
        )

    def _main_menu_loop(self) -> None:
        """Main menu loop with user input."""
        while self.running:
            self.console.print(
                "\n[bold cyan]Main Menu[/bold cyan] "
                "[dim]Press [yellow]?[/yellow] for help[/dim]\n"
            )

            self.console.print("[cyan]Commands:[/cyan]")
            self.console.print("  [bright_green][L][/bright_green]ist all")
            self.console.print("  [bright_green][C][/bright_green]ategories")
            self.console.print("  [bright_green][S][/bright_green]earch")
            self.console.print("  [bright_green][#][/bright_green] Quick select")
            self.console.print("  [bright_green][Q][/bright_green]uit")
            self.console.print("  [bright_green][?][/bright_green]Help")

            choice = (
                Prompt.ask("\n[cyan]Choose[/cyan]", default="l").lower().strip()
            )

            if choice in ("q", "quit"):
                self.running = False
                self.console.print("[yellow]Goodbye![/yellow]")
            elif choice in ("l", "list"):
                self._show_all_commands()
            elif choice in ("c", "categories"):
                self._browse_categories()
            elif choice in ("s", "search"):
                self._search_commands()
            elif choice == "?":
                self._show_help()
            elif choice.isdigit():
                self._quick_select(int(choice))
            else:
                self.console.print("[yellow]Invalid choice[/yellow]")

    def _show_help(self) -> None:
        """Show help information."""
        help_text = Text()
        help_text.append("Shelp Commands\n\n", style="bold cyan")
        help_text.append("L - List all commands in a table\n", style="white")
        help_text.append("C - Browse commands by category\n", style="white")
        help_text.append("S - Search for specific commands\n", style="white")
        help_text.append("# - Quick select by command number\n", style="white")
        help_text.append("Q - Quit the application\n", style="white")
        help_text.append("? - Show this help\n\n", style="white")
        help_text.append(
            "Tips:\n",
            style="bold yellow",
        )
        help_text.append(
            "  • Type partial command names to search\n",
            style="white",
        )
        help_text.append(
            "  • View man pages and --help for any command\n",
            style="white",
        )

        help_panel = Panel(
            help_text,
            title="[bold cyan]Help[/bold cyan]",
            border_style="cyan",
        )
        self.console.print(help_panel)

    def _show_all_commands(self) -> None:
        """Show all commands in a numbered list with category grouping."""
        self.console.clear()

        commands = self.registry.list_all()

        # Group by category
        by_category = {}
        for cmd in commands:
            cat = cmd.category.value if cmd.category else "other"
            if cat not in by_category:
                by_category[cat] = []
            by_category[cat].append(cmd)

        # Create master table
        table = Table(
            title="All Commands",
            show_header=True,
            header_style="bold cyan",
        )
        table.add_column("#", style="yellow bold", width=3)
        table.add_column("Category", style="magenta", width=15)
        table.add_column("Command", style="bright_green bold", width=20)
        table.add_column("Description", style="white")

        num = 1
        cmd_map = {}

        for cat in sorted(by_category.keys()):
            for cmd in sorted(by_category[cat], key=lambda c: c.name):
                table.add_row(
                    str(num),
                    cat,
                    cmd.name,
                    cmd.short_description,
                )
                cmd_map[num] = cmd
                num += 1

        self.console.print(table)
        self.console.print(
            "\n[dim]Type a number to view details, or press Enter to return[/dim]"
        )

        try:
            choice = Prompt.ask("[cyan]Select command[/cyan]", default="")
            if choice.isdigit() and int(choice) in cmd_map:
                self._show_command_detail(cmd_map[int(choice)])
        except Exception:
            pass

    def _browse_categories(self) -> None:
        """Browse commands by category."""
        self.console.clear()

        commands = self.registry.list_all()

        # Group by category
        by_category = {}
        for cmd in commands:
            cat = cmd.category.value if cmd.category else "other"
            if cat not in by_category:
                by_category[cat] = []
            by_category[cat].append(cmd)

        categories = sorted(by_category.keys())

        # Show category selection
        cat_table = Table(
            title="Command Categories",
            show_header=True,
            header_style="bold cyan",
        )
        cat_table.add_column("#", style="yellow bold", width=3)
        cat_table.add_column("Category", style="bright_green bold", width=20)
        cat_table.add_column("Commands", style="white", width=10)

        for i, cat in enumerate(categories, 1):
            cat_table.add_row(str(i), cat, str(len(by_category[cat])))

        self.console.print(cat_table)

        try:
            choice = Prompt.ask("[cyan]Select category[/cyan]", default="")
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(categories):
                    selected_cat = categories[idx]
                    self._show_category_commands(
                        selected_cat,
                        by_category[selected_cat],
                    )
        except Exception:
            pass

    def _show_category_commands(
        self,
        category: str,
        commands: List[Command],
    ) -> None:
        """Show commands in a specific category.

        Args:
            category: Category name
            commands: List of commands in category
        """
        self.console.clear()

        table = create_command_table(commands, title=category.title(), show_category=False)
        self.console.print(table)

        self.console.print(
            "\n[dim]Type a command name to view details, or press Enter to return[/dim]"
        )

        try:
            choice = Prompt.ask("[cyan]Select command[/cyan]", default="").strip()
            if choice:
                cmd = next(
                    (c for c in commands if c.name.lower() == choice.lower()),
                    None,
                )
                if cmd:
                    self._show_command_detail(cmd)
                else:
                    self.console.print(
                        f"[yellow]Command '{choice}' not found[/yellow]"
                    )
        except Exception:
            pass

    def _search_commands(self) -> None:
        """Interactive command search with fuzzy matching."""
        self.console.clear()

        query = Prompt.ask("[cyan]Search for command[/cyan]").strip()

        if not query:
            return

        # Fuzzy search
        results = self.registry.search(query)

        if not results:
            self.console.print(
                create_search_results([], query),
            )
        else:
            # Show results table
            table = create_command_table(results, show_category=True)
            panel = Panel(
                table,
                title=f"[bold cyan]Search Results for '{query}'[/bold cyan]",
                border_style="cyan",
            )
            self.console.print(panel)

            self.console.print(
                "\n[dim]Type a command name to view details, or press Enter to return[/dim]"
            )

            try:
                choice = Prompt.ask("[cyan]Select command[/cyan]", default="").strip()
                if choice:
                    cmd = next(
                        (c for c in results if c.name.lower() == choice.lower()),
                        None,
                    )
                    if cmd:
                        self._show_command_detail(cmd)
            except Exception:
                pass

    def _quick_select(self, index: int) -> None:
        """Quick select by command index.

        Args:
            index: Command index
        """
        all_commands = self.registry.list_all()
        if 1 <= index <= len(all_commands):
            cmd = all_commands[index - 1]
            self._show_command_detail(cmd)
        else:
            self.console.print(
                f"[yellow]Invalid command number (1-{len(all_commands)})[/yellow]"
            )

    def _show_command_detail(self, command: Command) -> None:
        """Show detailed view of a command with interactive options.

        Args:
            command: Command object to display
        """
        self.console.clear()

        # Display command detail panel
        detail_panel = create_command_detail_panel(command)
        self.console.print(detail_panel)

        self.console.print("\n[cyan]Options:[/cyan]")
        self.console.print(
            "  [bright_green][H][/bright_green]elp - View --help output"
        )
        self.console.print(
            "  [bright_green][M][/bright_green]an - View man page"
        )

        if command.related_commands:
            self.console.print(
                "  [bright_green][R][/bright_green]elated - View related commands"
            )

        self.console.print("  [bright_green][B][/bright_green]ack - Return to menu")

        while True:
            choice = (
                Prompt.ask(
                    "\n[cyan]Choose[/cyan]",
                    default="b",
                ).lower().strip()
            )

            if choice in ("b", "back"):
                break
            elif choice in ("h", "help"):
                self._view_command_help(command)
            elif choice in ("m", "man"):
                self._view_man_page(command)
            elif choice in ("r", "related") and command.related_commands:
                self._show_related_commands(command)
            else:
                self.console.print("[yellow]Invalid choice[/yellow]")

    def _view_command_help(self, command: Command) -> None:
        """View --help output for a command.

        Args:
            command: Command object
        """
        try:
            self.console.print(
                f"\n[cyan]Loading help for[/cyan] [bright_green]{command.name}[/bright_green]...\n"
            )

            if check_command_exists(command.name):
                output = run_command_help(command.name)
                formatted = self.formatter.format_help_output(output)

                help_panel = Panel(
                    formatted,
                    title=f"[bold cyan]{command.name} --help[/bold cyan]",
                    border_style="cyan",
                    expand=False,
                )
                self.console.print(help_panel)
            else:
                self.console.print(
                    f"[yellow]Command '{command.name}' not found on system[/yellow]"
                )

            Prompt.ask("\n[dim]Press Enter to continue[/dim]")

        except Exception as e:
            self.console.print(f"[red]Error loading help: {e}[/red]")

    def _view_man_page(self, command: Command) -> None:
        """View man page for a command.

        Args:
            command: Command object
        """
        try:
            self.console.print(
                f"\n[cyan]Opening man page for[/cyan] [bright_green]{command.name}[/bright_green]..."
            )

            if check_command_exists(command.name):
                run_man_page(command.name)
            else:
                self.console.print(
                    f"[yellow]Command '{command.name}' not found on system[/yellow]"
                )

        except Exception as e:
            self.console.print(f"[red]Error loading man page: {e}[/red]")

    def _show_related_commands(self, command: Command) -> None:
        """Show commands related to the current command.

        Args:
            command: Command object
        """
        if not command.related_commands:
            return

        related = [
            cmd
            for cmd in self.registry.list_all()
            if cmd.name in command.related_commands
        ]

        if not related:
            self.console.print("[yellow]No related commands found[/yellow]")
            return

        self.console.clear()
        table = create_command_table(
            related,
            title=f"Commands Related to {command.name}",
            show_category=True,
        )
        self.console.print(table)

        try:
            choice = Prompt.ask(
                "[cyan]Select command to view[/cyan]",
                default="",
            ).strip()
            if choice:
                cmd = next(
                    (c for c in related if c.name.lower() == choice.lower()),
                    None,
                )
                if cmd:
                    self._show_command_detail(cmd)
        except Exception:
            pass
