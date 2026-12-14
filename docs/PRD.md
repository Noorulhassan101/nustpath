# PRD: nustpath — Campus Route Planner Website (DAA T3)

As of 14 December 2026 · Owner: Muhammad Noor-ul-Hassan

## 1. Overview

We are building **nustpath**, a website that finds the shortest walking routes across the NUST H-12 campus and
shows how Dijkstra (binary heap), Dijkstra (array) and Bellman–Ford solve the same problem differently. It is a
demo and teaching tool for our CS-251 graders and viva, built on the same Python code as the required
command-line program.

**Goals**

- Answer the project's central question live: which shortest-path algorithm suits which input, and why.
- Show all three algorithms working on a real map of the whole H-12 campus.
- Show Dijkstra failing on negative costs and Bellman–Ford detecting a negative cycle.
- Keep everything graded (algorithms, tests, benchmarks) in one Python implementation.

**Success criteria**

- All three algorithms return identical distances on every non-negative graph, including the campus map.
- A grader can open the hosted link, find a route between any two campus places, and compare the three
  algorithms in under a minute.
- The negative-weight demo and negative-cycle highlight work on demand during the viva.
- The command-line program still runs in the course's standard form.

## 2. Background

The project solves the single-source shortest paths problem: given a weighted directed graph and a source
vertex, find the cheapest path from the source to every other vertex. Our group was allocated Topic T3, with
three prescribed algorithms.

| Algorithm | Data structure | Worst-case time | Handles negative weights |
| --- | --- | --- | --- |
| Dijkstra, binary heap | Adjacency list + `heapq`, lazy deletion | O((V + E) log V) | No |
| Dijkstra, array | Distance array, full scan per step | O(V²) | No |
| Bellman–Ford | Edge list, up to V − 1 rounds, early stop, extra round for cycle detection | O(V·E) | Yes, and detects negative cycles |

The submitted proposal (Week 11) promises a Python 3.13 command-line program, a pytest suite, reproducible
benchmarks and a campus route-planning case study. The website is an **extension on top of that proposal**,
not a replacement: everything promised there is still delivered. Noor will tell the instructor, Adnan Rashid,
about the extension by the end of Week 12.

## 3. Users and use cases

The primary user is the grader or viva examiner; the secondary user is our own team. The site is not designed
as a navigation app for NUST students, though anyone can open it.

| User | What they want to do |
| --- | --- |
| Grader / examiner | Find a campus route, compare the three algorithms, see why each behaves as it does, test them on their own graph |
| Grader / examiner | Watch Dijkstra fail on negative costs and Bellman–Ford detect a negative cycle |
| Grader / examiner | Read benchmark results and theory without opening the report |
| Team member | Demonstrate the project in the presentation and revise for the individual viva |

## 4. Scope

**In scope**

- The three algorithms in Python, the command-line program, the pytest suite and the offline benchmark harness
  from the proposal.
- A hosted website with a route finder, an all-destinations view, a three-way comparison panel, step-by-step
  animations, a negative-weight demo, graph upload and generation, benchmark charts and theory pages.
- A campus graph of the whole NUST H-12 campus built from OpenStreetMap, plus a small 60-place graph, a
  delivery-cost variant and a negative-cycle variant.

**Stretch goals**

- Drag-and-drop graph editor.

**Out of scope**

- Mobile layout; the site targets laptop and desktop browsers.
- Running benchmarks from the website.
- JavaScript implementations of the algorithms.
- Live OpenStreetMap downloads at runtime.
- Automated browser tests.
- User accounts, saved routes, turn-by-turn navigation or live location.

## 5. Functional requirements

Eight website features; F1–F4 are core and are never dropped (see section 12).

| ID | Feature | Requirements | Priority |
| --- | --- | --- | --- |
| F1 | Route finder | Pick start and destination from a searchable list or by clicking the map. Draw the route along real paths. Show total minutes, distance in metres, places passed and the algorithm used. | Core |
| F2 | All destinations from one place | Pick a source (default SEECS). Colour every place by walking time, green near to red far, and draw the shortest-path tree. | Core |
| F3 | Run all three | Run the three algorithms on the same graph. Show whether distances match, operation counts (relaxations, heap pushes, heap pops) and single-run time labelled "single run, not a benchmark". | Core |
| F4 | Negative-weight demo | Load the delivery-cost map; show Dijkstra's wrong result under a warning banner beside Bellman–Ford's correct one. A switch loads the negative-cycle map, where Bellman–Ford reports the cycle and the loop is highlighted on the map. | Core |
| F5 | Step-by-step animation | Play, pause, step and speed controls on the 60-place graph. Dijkstra animates one vertex settled at a time; Bellman–Ford animates one round at a time. Graphs over about 200 vertices show the final result only, with a message. | High |
| F6 | Other graphs | Upload a graph file in the standard format. Generate a random sparse or dense graph from size, density and seed. Show these as a network drawing, not on the campus map. | High |
| F7 | Benchmark results | Interactive Recharts charts read from the harness's saved result files: hover for exact values, switch between sparse and dense families. | Medium |
| F8 | Theory pages | One page per algorithm: plain-words explanation, pseudocode, correctness sketch, time and space complexity with justification, when to use it. | Medium |

**Behaviour on negative weights.** When Dijkstra is chosen on a graph with any negative edge, the website and
the command line both run it and show the warning "This map has negative costs. Dijkstra's results can't be
trusted." They never refuse to run.

**Map attribution.** Every map view credits OpenStreetMap contributors, as its licence requires.

## 6. Campus map data

The campus graph is built once from OpenStreetMap and saved in the repository as fixed files; nothing is
downloaded at runtime. A coverage check on 13 December 2026 found the campus boundary (OSM way 407719491),
194 named features, 240 buildings and about 65 km of walkable ways, of which 412 of 418 form one connected
network.

**Graphs to produce**

| Graph | Vertices | Edges | Used for |
| --- | --- | --- | --- |
| Full walkway network | ~3,200 path junctions | Path segments, both directions | F1, F2, F3; a real-world sparse graph in the analysis |
| Small place graph | ~60 named places | Walking time between neighbouring places, computed from the full network | F5 animations, hand-checked routes, report tables |
| Delivery-cost variant | Same as full network | ~5 one-way legs carry a negative cost | F4, Bellman–Ford tests |
| Negative-cycle variant | Same as full network | One deliberate loop whose total cost is below zero | F4 cycle detection |

**Data rules**

1. Clean the 194 raw features to about 80–100 destinations covering the whole campus, from SMME in the south to
   SCME and the Medical Center in the north. Merge duplicates, drop junk names (p1–P8, "Grass", "Footpath"),
   fix wrong tags, and give each place a name and category: school, hostel, café, gate, sports, office.
2. Attach each place to its nearest junction. Add real entrance points by hand for 10–15 key places: the SEECS
   blocks, the central library, the main gates, and the most-used messes and hostels.
3. Edge weight = length in metres ÷ (1.4 m/s × 60), in minutes rounded to 2 decimals.
4. Every walkway is two directed edges. The 11 one-way tags in OSM apply to vehicles and are ignored for
   walking; the report states this change from the proposal.
5. Negative costs go only on single directed edges, never on both directions of a path. A negative two-way
   path forms a negative cycle by itself.
6. Files: the graph in the standard input format (see README) plus a nodes file of id, name, category,
   latitude and longitude.

**Verification.** Check at least 3 routes and about 10 place locations against Google Maps satellite view and
its distance tool; walking a route is optional. Fix errors in the saved copy.

## 7. Technical architecture

The website is a thin layer over one Python package: React draws, Flask calls the core, and nothing graded
lives in JavaScript.

```
              React + Vite front end (browser)
                         │  JSON over HTTP
                         ▼
 Saved data files ◄── Flask API (Vercel / local backup)
  (campus graphs,        │  calls
   benchmark results)    ▼
        ▲         Python core package ◄── Command line (run_algorithm)
        │         (algorithms, reader,  ◄── pytest suite
        │          validators, counters)
        └──────── Benchmark harness (laptop only) ──► runs and times the core
```

The CLI, the tests, the benchmark harness and the Flask API all call the same core, so the website shows
exactly the code that is tested and timed.

| Layer | Technology |
| --- | --- |
| Front end | React with Vite; react-leaflet with OpenStreetMap tiles; Recharts for charts |
| Backend | Flask, deployed on Vercel as a Python service; in local mode Flask also serves the built React files |
| Core | Python 3.13: `heapq`, `random`, `tracemalloc`, `perf_counter` |
| Testing | pytest; NetworkX as a reference only; GitHub Actions CI on every pull request and push to `main` |
| Hosting | One Vercel project using Vercel Services (Beta): `/api/*` to the Flask backend, everything else to the React front end; auto-deploy from GitHub `main`; local backup with one command |

## 8. Algorithm core and command line

One Python package holds the algorithms; the command line, the Flask API, the tests and the benchmark harness
all call it.

**Every algorithm returns**

- distance and predecessor for each vertex, with unreachable vertices at infinity;
- or, for Bellman–Ford, a negative-cycle report including the vertices of the cycle so the site can highlight
  it;
- operation counts: relaxations, plus heap pushes and pops for the heap version;
- an optional step trace for animation.

**Tracing.** Step recording is off by default and switched on only when the website requests an animation, so
benchmarks always run untraced. Traces are produced only for graphs up to about 200 vertices.

**Command line.** The course's standard form stays unchanged: `run_algorithm --algorithm <name> --input
<file>`, with names `dijkstra-heap`, `dijkstra-array`, `bellman-ford`. A new optional `--source <vertex>` sets
the start vertex and defaults to 0. Output: algorithm used, input size, result summary and execution time,
plus the negative-weight warning when it applies.

**Benchmarks.** The harness runs only on a team laptop: graphs of 100 to about 5,000 vertices, 10 runs per
configuration, median time with `perf_counter`, garbage collector paused, `tracemalloc` for memory. It writes
result files that the website's benchmark page reads; matplotlib produces the report's figures from the same
files.

## 9. Non-functional requirements

| Area | Requirement |
| --- | --- |
| Hosting | Front end and Flask API on Vercel's free plan, one public link (https://nustpath.vercel.app); redeploys automatically when `main` changes |
| Local backup | The whole site runs on a laptop with one command (`python backend/run_local.py`) |
| Response time | Vercel's free plan allows each request up to 300 seconds; heavy Bellman–Ford runs on the full campus graph are capped on the hosted site if they approach it |
| Reproducibility | Campus graphs are fixed files in the repo; random graphs come from a stated seed |
| Devices | Laptop and desktop browsers only; no mobile layout |
| Licensing | OpenStreetMap data and tiles credited on every map view |
| Accuracy | Website results come from the same Python code that the tests and benchmarks use |

## 10. Testing and validation

The algorithms are tested automatically with pytest, run by GitHub Actions on every pull request; the website
is tested by hand from a written checklist before each demo. There are no automated browser tests.

**Automated (pytest)**

- Hand-solved graphs of 5–8 vertices: ties, unreachable vertices, zero-weight edges, a single vertex, negative
  edges, negative cycles.
- All three algorithms agree on every non-negative graph, including both campus graphs.
- Results match NetworkX, used only as a reference.
- Every returned path is re-walked and its length re-added; every edge satisfies d[v] ≤ d[u] + w(u, v).
- Bellman–Ford reports the cycle on the negative-cycle variant; Dijkstra raises the warning on the
  delivery-cost variant.

**Manual website checklist (examples)**

- [ ] Route SEECS to Central Library draws along real paths with a sensible time
- [ ] All-destinations view from SEECS colours every place and draws the tree
- [ ] Run all three shows matching distances on the campus graph
- [ ] Delivery-cost map shows Dijkstra's warning and a different result from Bellman–Ford
- [ ] Negative-cycle map highlights the loop
- [ ] Animation plays, pauses and steps on the 60-place graph; a large graph shows the size message
- [ ] Uploaded and generated graphs run and display
- [ ] Hosted link and local backup both work

**Campus checks.** 3 routes and about 10 places against Google Maps satellite view, as in section 6.

## 11. Team, ownership and milestones

Noor builds all of the work: the three algorithms, generators, benchmarks, campus data, website and report.
Every GitHub issue is assigned to Noor. This replaces the per-member split in the proposal.

| Member | Role |
| --- | --- |
| Muhammad Noor-ul-Hassan | Builds everything; coordinates; assembles the final report and submission |
| Muhammad Bhakt Nasar | Studies the code and `docs/algorithms/` notes (especially Dijkstra with a heap) for the viva |
| Muhammad Muneeb ur Rehman | Studies the code and `docs/algorithms/` notes (especially Bellman–Ford) for the viva |

The proposal says each member explains their own algorithm's pseudocode, correctness and complexity in the
individual viva, so the write-ups in `docs/algorithms/` are written to be studied by all three members.

**Issues.** The remaining work is grouped into 7 big issues, created one at a time:

1. Complete the algorithms and CLI
2. Generators and benchmarks (including the heap-vs-array crossover analysis and the Bellman–Ford cap)
3. Campus map data (including the farthest-places and busiest-walkways analysis, and three-way agreement)
4. Website core: Flask API, route finder (F1), all destinations (F2), run all three (F3), OSM credit,
   Bellman–Ford cap on the hosted site
5. Website demos: negative-weight demo (F4), animation (F5), upload and generator (F6)
6. Website extras: benchmark charts (F7), theory pages (F8); optional editor and tile caching
7. Wrap-up: report (environment, seeds, one-way note), presentation, manual checklist, viva prep

**Process.** A private GitHub repository (`nustpath`); one branch per feature; merges through pull requests
only when CI is green.

**Milestones.** There is no fixed week-by-week website schedule; the team will start and adjust. The fixed
dates are the course milestones: final package in Week 15, presentation, demonstration and individual viva in
Weeks 16–17.

## 12. Prioritisation and cut order

If time runs short, features are dropped in this order, first to last:

1. Drag-and-drop graph editor (stretch goal)
2. Interactive benchmark charts, replaced by the report's matplotlib images
3. Bellman–Ford animation; the Dijkstra animations stay
4. Theory pages; the content remains in the report

Never dropped: the route finder (F1), all destinations from one place (F2), run all three (F3), the
negative-weight demo (F4) and the command-line program.

## 13. Risks and mitigations

| Risk | Impact | Mitigation |
| --- | --- | --- |
| One person builds the whole website alongside the harness and report | Website or report slips in Week 15 | Cut order above; core features first; pull-request reviews keep the others able to explain it |
| Bellman–Ford on the ~3,200-junction graph is slow in Python | Long waits on the hosted site | Cap heavy runs on the hosted site; use the small graph for Bellman–Ford demos; local backup has no limit |
| Vercel Services is a Beta feature | Deployment breaks or changes | Fall back to two Vercel projects (frontend and backend) with CORS; local backup always available |
| Map tiles load from the internet | Local backup shows routes on a blank background without Wi-Fi | Accept, or cache tiles for the campus area before demo day |
| OpenStreetMap errors (missing or wrong paths, wrong tags) | Implausible routes questioned in the viva | Cleaning pass, hand-added entrances, satellite checks of 3 routes and ~10 places |
| Instructor objects to the change from the proposal | Marks lost for scope change | Message the instructor by end of Week 12; the CLI and all proposal deliverables remain |
| Dijkstra fails silently on negative weights | Wrong answers presented as correct | Input check with a visible warning on both CLI and website; failure shown deliberately in F4 |
| Noisy Python timings | Unreliable benchmark conclusions | Laptop-only harness, warm-up runs, GC paused, medians of 10, operation counts |
| Vercel or the internet fails on demo day | No demo | Local backup runs with one command |
| Private repo on GitHub's free plan can't require passing CI before merge | A broken change reaches `main` | Team rule: merge only when CI is green |

## 14. Decision log

Decisions made by Noor in planning on 14 December 2026.

| # | Decision | Alternative rejected |
| --- | --- | --- |
| 1 | Website is a demo and teaching tool for graders | Navigation app for students |
| 2 | Command-line program stays, with optional `--source` | Website only |
| 3 | Instructor told about the extension by end of Week 12 | No notice |
| 4 | Algorithms run only in Python; JavaScript only draws | JavaScript reimplementation |
| 5 | Flask backend | FastAPI, Streamlit |
| 6 | React with Vite, react-leaflet, Recharts | Plain HTML/JS; Vue; React and Vue together |
| 7 | Hosted free on Vercel, with a local backup | Local only; Render |
| 8 | Benchmarks run on a laptop; website displays saved results | Live benchmarks on the site |
| 9 | Campus data from OpenStreetMap, saved as fixed files | Hand-built from Google Maps; live download |
| 10 | Full walkway network for routing plus a 60-place graph | Named places only |
| 11 | 1.4 m/s walking speed; all paths two-way | 1.2 m/s; car one-way rules |
| 12 | Hand-added entrances for 10–15 key places | Building centres only |
| 13 | Satellite-view checks of 3 routes and ~10 places | No verification; walking required |
| 14 | Negative costs only on one-way legs; one deliberate negative cycle | Negative two-way paths |
| 15 | Dijkstra warns but still runs on negative weights | Refuse to run |
| 16 | Animation limited to graphs of about 200 vertices; tracing off by default | Animate any graph |
| 17 | pytest for algorithms, manual checklist for website | Automated browser tests |
| 18 | Private GitHub repo, feature branches, pull requests | Direct commits to main |
| 19 | Noor builds the whole website; algorithm split unchanged | Website work split across the team |
| 20 | No fixed website schedule; cut order agreed | Week-by-week website plan |
| 21 | Laptop and desktop only | Mobile layout |
| 22 | Repo layout: `backend/` and `frontend/` | Flat top-level folders |
| 23 | One Vercel project via Vercel Services (Beta) | Two Vercel projects; top-level `api/` shim |
| 24 | Front end in JavaScript | TypeScript |
| 25 | Graph file format: `n m` header, `u v w` edges, 0-based, directed, negative weights allowed | Other formats |
| 26 | Graph file format and reader built by Noor | Bhakt, as in the proposal |
| 27 | GitHub Actions CI: backend tests + CLI smoke test, frontend lint + build | No CI |
| 28 | PRD kept as `docs/PRD.md` in the repo | claude.ai document |
| 29 | Shared result object (`SSSPResult`) with a negative-cycle field | Tuple; dictionary; raising an error |
| 30 | Operation counts derived after the run (cheap counts only at heap operations) | Counting inside loops (+41–44% time, skews comparisons) |
| 31 | CI also runs ruff, pip-audit, npm audit (high) and gitleaks | AI review; coverage minimum |
| 32 | Noor owns and builds all work; all issues assigned to Noor | Per-member split from the proposal |
| 33 | Remaining work grouped into 7 big issues, created one at a time | ~20 small issues |
| 34 | CLI prints a full table up to 20 vertices, else a summary; `--all` forces the table | Always print every vertex |
| 36 | Benchmark plan: 6 families; dense capped at V = 2,000; 60 s limit per run; no heap-worst-case family | Dense to 5,000 (~2.3 GB); heap-worst-case family |
| 37 | Generators: spanning tree for reachability; potentials (0–100) for negative edges; reversed path for adverse order | Forward-only (DAG) negative graphs |
| 38 | Memory from a separate tracemalloc run; results as CSV + JSON with environment | Memory measured during timed runs |
| 39 | Bellman–Ford reads the edge list in place (O(V) extra space, faster) | Copying the edge list (141 MB on dense V = 2,000) |
| 40 | Campus data fetched once from OpenStreetMap (bounding-box query) and saved as a raw snapshot | Live download; area query (servers overloaded) |
| 41 | Every OSM path point is a vertex (3,207) | Junctions only (~780) |
| 42 | Places cleaned with an allow-list in `campus/curation.py` (107 places); unlisted names dropped and printed | Drop/merge rule lists |
| 43 | 15 hand-added links for OSM gaps confirmed walkable by Noor; "no" and "not sure" left out; 12 smaller gaps not reviewed | Automatic links within 25–40 m (18,000–33,000 fake edges) |
| 44 | Hand-picked main entrances for 12 key places | Attach at outline centre only |
| 45 | Small graph: 61 places, Gabriel ("nothing in between") edges, real walking-time weights; used for animations only | k-nearest; all pairs; using it for report tables (up to 8.7 min too long) |
| 46 | Delivery variant: 5 new one-way delivery legs costing −0.5 × walking time; negative-cycle variant adds a paid return leg SEECS UG → C2 | Negative costs on existing walkway edges (create negative cycles) |
| 54 | Hand-added path P2 (C3 stairs → Sports Complex, 1 new point); with P1, SEECS → Sports Complex 20.3 → 7.3 min | |
| 49 | F4: Negative weights tab: Dijkstra (heap) vs Bellman–Ford on the delivery map, paid legs as arrows; loop highlighted on the negative-cycle map | |
| 50 | F5: Animate tab on the 61-place small graph over the campus map; shared player (play/pause/step/scrub/speed); a sentence per step; JS only replays Python's trace | |
| 51 | F6: upload or generate (benchmark generators) any graph; hosted limits 2,000 vertices / 20,000 edges; NetworkX spring layout computed in Python; drawn up to 300 vertices, animated up to 200 | Force layout in JavaScript; circle layout |
| 52 | F7: Benchmarks tab, 6 Recharts charts from the saved results.json via /api/benchmarks; findings and setup in the sidebar | Matplotlib images |
| 53 | F8: Theory tab renders docs/algorithms/*.md (react-markdown + remark-gfm), one source for report and website | Hand-written React pages |
| 48 | Hand-added path P1 (SEECS stairs → ground → Central Library, 3 new points appended after the OSM points) from Noor's satellite check | Nearest-walkway joins (barely shortened the route) |
| 47 | Case-study analysis: farthest places from SEECS UG and busiest walkways over all 11,342 place pairs | |
| 35 | Step traces from separate traced copies (`core/trace.py`), tested to match the real algorithms; change-only steps `[vertex, new_dist, new_pred]` | Trace flag inside real algorithms (+18% dense); full snapshots (431 KB vs 10 KB); every-event traces |
