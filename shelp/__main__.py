"""
Entry point for the Shelp application.

This module enables running shelp as a package:
    python -m shelp
"""

import sys

from shelp.cli import main

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\nExiting shelp...")
        sys.exit(0)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
