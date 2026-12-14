"""Hand-added walkway links that OpenStreetMap is missing, confirmed by Noor (14 December 2026).

The 20 biggest gaps in the OSM walkway network (two walkway points < 35 m apart in a straight line but
400-1,800 m apart along mapped paths) were checked against campus knowledge and Google Maps satellite view.
Only the gaps confirmed as walkable are listed here; "no" and "not sure" were left out.

Each entry: (gap id, OSM node id, OSM node id, detour factor, note).
The link's walking time is the straight-line distance x detour factor at 1.4 m/s. A factor above 1 is
used where the real route goes around an obstacle. OSM node ids keep each link stable when the graph is
rebuilt. Every link is two-way and listed in data/campus/campus_manual_edges.csv.

Not added: G2 (behind the swimming pool: no), G5 and G6 (Luqman Avenue roadside: not sure),
G14 (Fatima hostels, possible boundary wall: not sure), G20 (east of the Medical Center: not sure).
"""

MANUAL_LINKS: list[tuple[str, int, int, float, str]] = [
    ("G1", 12332800625, 12345733090, 1.0, "paved area east of the School of Health Sciences"),
    ("G3", 8017691843, 11242321158, 1.3, "around the south tip of the NUST Main Office (HQ) building"),
    ("G4", 2655619565, 9182614326, 1.0, "crossing at the road junction outside Gate 1"),
    ("G7", 11242321056, 11242321063, 1.0, "paved parking beside the NSTP buildings near SINES"),
    ("G8", 2201285443, 2201285590, 1.0, "between footpaths on the west side of the Medical Center"),
    ("G9", 2655619491, 2655619537, 1.0, "crossing between the two lanes of the road at Gate 2"),
    ("G10", 2201280462, 7913313583, 1.0, "from the IESE/SCME student parking onto the road to SCME"),
    ("G11", 2201285461, 2201353728, 1.0, "between footpaths south of the Central Library Cafe"),
    ("G12", 2201353719, 11244806453, 1.3, "around the tree island in the SEECS Parking"),
    ("G13", 2200109701, 7913313572, 1.0, "from the footpath east of ASAB onto the road towards SADA"),
    ("G15", 2201280448, 2201287144, 1.0, "across the lawn between Khyber Road and NSTP"),
    ("G16", 2192144439, 2201280472, 1.0, "from Indus Loop onto the footpath beside it near ASAB"),
    ("G17", 2201300514, 2201301181, 1.0, "from the street into the O/P/Q block of the Isra Apartments"),
    (
        "G18",
        2192153460,
        2201285469,
        1.0,
        "from the main road onto the footpath between Sports Complex and NUST Villas",
    ),
    ("G19", 2200153488, 2201280486, 1.0, "between footpaths between Concordia 1 and Coffee Lounge"),
]
