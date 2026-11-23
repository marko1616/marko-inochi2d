#!/usr/bin/env python3
"""Peach project launcher. Only the private CLI interpreter uses third-party modules."""
from pathlib import Path
import os
import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True
    from peach_cli.runtime import launch
    try:
        raise SystemExit(launch(Path(__file__).resolve().parent, sys.argv[1:]))
    except KeyboardInterrupt:
        print("Cancelled.", file=sys.stderr)
        raise SystemExit(130)
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"Peach: {exc}", file=sys.stderr)
        raise SystemExit(1)
