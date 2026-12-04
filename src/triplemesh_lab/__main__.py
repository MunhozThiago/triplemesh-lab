from __future__ import annotations

import sys

from .preflight import format_preflight


def main() -> int:
    if sys.argv[1:] != ["preflight"]:
        print("usage: python -m triplemesh_lab preflight")
        return 2
    print(format_preflight())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
