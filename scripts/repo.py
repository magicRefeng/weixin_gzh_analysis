#!/usr/bin/env python3
"""技术公众号文章归档与专题学习库 CLI。

用法：
    python scripts/repo.py validate
    python scripts/repo.py rebuild
    python scripts/repo.py ingest inbox/<account>/<file>.md [--analysis ...] [--cleanup]
    python scripts/repo.py add-account --slug ... --name ... --focus ...
    python scripts/repo.py topics
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from wxrepo.cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
