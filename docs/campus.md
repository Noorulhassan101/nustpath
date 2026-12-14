# Campus case study: NUST H-12 walking routes

Built 14–15 December 2026 · Code: `backend/campus/` · Data: `backend/data/campus/` · Rebuild:
`cd backend && python -m campus.build && python -m campus.analysis`

Map data © OpenStreetMap contributors, available under the Open Database License (ODbL).

## Summary

The whole H-12 campus is a graph of **3,210 walkway points and 7,154 directed edges**, built from OpenStreetMap
plus 15 hand-added links, one hand-added path and 12 hand-picked entrances. All three algorithms return identical distances on it, and
they match NetworkX. From SEECS UG Block, the farthest place is the **NUST Creative Learning School, 21 minutes**
away. The busiest walkway is the north–south corridor **between IGIS and IAEC**, used by 2,253 of the 11,342
shortest routes between pairs of places.

## How the graph was built

| Step | Result |
| --- | --- |
| Download | One OpenStreetMap snapshot of the campus (847 map items, OSM data as of 14 Dec 2026), saved in `data/campus/raw/osm_snapshot.json`; nothing is downloaded again |
| Walkways | 418 ways tagged footway, path, service, unclassified or track with a point inside the campus boundary (OSM way 407719491) |
| Graph | Every path point is a vertex; every segment is two directed edges (walkers ignore car one-way tags); 64 points in 5 small disconnected pieces dropped |
| Weights | Segment length ÷ (1.4 m/s × 60) = walking minutes, rounded to 2 decimals |
| Places | 194 named OSM features cleaned to **107 places** (`campus/curation.py`): duplicates merged, parking, landscape and junk dropped |
| Hand-added links | **15** links OpenStreetMap is missing, plus **1** hand-added path with 3 new points (`campus/manual_paths.py`) |
| Entrances | **12** key places attached at their main entrance (`campus/entrances.py`) |

Places by category: 28 schools, 20 hostels, 20 food, 19 sports, 7 facilities, 7 gates, 4 offices, 2 landmarks.

### Gaps in OpenStreetMap and the hand-added links

OpenStreetMap misses some short connections, so the first graph forced long detours: a typical route from
SEECS was **2.03×** its straight-line distance (normal campus walking is about 1.2–1.5×). SEECS UG Block was
attached to a dead-end path, so every route from SEECS went the long way round (the Auditorium, 305 m away,
took 14 minutes).

The 20 biggest gaps (walkway points under 35 m apart but 400–1,800 m apart along mapped paths) were checked
one by one against campus knowledge and Google Maps satellite view:

| Answer | Gaps |
| --- | --- |
| Walkable, added | G1, G3, G4, G7, G8, G9, G10, G11, G12, G13, G15, G16, G17, G18, G19 |
| Not walkable or not sure, left out | G2 (behind the swimming pool), G5, G6 (Luqman Avenue roadside), G14 (Fatima hostels), G20 (east of the Medical Center) |

G3 (around the Main Office building) and G12 (around a tree island in the SEECS parking) go around an
obstacle, so their walking time is 1.3× the straight line. The 12 smaller gaps (detours under 400 m) were not
reviewed.

Main entrances were then picked on satellite view for 12 key places: the three SEECS blocks, Central Library,
NBS, Main Office, C1, C2, C3, Sports Complex, Medical Center and Gate 1. Each is attached to the walkway point
nearest its door instead of the point nearest the centre of its outline.

| | OSM only | + 15 links | + 12 entrances |
| --- | --- | --- | --- |
| Typical detour from SEECS (median, places over 150 m away) | 2.03× | 1.75× | 1.52× |

After the satellite check, Noor added **path P1**, a shortcut from the top of the SEECS stairs across the ground
to the Central Library entrance (3 new walkway points, about 304 m in total). SEECS UG → Central Library dropped
from 6.7 to **3.6 minutes**, and the typical detour from SEECS to **1.42×**. The new points are appended after the
OSM points (vertices 3,207–3,209), so existing vertex numbers did not change, and no place is attached to them.

Some routes became longer with entrances, and that was the more realistic result. SEECS UG → Central Library
went from 3.3 to 6.7 minutes because the route ran from the SEECS door (north side) to the Library's main door
(east side) instead of between the nearest points to each building's centre; path P1 (below) then gave it the
real shortcut.

### Graph files

| File | Vertices | Edges | Use |
| --- | --- | --- | --- |
| `campus_full.txt` | 3,210 | 7,154 | Route finder, all-destinations view, report tables, hand-checked routes |
| `campus_small.txt` | 61 places | 220 (110 two-way) | Step-by-step animations only |
| `campus_delivery.txt` | 3,210 | 7,159 | Bellman–Ford on negative weights (F4) |
| `campus_negative_cycle.txt` | 3,210 | 7,160 | Negative-cycle detection (F4) |

Supporting files: `campus_nodes.csv` (coordinates), `campus_places.csv` (places, attachment vertex, entrance),
`campus_manual_edges.csv`, `campus_small_places.csv`, `campus_delivery_legs.csv`.

**Small graph.** 61 places (main schools, offices and facilities, all gates, C1–C3 and the messes, student
hostels, the Sports Complex). Two places are joined when no other place lies inside the circle on the segment
between them (a Gabriel graph), so edges do not cross and animations stay readable. Each edge weight is the
real walking time between the two places. Routes through the small graph must pass through places, so they are
up to 8.7 minutes longer than the real walk; the small graph is therefore used **only for animations**.

**Delivery and negative-cycle variants.** A courier carries orders from food places to buildings and is paid
for each delivery. Each delivery leg is a new one-way edge costing walking time − 1.5 × walking time
= −0.5 × walking time. Ordinary walkways are unchanged.

| Pickup → drop-off | Walk (min) | Leg cost |
| --- | --- | --- |
| Concordia 2 (C2) → SEECS UG Block | 2.52 | −1.26 |
| Concordia 1 (C1) → NBS | 4.22 | −2.11 |
| Concordia 3 (C3) → NUST Main Office | 0.69 | −0.34 |
| Maryam Mess → Zainab Hostel | 3.68 | −1.84 |
| Iqbal Mess → Ghazali Hostel 1 | 3.16 | −1.58 |

Walking back costs at least the full walking time, so no round trip can be negative; Bellman–Ford confirms the
delivery variant has **no negative cycle**. Dijkstra (both versions) gives wrong answers on it for **1,285**
place-to-place routes, by up to 1.8 minutes; for example, Zainab Hostel → Ghazali Hostel 2: Dijkstra 17.69 min,
correct 15.89 min. The negative-cycle variant adds a paid return leg SEECS UG Block → C2 (−1.26), so
C2 → SEECS → C2 costs −2.52; Bellman–Ford detects this cycle.

Rebates are not put on existing walkway edges: those edges average about 8 m (0.1 min), so a negative cost on
one could be walked back and forth for profit, which is itself a negative cycle.

## Results

![Walking time from SEECS and walkway use](figures/campus_routes.png)

### Farthest places from SEECS UG Block

| Place | Walking time | Route | Straight line |
| --- | --- | --- | --- |
| NUST Creative Learning School | 21.2 min | 1,778 m | 1,137 m |
| Gym and Badminton Court | 20.4 min | 1,716 m | 392 m |
| Sports Complex | 20.3 min | 1,705 m | 507 m |
| Skating Rink | 17.9 min | 1,498 m | 528 m |
| Entrance Cafe | 17.1 min | 1,439 m | 1,125 m |
| Gate 1 (Main Gate) | 16.3 min | 1,373 m | 1,106 m |
| SNS New Building | 16.2 min | 1,364 m | 804 m |
| Gate 10 | 16.1 min | 1,348 m | 1,144 m |
| SCME Canteen | 15.9 min | 1,334 m | 855 m |
| NUST Saddle Club | 15.8 min | 1,331 m | 577 m |

All places: `data/campus/analysis/farthest_from_seecs.csv`.

The sports area (Gym, Sports Complex, Skating Rink) is only 400–530 m from SEECS in a straight line but about
20 minutes on foot, 3–4× the straight line. The nearest connection (gap G2, behind the swimming pool) was judged
not walkable, so routes go around. If a real path exists there, these times would drop sharply; it is the first
place to check on the ground.

### Busiest walkways

Shortest routes between every ordered pair of the 107 places (11,342 routes); each walkway segment is counted
once per route that uses it. One segment per 60 m area is listed.

| Routes | Walkway near |
| --- | --- |
| 2,253 | IGIS / IAEC |
| 2,160 | Faculty Lounge / Ibrahim Mess |
| 1,783 | SEECS UG Block / Gate 16 |
| 1,783 | SEECS UG Block / NUST Lake |
| 1,783 | NUST Lake / Bhittai Mess |
| 1,720 | C3 / NUST Main Office |
| 1,720 | NUST Auditorium / NUST Main Office |
| 1,676 | IAEC / Concordia 2 |
| 1,640 | IAEC / RIMMS |
| 1,619 | Boys Salon / Jango |

Two corridors carry most routes: the north–south walkway through the middle of campus (IGIS – IAEC – Concordia 2)
and the walkway from SEECS south past NUST Lake to the hostels (Bhittai Mess, Jango). Both link the academic
blocks with the hostels and messes.

## Checks

| Check | Result |
| --- | --- |
| All three algorithms agree on the full graph | Yes, from 4 sources (pytest) |
| Match NetworkX | Yes |
| Every place reachable from every other | Yes |
| Delivery variant: no negative cycle; Bellman–Ford matches NetworkX | Yes |
| Negative-cycle variant: cycle detected and verified negative | Yes |
| Rebuilding from the snapshot gives identical files | Yes (pytest) |
| 3 routes and 10 places checked against satellite view | Done (Noor, 15 Dec 2026): 3 routes good after adding path P1 (SEECS → Library); all 10 entrance places correct |

## Limitations

- OpenStreetMap is volunteer data. 15 missing links were added by hand; 12 smaller gaps were not reviewed.
- Only 12 places have hand-picked entrances; the other 95 attach at the walkway point nearest their outline's
  centre, up to 89 m away (CEMTECH).
- Walking speed is a fixed 1.4 m/s: no slopes, stairs, crowds or waiting at crossings.
- Some places' OSM positions are doubtful (Gate 10, Rumi Hostel I, Fatima I Hostel, West Gate); see
  `VERIFY_FIRST` in `campus/curation.py`.
