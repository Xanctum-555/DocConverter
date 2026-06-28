#!/usr/bin/env python
"""DocConverter launcher — run CLI or web mode."""
import sys
import os

# Remove hermes paths from sys.path
sys.path = [p for p in sys.path if "hermes" not in p.lower()]

# Add backend dir to path
backend_dir = os.path.dirname(os.path.abspath(__file__))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] in ("web", "serve"):
        from web.app import main
        main()
    elif args:
        from cli.main import cli
        cli()
    else:
        print("Usage:")
        print("  docconv web          Start web app")
        print("  docconv <args>       CLI mode (convert, batch, list)")
        print("  docconv --help       Show CLI help")
