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
run_algorithm --algorithm <dijkstra-heap|dijkstra-array|bellman-ford> --input <file> [--source <vertex>]
```

`--source` defaults to vertex 0.

## Tests

```bash
cd backend && pytest
```

## Deployment

Pushed to Vercel as one project using Vercel Services: `/api/*` goes to the Flask app in `backend/`,
everything else to the built React app in `frontend/`.

## Secrets

Never commit keys or tokens. Put them in a `.env` file (ignored by git); share variable names via
`.env.example`.

## Data credits

Campus map data © OpenStreetMap contributors, available under the Open Database License.
