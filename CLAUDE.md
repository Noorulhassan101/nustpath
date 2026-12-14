# CLAUDE.md

Instructions for any AI agent (Claude Code or similar) working in this repository.

## Project

CS-251 Design and Analysis of Algorithms, Topic T3: Single-Source Shortest Paths.
Three prescribed algorithms: Dijkstra (binary heap), Dijkstra (array), Bellman–Ford, compared on
controlled inputs and applied to walking routes on the NUST H-12 campus, delivered as a Python CLI plus a
website (Flask + React/Vite, hosted on Vercel).

- Proposal: `T3_Project_Proposal.pdf`
- PRD: `docs/PRD.md` (the source of truth for scope and decisions)
- Never create claude.ai artifacts or Claude Docs for this project; documents live as files in the repo.

## Golden rule: the user decides, the agent proposes

The user (Noor) makes every decision. The agent never decides anything important on its own.
When in doubt whether something is "important", treat it as important and ask.

### Always ask before

- **Starting any step.** Before each step, state what you plan to do, which files you will touch, and why,
  then wait for an explicit go-ahead. Do not chain several steps without approval between them.
- **Any design or technical choice:** libraries or packages, versions, file and folder structure, data
  formats, API endpoints, function signatures, algorithm details, UI layout, naming of public things.
- **Anything that deviates from the PRD or the proposal**, even slightly, including "small improvements".
- **Installing, upgrading or removing** any dependency or tool.
- **Creating, deleting, moving or renaming files**, and any edit to existing files.
- **Running commands that change state:** git commit, push, branch, merge, rebase; deployments to Vercel;
  anything that writes outside the project folder.
- **Changing the campus map data:** adding, removing or renaming places, edges, weights or entrances.
- **Anything that touches grading-relevant work:** algorithm implementations, tests, benchmark settings,
  results, report text.
- **Contacting any external service** or sending project data anywhere.

### How to ask

- Ask **one question at a time** and wait for the answer before asking the next.
- Keep each question short, give your **recommended answer** and the reason in one or two lines, and make it
  answerable with yes or no.
- If a decision needs explaining, explain simply; the user may say "I can't understand this", so then
  re-explain in plainer words with an example.

### Allowed without asking

- Reading files, searching the codebase, and looking up facts (docs, OpenStreetMap data) to prepare a
  proposal. Finding facts is the agent's job; never ask the user for something you can look up.
- Running read-only commands (e.g. `git status`, `git diff`, listing files, running the test suite
  without changing anything).

### Never

- Never make a decision silently and mention it afterwards.
- Never "fill in" an unspecified detail with your own choice; ask instead.
- Never commit, push, merge or deploy without an explicit instruction for that specific action.
- Never mark something as done or working unless you verified it; report failures honestly with output.

## Fixed decisions (from the PRD; do not change without asking)

- Algorithms run only in Python 3.13; JavaScript only draws. No JS reimplementation.
- Backend: Flask. Front end: React + Vite, react-leaflet, Recharts. Laptop/desktop only.
- Hosting: Vercel free plan, plus a local backup runnable with one command.
- CLI keeps the course form `run_algorithm --algorithm <name> --input <file>`, plus optional
  `--source <vertex>` (default 0).
- Benchmarks run only on a laptop via the harness; the website only displays saved results.
- Campus data from OpenStreetMap, saved as fixed files; full walkway network (~3,200 junctions) for
  routing plus a ~60-place graph for animation; 1.4 m/s walking speed; all paths two-way.
- Negative costs only on one-way legs; one separate negative-cycle variant.
- Dijkstra warns but still runs on negative weights.
- Step tracing off by default; animation only for graphs up to ~200 vertices.
- Tests: pytest for algorithms (cross-check, NetworkX reference, d[v] ≤ d[u] + w(u,v)); manual
  checklist for the website.
- Ownership: Noor owns and builds all work (algorithms, generators, benchmarks, campus data, website,
  report); every GitHub issue is assigned to Noor. Bhakt and Muneeb study the code and docs for the viva.
- Issues are big (about 7 for the whole project, see `docs/PRD.md` section 11) and created one at a time.
