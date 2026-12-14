"""Flask API. Vercel runs this file as a Python service; locally it also serves the built React app.

Endpoints (JSON):
    /api/health
    /api/campus                                         places, walkways, default source, algorithms
    /api/route?from=<place id>&to=<place id>&algorithm=<name>
    /api/destinations?source=<place id>&algorithm=<name>
    /api/compare?source=<place id>[&to=<place id>]
    /api/negative                                       delivery legs, cycle leg, demo defaults
    /api/negative/route?from=<place id>&to=<place id>   Dijkstra vs Bellman-Ford on the delivery map
    /api/negative/cycle?source=<place id>               Bellman-Ford on the negative-cycle map
    /api/animation?algorithm=<name>[&source=<small-graph vertex>]   small graph + step trace
    GET  /api/benchmarks       saved benchmark results (environment + rows)
    POST /api/graph/load       {text}                       size, layout, edges of any graph
    GET  /api/graph/generate?family=&vertices=&density=&seed=  generated graph text + layout
    POST /api/graph/run        {text, algorithm, source}    distances, routes, counts, warning/cycle
    POST /api/graph/animation  {text, algorithm, source}    step trace (graphs up to 200 vertices)
Errors: HTTP 400 with {"error": "..."}.
"""

import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:  # lets `import core` work on Vercel, where the package isn't installed
    sys.path.insert(0, str(BACKEND_DIR))

from flask import Flask, jsonify, request, send_from_directory  # noqa: E402

from api import campus_service as svc  # noqa: E402
from api import graph_service as graphs  # noqa: E402

FRONTEND_DIST = BACKEND_DIR.parent / "frontend" / "dist"
DEFAULT_ALGORITHM = "dijkstra-heap"

app = Flask(__name__, static_folder=None)
app.json.sort_keys = False
app.config["MAX_CONTENT_LENGTH"] = 2 * graphs.MAX_TEXT_BYTES  # uploaded graph text arrives as JSON


@app.errorhandler(svc.ApiError)
def api_error(exc: svc.ApiError):
    return jsonify(error=str(exc)), 400


@app.get("/api/health")
def health():
    return jsonify(status="ok", service="nustpath-api")


@app.get("/api/campus")
def campus():
    return jsonify(svc.campus_data())


@app.get("/api/route")
def route():
    args = request.args
    return jsonify(svc.route(args.get("from"), args.get("to"), args.get("algorithm", DEFAULT_ALGORITHM)))


@app.get("/api/destinations")
def destinations():
    args = request.args
    return jsonify(svc.all_destinations(args.get("source"), args.get("algorithm", DEFAULT_ALGORITHM)))


@app.get("/api/compare")
def compare():
    return jsonify(svc.compare(request.args.get("source"), request.args.get("to")))


@app.get("/api/negative")
def negative():
    return jsonify(svc.negative_data())


@app.get("/api/negative/route")
def negative_route():
    return jsonify(svc.negative_route(request.args.get("from"), request.args.get("to")))


@app.get("/api/negative/cycle")
def negative_cycle():
    return jsonify(svc.negative_cycle(request.args.get("source")))


@app.get("/api/animation")
def animation():
    args = request.args
    return jsonify(svc.animation(args.get("algorithm", DEFAULT_ALGORITHM), args.get("source")))


def _json_body() -> dict:
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        raise svc.ApiError("send a JSON body")
    return body


@app.get("/api/benchmarks")
def benchmarks():
    return jsonify(svc.benchmark_results())


@app.post("/api/graph/load")
def graph_load():
    text = _json_body().get("text")
    return jsonify(graphs.describe(graphs.load(text)))


@app.get("/api/graph/generate")
def graph_generate():
    a = request.args
    return jsonify(graphs.generate(a.get("family", ""), a.get("vertices"), a.get("density"), a.get("seed")))


@app.post("/api/graph/run")
def graph_run():
    b = _json_body()
    return jsonify(graphs.run(b.get("text"), b.get("algorithm", DEFAULT_ALGORITHM), b.get("source")))


@app.post("/api/graph/animation")
def graph_animation():
    b = _json_body()
    return jsonify(graphs.animation(b.get("text"), b.get("algorithm", DEFAULT_ALGORITHM), b.get("source")))


@app.errorhandler(413)
def too_large(_):
    return jsonify(error="the upload is too large"), 413


@app.route("/api/<path:unknown>", methods=["GET", "POST"])
def api_not_found(unknown: str):
    return jsonify(error=f"no such endpoint: /api/{unknown}"), 404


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
