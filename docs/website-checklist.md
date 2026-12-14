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
- [ ] Farthest place: NUST Creative Learning School, about 23 minutes
- [ ] Hovering a place shows its walking time
- [ ] Clicking another place on the map, then Show all destinations: colours change to the new start

## F3 Run all three

- [ ] From SEECS UG Block, To NUST Central Library, Run all three: "✓ All three found the same distance to every vertex."
- [ ] The table shows the same minutes to the Library in all three columns
- [ ] Counts shown: relaxations for all three; heap pushes/pops for the heap; array scans for the array; rounds for
      Bellman–Ford
- [ ] The note says the times are a single run, not a benchmark

## Errors and edge cases

- [ ] Reloading the page keeps working (no blank page)
- [ ] With the API unreachable (stop the local server, reload): "Could not load the campus map" message

## Both places

- [ ] Hosted site checked
- [ ] Local backup checked (map tiles need internet; routes still work without it)
