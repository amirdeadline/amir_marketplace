"""Allow ``python tools/amp <command>`` from any working directory."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from amp.cli import main  # noqa: E402

raise SystemExit(main())
