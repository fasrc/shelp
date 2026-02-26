# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Shelp is a modern Python package providing an interactive help system for Slurm (Simple Linux Utility for Resource Management) commands. It's designed to help users discover and learn about Slurm commands through a rich terminal user interface (TUI), powerful search capabilities, and an extensible plugin system.

## Running the Application

### Development Mode

```bash
# Install in editable mode with dependencies
pip install -e .

# Run the interactive TUI
python -m shelp

# Run with specific commands
python -m shelp list
python -m shelp search "partition"
python -m shelp show squeue
```

### Installed Mode

```bash
# After installation via pip
shelp
shelp list
shelp search "job"
```

### Direct Execution

```bash
# Run the module directly
python -m shelp.cli
```

## Package Structure

```
shelp/
├── __init__.py              # Package initialization with version and exports
├── cli.py                   # Click command-line interface and entry point
├── models.py                # Dataclass models (Command, CommandCategory, UserConfig)
├── registry.py              # CommandRegistry for managing and searching commands
├── config.py                # ConfigManager for loading/saving user configuration
├── errors.py                # Custom exception hierarchy
├── __main__.py              # Module entry point
│
├── commands/                # Command definitions
│   ├── __init__.py
│   ├── slurm_commands.py    # Standard Slurm commands (squeue, sbatch, etc.)
│   └── custom_commands.py   # Built-in custom helper commands
│
├── ui/                      # User interface layer
│   ├── __init__.py
│   ├── interactive.py       # Interactive TUI mode using Rich
│   ├── components.py        # Rich UI components (tables, panels, etc.)
│   ├── formatter.py         # Help text formatting
│   └── themes.py            # Terminal color themes
│
├── plugins/                 # Plugin system
│   ├── __init__.py
│   └── loader.py            # YAML plugin loader and validator
│
└── utils/                   # Utility functions
    ├── __init__.py
    ├── process.py           # Process execution (man, --help, etc.)
    └── validation.py        # Data validation utilities
```

## Key Components

### Models (models.py)

- **CommandCategory** (Enum): Categories for organizing commands
  - JOB_MANAGEMENT
  - INFORMATION
  - ACCOUNTING
  - CUSTOM_TOOLS
  - USER_DEFINED

- **Command** (Dataclass): Represents a single Slurm command with:
  - name, category, short_description, long_description
  - examples, related_commands, tips
  - is_custom, source flags

- **UserConfig** (Dataclass): User preferences and settings
  - theme, pager, auto_search, show_tips
  - custom_command_dirs, aliases

### Registry (registry.py)

**CommandRegistry**: Central registry for command management
- `register(command)` — Add a command to the registry
- `get(name)` — Retrieve a command by name
- `search(query)` — Full-text regex search across all commands
- `get_by_category(category)` — List commands in a category
- `list_all()` — Get all commands, sorted by name or category
- `get_related(command_name)` — Get related commands
- `size()`, `exists()` — Query registry state

### Interactive UI (ui/interactive.py)

**InteractiveMode**: Rich-based TUI for browsing and searching commands
- Main event loop and menu system
- Command selection and detail display
- Search and filter functionality
- Integration with process utilities for help/man pages

### Configuration (config.py)

**ConfigManager**: Handles loading and saving configuration
- Loads from ~/.config/shelp/config.yaml
- Environment variable overrides
- Plugin directory scanning
- Alias management

### Plugin System (plugins/loader.py)

**PluginLoader**: YAML-based plugin system
- Loads command definitions from YAML files
- Validates plugin structure
- Supports multiple plugin directories
- Hot-reloading support

## Design Patterns

### Registry Pattern
Commands are managed through a central CommandRegistry that provides efficient lookup and search without exposing internal data structures.

### Plugin Architecture
Commands can be extended via YAML plugins without modifying core code. Plugins are loaded at startup and integrated seamlessly.

### Dataclass Models
Use dataclasses for Command and UserConfig to ensure type safety and validation through `__post_init__` hooks.

### Separation of Concerns
- **models.py**: Data structures and validation
- **registry.py**: Business logic and search
- **config.py**: Configuration management
- **ui/**: Presentation layer
- **commands/**: Command definitions
- **plugins/**: Extension mechanism

## Dependencies

### Core Dependencies
- **click** (>=8.1.0) — Command-line interface framework
- **rich** (>=13.0.0) — Beautiful terminal output
- **pyyaml** (>=6.0) — Plugin configuration parsing

### Development Dependencies
- **pytest** — Testing framework
- **pytest-cov** — Coverage reporting
- **black** — Code formatting
- **ruff** — Fast linting
- **mypy** — Static type checking

## Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage report
pytest --cov=shelp --cov-report=html

# Run specific test module
pytest tests/test_registry.py -v

# Run specific test function
pytest tests/test_registry.py::test_search -v
```

### Test Structure

```
tests/
├── test_models.py           # Test Command, CommandCategory, UserConfig
├── test_registry.py         # Test CommandRegistry search and lookup
├── test_config.py           # Test ConfigManager and YAML loading
├── test_plugins.py          # Test plugin loader validation
├── test_ui.py              # Test UI components and formatting
└── conftest.py             # pytest fixtures and configuration
```

## Code Style and Quality

### Formatting with Black
```bash
black shelp/
```

### Linting with Ruff
```bash
ruff check shelp/
```

### Type Checking with mypy
```bash
mypy shelp/
```

### All at Once
```bash
black shelp/ && ruff check shelp/ && mypy shelp/
```

## Development Workflow

1. **Create a feature branch**: `git checkout -b feature/name`
2. **Make changes**: Edit files in `shelp/`
3. **Add tests**: Create or update tests in `tests/`
4. **Run tests**: `pytest` to verify functionality
5. **Format code**: `black shelp/`
6. **Lint**: `ruff check shelp/`
7. **Type check**: `mypy shelp/`
8. **Commit**: `git commit -m "Description"`
9. **Push and open PR**: `git push origin feature/name`

## Common Tasks

### Adding a New Command

1. Create a Command dataclass instance in `shelp/commands/custom_commands.py`
2. Register it in the CommandRegistry in `shelp/cli.py`
3. Add tests in `tests/test_commands.py`

Example:
```python
from shelp.models import Command, CommandCategory

my_command = Command(
    name="mycommand",
    category=CommandCategory.JOB_MANAGEMENT,
    short_description="Short description",
    long_description="Longer description",
    examples=["mycommand --help"],
    related_commands=["squeue"],
    tips=["Useful tip"],
    is_custom=True,
    source="custom"
)
```

### Creating a Plugin

1. Create `~/.config/shelp/plugins/my_plugin.yaml`
2. Define commands in YAML format
3. Plugin loader will automatically discover and load it

Example YAML:
```yaml
commands:
  - name: my-command
    category: custom_tools
    short_description: "Description"
    long_description: "Longer description"
    examples:
      - "my-command --help"
    related_commands: []
    tips: []
```

### Modifying the UI

1. Edit `shelp/ui/interactive.py` for main TUI logic
2. Edit `shelp/ui/components.py` to add/modify Rich components
3. Edit `shelp/ui/formatter.py` for help text formatting
4. Edit `shelp/ui/themes.py` to add color themes

## Debugging

### Enable Debug Output
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Common Issues

**Slurm commands not found**: Check that Slurm is installed via `which squeue`

**Man pages missing**: Install with `apt-get install slurm-wlm-doc` (Ubuntu) or `yum install slurm-doc` (CentOS)

**Plugins not loading**: Verify YAML syntax and file permissions

**Search not working**: Ensure regex patterns are valid, check `registry.py` search method

## Performance Notes

- **Search**: Uses compiled regex for efficiency
- **Registry**: O(1) lookup by command name, O(n) for search
- **UI**: Rich components render efficiently in terminal
- **Plugins**: Loaded once at startup, hot-reloading available

## Version Management

Current version: **2.0.0** (defined in `shelp/__init__.py` as `__version__`)

Follow semantic versioning:
- MAJOR: Breaking API changes
- MINOR: New features, backward compatible
- PATCH: Bug fixes

## Contributing Guidelines

See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed guidelines.

Key points:
- Write tests for new features
- Follow code style (black, ruff, mypy)
- Update documentation
- Write clear commit messages
- Open PR with description of changes

## Useful References

- [Rich Documentation](https://rich.readthedocs.io/)
- [Click Documentation](https://click.palletsprojects.com/)
- [Slurm Documentation](https://slurm.schedmd.com/)
- [YAML Specification](https://yaml.org/spec/1.2/spec.html)
