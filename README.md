# 📚 Shelp

> An interactive Slurm help system for discovering and learning HPC commands

[![Python 3.9+](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

## What is Shelp?

Shelp is an interactive terminal user interface (TUI) for exploring and learning Slurm commands. If you've ever wondered "what Slurm commands exist?" or "how do I use this command?" — Shelp is here to help.

Unlike traditional `man` pages, Shelp provides:
- **Organized discovery** — Browse commands by category (job management, information, accounting)
- **Fast search** — Find commands by name, description, or keywords
- **Rich formatting** — Beautiful terminal output with syntax highlighting and tables
- **Practical examples** — Real-world usage examples for each command
- **Related commands** — See commands that work together
- **Tips and tricks** — Expert advice for using commands effectively
- **Plugin support** — Extend Shelp with custom commands via YAML plugins

Perfect for HPC cluster users, system administrators, and anyone learning Slurm.

## Screenshots

*Coming soon* — Interactive TUI with command browser, search, and help views.

## Features

- 🎯 **Interactive TUI** — Beautiful terminal interface built with [Rich](https://github.com/Textualize/rich)
- 🔍 **Powerful Search** — Find commands using regex patterns or simple text search
- 📂 **Category Browser** — Explore commands organized by purpose (jobs, info, accounting, etc.)
- 📋 **Rich Documentation** — Each command includes examples, tips, and related commands
- ⚡ **Fast Lookup** — Instant access to command help and man pages
- 🔌 **Plugin System** — Write custom command plugins in simple YAML format
- ⚙️ **Configurable** — Customize themes, pagers, and behavior via `~/.config/shelp/`
- 💻 **CLI Support** — Use Shelp from scripts with command-line arguments
- 🎨 **Theme Support** — Multiple color themes for terminal customization
- 📖 **Help Integration** — Seamless access to `--help` and `man` pages for Slurm commands

## Quick Start

### Installation

```bash
# Install from PyPI (coming soon)
pip install shelp

# Or install from source
git clone https://github.com/user/shelp.git
cd shelp
pip install -e .
```

### Running Shelp

```bash
# Start interactive mode
shelp

# List all commands
shelp list

# Search for commands
shelp search "job submission"

# Show help for a specific command
shelp show squeue

# List commands by category
shelp categories
```

## Usage

### Interactive Mode

```bash
shelp
```

Once running, you can:
- **Browse** — View all available commands in a table
- **Select** — Choose a command to see full details
- **Search** — Filter commands by name or keywords
- **View Help** — Access `--help` and `man` pages directly
- **Navigate** — Explore related commands

### Command-Line Mode

List all commands:
```bash
shelp list
```

Search for commands:
```bash
shelp search partition
```

Show details for a specific command:
```bash
shelp show squeue
```

List command categories:
```bash
shelp categories
```

View commands in a specific category:
```bash
shelp categories job_management
```

## Interactive Mode

When you run `shelp` without arguments, you enter the interactive TUI mode:

```
╭─────────────────────────────────────────────────────────────╮
│  Shelp - Interactive Slurm Help System v2.0.0               │
│  Type 'help' for commands or 'quit' to exit                │
╰─────────────────────────────────────────────────────────────╯

 ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
 ┃ Available Commands (sorted by name)                      ┃
 ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

  Command          Category            Description
  ─────────────────────────────────────────────────────────
  salloc           job_management      Allocate resources for jobs
  sacct            accounting          Display job accounting information
  sacctmgr         accounting          Slurm resource accounting manager
  ...

shelp>
```

Features in interactive mode:
- **Browse all commands** in a sortable table
- **View command details** with descriptions, examples, and tips
- **Search in real-time** as you type
- **View related commands** at a glance
- **Access help pages** for deeper learning
- **Navigate history** with up/down arrows

## Plugin System

Extend Shelp with custom commands by creating YAML plugin files.

### Creating a Plugin

Create `~/.config/shelp/plugins/my_commands.yaml`:

```yaml
commands:
  - name: my-custom-command
    category: custom_tools
    short_description: "A helpful custom command"
    long_description: |
      This is a longer description of what my custom command does
      and when you might want to use it.
    examples:
      - "my-custom-command --help"
      - "my-custom-command --verbose"
    related_commands:
      - squeue
      - sbatch
    tips:
      - "This command works best with the --verbose flag"
      - "You can combine this with squeue for powerful workflows"
```

### Plugin Structure

Each plugin file can contain multiple commands. Each command requires:

- **name** (required): Command name
- **category** (required): One of `job_management`, `information`, `accounting`, `custom_tools`, `user_defined`
- **short_description** (required): One-line description
- **long_description** (required): 2-3 sentence explanation
- **examples** (optional): List of usage examples
- **related_commands** (optional): List of related command names
- **tips** (optional): List of helpful tips

### Plugin Locations

Shelp searches for plugins in:
1. `~/.config/shelp/plugins/` — User plugins
2. `/etc/shelp/plugins/` — System-wide plugins
3. Custom directories (configured in `~/.config/shelp/config.yaml`)

## Configuration

### Config File Location

`~/.config/shelp/config.yaml`

### Default Configuration

```yaml
# Display settings
theme: default          # default, dark, light
pager: less             # less, more, nano
auto_search: true       # Auto-search as you type

# Behavior settings
show_tips: true         # Show tips when viewing commands
show_related: true      # Show related commands

# Plugin settings
plugin_dirs:
  - ~/.config/shelp/plugins
  - /etc/shelp/plugins

# Aliases for commands
aliases:
  sq: squeue
  sb: sbatch
```

### Configuration Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `theme` | string | `default` | Terminal color theme |
| `pager` | string | `less` | Pager for viewing help |
| `auto_search` | boolean | `true` | Auto-search while typing |
| `show_tips` | boolean | `true` | Show tips with commands |
| `show_related` | boolean | `true` | Show related commands |
| `plugin_dirs` | list | See above | Directories to load plugins from |
| `aliases` | dict | `{}` | Command aliases |

## Architecture

Shelp is organized into modular components:

```
shelp/
├── __init__.py          # Package initialization
├── cli.py              # Command-line interface
├── models.py           # Data models (Command, CommandCategory, UserConfig)
├── registry.py         # Command registry and search
├── config.py           # Configuration management
├── errors.py           # Custom exceptions
├── commands/           # Command definitions
│   ├── slurm_commands.py
│   └── custom_commands.py
├── ui/                 # User interface components
│   ├── interactive.py   # Interactive TUI mode
│   ├── components.py    # Rich UI components
│   ├── formatter.py     # Help formatting
│   └── themes.py        # Color themes
├── plugins/            # Plugin system
│   └── loader.py        # Plugin loading
└── utils/              # Utility functions
    ├── process.py       # Process execution
    └── validation.py    # Data validation
```

### Key Design Patterns

- **Registry Pattern** — Central CommandRegistry for managing all commands
- **Plugin Architecture** — Extensible command system via YAML plugins
- **Dataclass Models** — Type-safe Command and configuration models
- **Separation of Concerns** — UI, logic, and data clearly separated
- **Rich Integration** — Beautiful terminal output with Rich library

## Development

### Setup Development Environment

```bash
# Clone the repository
git clone https://github.com/user/shelp.git
cd shelp

# Create a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode with dev dependencies
pip install -e ".[dev]"
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=shelp

# Run specific test file
pytest tests/test_registry.py

# Run with verbose output
pytest -v
```

### Code Quality

```bash
# Format code with black
black shelp/

# Check with ruff
ruff check shelp/

# Type checking with mypy
mypy shelp/

# All checks together
black shelp/ && ruff check shelp/ && mypy shelp/
```

### Project Structure for Development

```
tests/
├── test_models.py       # Test data models
├── test_registry.py     # Test command registry
├── test_config.py       # Test configuration
├── test_plugins.py      # Test plugin system
└── test_ui.py          # Test UI components
```

## Contributing

Contributions are welcome! Here's how to contribute:

1. **Fork** the repository
2. **Create a feature branch** — `git checkout -b feature/amazing-feature`
3. **Make your changes** — Write code, tests, and documentation
4. **Run tests** — Ensure all tests pass: `pytest`
5. **Check code quality** — `black` and `ruff check`
6. **Commit** — `git commit -m 'Add amazing feature'`
7. **Push** — `git push origin feature/amazing-feature`
8. **Open a PR** — Describe your changes and why they're beneficial

### Code Style

- Follow PEP 8 (enforced by Black)
- Use type hints for all functions
- Write docstrings for public functions and classes
- Add unit tests for new functionality
- Keep functions focused and small

## Troubleshooting

### Slurm Commands Not Found

If you see errors about Slurm commands not being found:

```
Error: squeue command not found
```

Make sure Slurm is installed and accessible:

```bash
which squeue
squeue --version
```

If Slurm isn't installed, Shelp will still work but won't be able to show actual `--help` or `man` pages for Slurm commands.

### Man Pages Not Available

On some systems, man pages for Slurm may not be installed:

```bash
# On Ubuntu/Debian
sudo apt-get install slurm-wlm-doc

# On CentOS/RHEL
sudo yum install slurm-doc
```

### Plugin Not Loading

If custom plugins aren't loading:

1. Check the plugin file is valid YAML: `python -m yaml plugins/my_plugin.yaml`
2. Verify the path is in `config.yaml`
3. Check file permissions: `chmod 644 plugin.yaml`
4. Look for errors in logs: `shelp --debug`

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Citation

If you use Shelp in your research or work, please cite:

```bibtex
@software{shelp2024,
  title={Shelp: Interactive Slurm Help System},
  author={Shelp Contributors},
  year={2024},
  url={https://github.com/user/shelp}
}
```

## Acknowledgments

- Built with [Rich](https://github.com/Textualize/rich) for beautiful terminal output
- Inspired by the need to discover Slurm commands easily
- Thanks to all contributors and users providing feedback

---

**Have questions?** Open an issue on [GitHub](https://github.com/user/shelp/issues) or check the [discussions](https://github.com/user/shelp/discussions).
