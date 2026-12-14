# nustpath

Shortest walking routes across the NUST H-12 campus, and a comparison of three single-source
shortest-path algorithms: **Dijkstra (binary heap)**, **Dijkstra (array)** and **Bellman–Ford**.

CS-251 Design and Analysis of Algorithms, Topic T3 · BSCS-13ABC, Fall 2026

## Project layout

```
backend/
  core/         the three algorithms, graph reader, validators
  cli/          run_algorithm command
  api/          Flask API (index.py)
  benchmarks/   timing harness and saved results
  data/         campus and test graphs
  tests/        pytest suite
  run_local.py  run the whole site locally
frontend/       React + Vite website
vercel.json     Vercel deployment (Services: frontend + backend)
```

## Setup (once)

Requirements: Python 3.13, Node.js 22+.

```bash
# Python: virtual environment + project install
py -3.13 -m venv backend/.venv              # macOS/Linux: python3.13 -m venv backend/.venv
backend/.venv/Scripts/activate              # macOS/Linux: source backend/.venv/bin/activate
pip install -e "backend[dev]"

# Frontend
cd frontend && npm install && cd ..
```

## Run the website locally (one command)

```bash
python backend/run_local.py           # builds the frontend if needed, then serves everything
python backend/run_local.py --build   # force a fresh frontend build
```

Open http://127.0.0.1:5000

For frontend development with hot reload, run Flask and Vite separately:

```bash
python backend/run_local.py           # API on port 5000
cd frontend && npm run dev            # site on http://localhost:5173, /api is proxied to Flask
```

## Command line

```bash
run_algorithm --algorithm <dijkstra-heap|dijkstra-array|bellman-ford> --input <file> [--source <vertex>] [--all]
```

`--source` defaults to vertex 0. Prints the algorithm, input size, time, operation counts and, for graphs up
to 20 vertices (or with `--all`), every vertex's distance and route. Dijkstra warns on negative weights;
Bellman–Ford reports a reachable negative cycle instead of distances.

## Graph file format

```
# Lines starting with # are comments; blank lines are ignored
5 7          <- number of vertices, number of edges
0 1 4.5      <- one directed edge per line: from  to  weight
0 2 1
1 3 -2
...
```

- Vertices are numbered `0` to `n-1`.
- Edges are directed: write a two-way path as two lines (`0 1 3` and `1 0 3`).
- Weights are whole or decimal numbers and may be negative; `inf` and `nan` are rejected.
- Self-loops and duplicate edges are allowed.
- Malformed files are rejected with the line number, e.g. `line 4: vertex 9 is out of range`.

Examples: `backend/data/samples/`.

## Generate graphs and run the benchmarks

```bash
cd backend
python -m benchmarks.generate --family sparse --vertices 500 --seed 1 --output sparse_500.txt
#   families: sparse, dense (--density 0.5), negative_edges, negative_cycle, adverse

python -m benchmarks.run          # full experiment plan, ~20-40 min; laptop only
python -m benchmarks.run --quick  # tiny plan, a few seconds
python -m benchmarks.plots        # figures from results.json
```

Results: `backend/benchmarks/results/results.csv`, `results.json` (with machine, versions, seeds) and
`plots/`. Summary and analysis: `docs/benchmarks.md`.

## Campus map data

```bash
cd backend
python -m campus.fetch_osm   # only to refresh the raw OpenStreetMap snapshot (normally never)
python -m campus.build       # graph files in data/campus/ from the saved snapshot
python -m campus.analysis    # farthest places from SEECS, busiest walkways, figure
run_algorithm --algorithm dijkstra-heap --input data/campus/campus_full.txt
```

Editable inputs: `campus/curation.py` (places), `campus/manual_paths.py` (hand-added links),
`campus/entrances.py` (entrances), `campus/variants.py` (delivery legs). Write-up: `docs/campus.md`.
Map data © OpenStreetMap contributors (ODbL).

## Tests

```bash
cd backend && pytest
```

## Checks (run before pushing; CI runs the same on every pull request)

```bash
cd backend
ruff check .            # lint: likely bugs and style
ruff format .           # auto-format (CI runs `ruff format --check .`)
pip-audit --skip-editable
cd ../frontend
npm run lint && npm audit --audit-level=high
```

CI also runs a gitleaks secret scan and fails if a key or token is committed.

## Deployment

Pushed to Vercel as one project using Vercel Services: `/api/*` goes to the Flask app in `backend/`,
everything else to the built React app in `frontend/`.

## Secrets

Never commit keys or tokens. Put them in a `.env` file (ignored by git); share variable names via
`.env.example`.

## Licence

nustpath's code is under the [MIT License](LICENSE). Map data © OpenStreetMap contributors, under the Open
Database License (ODbL); the campus graph files are derived from it and stay under the ODbL. Libraries and fonts
keep their own licences: see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
