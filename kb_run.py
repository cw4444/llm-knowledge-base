"""
Fallback runner — use this if `pip install .` isn't available yet.

    python kb_run.py init
    python kb_run.py key
    python kb_run.py add https://...
    python kb_run.py compile
    python kb_run.py ask "your question"

For a proper `kb` command available anywhere, install the package:
    pip install -r requirements.txt
    pip install .
"""
import sys
from pathlib import Path

# Make sure the local kb/ package is importable even without pip install
sys.path.insert(0, str(Path(__file__).parent))

from kb.cli import app

if __name__ == "__main__":
    app()
