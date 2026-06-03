"""Allow ``python -m mantis_cli`` to behave like the ``mantis`` command."""

import sys

from .cli import run

if __name__ == "__main__":
    sys.exit(run())
