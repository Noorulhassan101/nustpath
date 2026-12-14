"""Flask API. Vercel runs this file as a Python function; locally it also serves the built React app."""

import sys
from pathlib import Path

from flask import Flask, jsonify, send_from_directory

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:  # lets `import core` work on Vercel, where the package isn't installed
    sys.path.insert(0, str(BACKEND_DIR))

FRONTEND_DIST = BACKEND_DIR.parent / "frontend" / "dist"

app = Flask(__name__, static_folder=None)


@app.get("/api/health")
def health():
    return jsonify(status="ok", service="nustpath-api")


# Local mode only: serve the built React app (on Vercel, static files are served by Vercel itself).
@app.get("/", defaults={"path": ""})
@app.get("/<path:path>")
def frontend(path: str):
    if not FRONTEND_DIST.exists():
        return ("Frontend not built. Run `npm run build` in frontend/.", 404)
    target = FRONTEND_DIST / path
    if path and target.is_file():
        return send_from_directory(FRONTEND_DIST, path)
    return send_from_directory(FRONTEND_DIST, "index.html")
