# Website checklist

Run through this by hand before every demo, on both the hosted site (https://nustpath.vercel.app) and the
local backup (`python backend/run_local.py`, then http://127.0.0.1:5000). Tick each box; note anything wrong.

Last full run: 15 December 2026, preview of the website-core branch (Noor): F1–F3 good.

## Loading

- [ ] The page loads and shows the campus map with OpenStreetMap tiles
- [ ] "© OpenStreetMap contributors" appears in the map corner and the sidebar footer
- [ ] Grey walkways and coloured place dots are drawn; hand-added paths are dashed
- [ ] Hovering a place shows its name and category

## F1 Route finder

- [ ] From = SEECS UG Block (preselected), To = Gate 1 (Main Gate), Find route: red route along walkways,
      about 16 minutes and 1,370 m
- [ ] Places passed are listed (or "none on the way")
- [ ] The algorithm, single-run time and operation counts are shown under the result
- [ ] Same route with each of the three algorithms: identical minutes
- [ ] Clicking a place on the map sets From; clicking another sets To; a third click starts again
- [ ] Typing part of a name in a box suggests matching places
- [ ] Find route with an empty To box: message "Choose both a start and a destination."
- [ ] From and To the same place: 0.0 min, 0 m

## F2 All destinations from one place

- [ ] From SEECS UG Block, Show all destinations: places coloured green (near) to red (far), blue shortest-path tree
- [ ] Farthest place: NUST Creative Learning School, about 21 minutes
- [ ] Hovering a place shows its walking time
- [ ] Clicking another place on the map, then Show all destinations: colours change to the new start

## F3 Run all three

- [ ] From SEECS UG Block, To NUST Central Library, Run all three: "✓ All three found the same distance to every vertex."
- [ ] The table shows the same minutes to the Library in all three columns
- [ ] Counts shown: relaxations for all three; heap pushes/pops for the heap; array scans for the array; rounds for
      Bellman–Ford
- [ ] The note says the times are a single run, not a benchmark

## F4 Negative weights

- [ ] Delivery map: 5 purple arrows (paid delivery legs); hovering one shows its negative cost
- [ ] Zainab Hostel → Ghazali Hostel 2 (preselected), Run: red warning banner; Dijkstra 17.69 min (red), Bellman–Ford
      15.89 min (green); "Dijkstra is wrong by 1.80 min"; green route and dashed orange route on the map
- [ ] SEECS UG Block → Gate 1: "Here Dijkstra happens to be right…"
- [ ] Negative-cycle map, Run Bellman–Ford from Concordia 2: "Negative cycle detected", loop C2 → SEECS highlighted in
      red, cost −2.52 min per lap

## F5 Animate

- [ ] Load animation (Dijkstra heap, from SEECS UG Block): the 61-place graph is drawn; walkways fade
- [ ] Play: one place settled per step (red, then dark blue); reached places yellow; improved edges flash orange;
      blue tree grows; the sentence under the controls explains each step
- [ ] Pause, step back, step forward, jump to start/end, scrub bar and speed slider all work
- [ ] Bellman–Ford: one round per step; the last round says nothing changed (early stop)
- [ ] Choosing another Start (list or clicking a place) and loading again starts from there

## F6 Your graph

- [ ] Upload `backend/data/samples/small.txt`: drawn with 5 numbered vertices, arrows and weights
- [ ] Run (Dijkstra heap, start 0): distances 0, 3, 1, 4, 6 in the table and on the drawing; blue tree
- [ ] Upload `dijkstra_fails.txt`, run Dijkstra: warning banner; vertex 3 shows 3. Bellman–Ford: −3
- [ ] Upload `negative_cycle.txt`, run Bellman–Ford: "Negative cycle detected", cycle drawn in red
- [ ] Animate on a small graph: the player works on the drawing
- [ ] Generate each family (20 vertices, seed 1): drawn; Download gives a file that uploads again
- [ ] Generate sparse with 500 vertices: "more than 300 … can be drawn", Animate disabled, table of results
- [ ] Upload a broken file (e.g. an edge to a vertex that does not exist): clear error with the line number

## F7 Benchmarks

- [ ] The Benchmarks tab shows a chart instead of the map; the sidebar lists 5 findings and how it was measured
- [ ] Each of the 6 charts in the list draws its lines (adverse order has 5 points, the others 6–8)
- [ ] Hovering a point shows exact values; Basic operations switches between sparse and dense

## F8 Theory

- [ ] Theory tab, each of the 3 algorithms: full write-up (idea, pseudocode, correctness, complexity tables), not "Missing"
- [ ] Sidebar: time and space bounds, when to use it and when not to
- [ ] "Animate … on the campus" opens the Animate tab with that algorithm selected; "Benchmark results" opens Benchmarks;
      Bellman–Ford also links to the Negative weights demo

## Errors and edge cases

- [ ] Reloading the page keeps working (no blank page)
- [ ] With the API unreachable (stop the local server, reload): "Could not load the campus map" message

## Both places

- [ ] Hosted site checked
- [ ] Local backup checked (map tiles need internet; routes still work without it)
