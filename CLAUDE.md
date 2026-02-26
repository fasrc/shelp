# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Shelp is a Python script that provides an interactive help system for Slurm (Simple Linux Utility for Resource Management) commands. It's designed to help users discover and learn about Slurm commands they might not know exist.

## Running the Application

```bash
python3 shelp.py
```

The script is executable and has a proper shebang line, so it can also be run as:

```bash
./shelp.py
```

## Code Architecture

The application is a single Python file (`shelp.py`) with a simple terminal-based interface:

- **Main Loop**: `main()` function provides the interactive menu system
- **Command Database**: `commands` list contains tuples of (command_name, description) for both standard Slurm commands and custom helper commands
- **Help Display**: `display_help()` function handles showing help for commands - uses `--help` and `man` pages for standard Slurm commands, and custom descriptions for helper commands
- **Menu Display**: `show_menu()` function renders the numbered command list with color formatting

## Key Components

### Command Categories
- **Standard Slurm Commands**: `squeue`, `sbatch`, `salloc`, `srun`, `scancel`, `scontrol`, `sinfo`, `sreport`, `sacct`, `sacctmgr`
- **Custom Helper Commands**: `spart`, `showq`, `scalc`, `find-best-partition` (these have custom descriptions rather than invoking system help)

### Color Formatting
Uses ANSI color codes for terminal output:
- `RED` for numbering and emphasis
- `GREEN` for command names and text
- `NC` for resetting colors

### Interactive Features
- Numbered menu selection
- Option to view both `--help` and `man` pages for standard commands
- Continuous loop until user chooses to exit

## Dependencies

- Python 3 (uses standard library only)
- System must have Slurm commands installed for full functionality
- Uses `os.system()` to invoke external commands and pagers (`less`, `man`)

## Development Notes

This is a straightforward educational tool with minimal complexity. The script relies on the system having Slurm installed and accessible via PATH for the help system to work properly with standard commands.