"""Local backup: run the whole site (website + API) with one command.

    python backend/run_local.py           # builds the frontend if it isn't built yet, then serves
    python backend/run_local.py --build   # always rebuild the frontend first

Then open http://127.0.0.1:5000
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BACKEND_DIR.parent / "frontend"
sys.path.insert(0, str(BACKEND_DIR))


def build_frontend() -> None:
    npm = shutil.which("npm")
    if npm is None:
        sys.exit("npm not found. Install Node.js to build the frontend.")
    if not (FRONTEND_DIR / "node_modules").exists():
        subprocess.run([npm, "install"], cwd=FRONTEND_DIR, check=True)
    subprocess.run([npm, "run", "build"], cwd=FRONTEND_DIR, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run nustpath locally.")
    parser.add_argument("--build", action="store_true", help="rebuild the frontend before starting")
    parser.add_argument("--port", type=int, default=5000)
    args = parser.parse_args()

    if args.build or not (FRONTEND_DIR / "dist" / "index.html").exists():
        build_frontend()

    from api.index import app

    print(f"nustpath running at http://127.0.0.1:{args.port}")
    app.run(host="127.0.0.1", port=args.port)


if __name__ == "__main__":
    main()
