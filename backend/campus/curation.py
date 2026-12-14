"""Hand-curated list of campus places. Edit this file to rename, merge, recategorise or drop places.

Each entry is ``(display name, category, [raw OpenStreetMap names it merges])``. A raw name matches an
OSM feature's ``name`` or ``name:en`` tag, case-insensitively. When several raw features merge into one
place, its position comes from the first matching feature that is a building/area outline (else a point).

Any named OSM feature inside the campus that is not listed here is dropped; ``campus.build`` prints every
dropped name so nothing disappears silently. Typical drops: landscape (ponds p1-P8, "Grass", "Backyard"),
equipment (AC chillers, grid station), parking lots, construction sites and roads.

Categories: school, office, facility, hostel, food, gate, sports, landmark.
"""

PLACES: list[tuple[str, str, list[str]]] = [
    # ---- schools, institutes and research centres ----
    ("SEECS UG Block", "school", ["SEECS UG Block"]),
    ("SEECS PG Block", "school", ["SEECS PG Block"]),
    ("SEECS Faculty Block", "school", ["SEECS Faculty Block", "SECCS"]),
    ("NUST Business School (NBS)", "school", ["NUST Business School"]),
    ("SMME", "school", ["School of Mechanical and Manufacturing Engineering", "SMME"]),
    ("SMME Workshop", "school", ["SMME workshop"]),
    ("SCME", "school", ["School of Chemical and Materials Engineering"]),
    ("SADA", "school", ["SADA"]),
    ("NICE", "school", ["NICE"]),
    ("NIT", "school", ["NIT"]),
    ("IGIS", "school", ["IGIS"]),
    ("ASAB", "school", ["ASAB"]),
    ("S3H", "school", ["S3H"]),
    ("IAEC", "school", ["IAEC"]),
    ("RIMMS", "school", ["RIMMS"]),
    ("IESE", "school", ["IESE (Institute of Environmental Sciences and Engineering)"]),
    ("SINES", "school", ["SINES"]),
    ("CIE Building", "school", ["CIE Building"]),
    ("USPCAS-E", "school", ["USPCAS-E"]),
    ("NUST Law School", "school", ["Nust Law School"]),
    ("School of Health Sciences", "school", ["Nust School of Health Sciences"]),
    ("Medical School", "school", ["Medical School"]),
    ("SNS Old Building", "school", ["SNS Old Building"]),
    ("SNS New Building", "school", ["SNS New Building"]),
    ("NUST Creative Learning School", "school", ["NUST Creative Learning School"]),
    ("CIPS", "school", ["CIPS 2"]),
    ("CEMTECH", "school", ["CEMTECH"]),
    ("NUST Science and Technology Park (NSTP)", "school", ["NUST Science and Technology Park"]),
    # ---- offices ----
    ("NUST Main Office", "office", ["NUST Main Office"]),
    ("Admin Office", "office", ["Admin Office"]),
    ("Exam Center", "office", ["Exam center"]),
    ("Rector House", "office", ["Rector House"]),
    # ---- facilities ----
    ("NUST Central Library", "facility", ["NUST Central Library"]),
    ("NUST Auditorium", "facility", ["NUST Auditorium"]),
    ("NUST Medical Center", "facility", ["Nust Medical Center"]),
    ("Habib Bank Limited", "facility", ["Habib Bank Limited"]),
    ("Masjid-e-Rehmat", "facility", ["Masjid-e-Rehmat"]),
    ("Central Masjid", "facility", ["Masjid"]),
    ("Boys Salon", "facility", ["Boys salon"]),
    # ---- hostels and residences ----
    ("Amna Hostel", "hostel", ["Amna Hostel"]),
    ("Attar Hostel", "hostel", ["Attar 1"]),
    ("Ayesha Hostel", "hostel", ["Ayesha Hostel"]),
    ("Fatima I Hostel", "hostel", ["Fatima I"]),
    ("Fatima II Hostel", "hostel", ["Fatima II"]),
    ("Fatima III Hostel", "hostel", ["Fatima III"]),
    ("Ghazali Hostel 1", "hostel", ["Ghazali 1"]),
    ("Ghazali Hostel 2", "hostel", ["Ghazali 2"]),
    ("Hajveri Hostel", "hostel", ["Hajveri Hostel"]),
    ("Khadija Hostel", "hostel", ["Khadija Hostel"]),
    ("Liaquat Hostel", "hostel", ["Liaquat"]),
    ("Razi Hostel", "hostel", ["Razi 1"]),
    ("Rehmat Hostel", "hostel", ["Rehmat"]),
    ("Rumi Hostel I", "hostel", ["Rumi I", "Rumi Hostel", "Rumi Hostel Area"]),
    ("Rumi Hostel II", "hostel", ["Rumi II"]),
    ("Zainab Hostel", "hostel", ["Zainab Hostel"]),
    ("Zakariya Hostel", "hostel", ["Zakariya Hostel"]),
    ("Iqra Apartments", "hostel", ["Iqra Apartments"]),
    ("Isra Apartments", "hostel", ["Isra Appartments", "Isra Apartments"]),
    ("NUST Villas", "hostel", ["Nust villas", "NUST VILLAS"]),
    # ---- food: cafes and messes ----
    ("Concordia 1 (C1)", "food", ["Concordia-1"]),
    ("Concordia 2 (C2)", "food", ["Concordia 2 (C2)", "Concordia 2 Cafe"]),
    ("Concordia 3 (C3) / South Edge Cafe", "food", ["C3", "C3 Cafe", "South Edge cafe"]),
    ("C4 Cafe", "food", ["c4"]),
    ("Central Library Cafe", "food", ["Central Library Cafe"]),
    ("Coffee Lounge", "food", ["Coffee Lounge"]),
    ("Entrance Cafe", "food", ["Entrance Cafe"]),
    ("Faculty Lounge", "food", ["Faculty Lounge"]),
    ("Gannay Ka Juice", "food", ["Gannay Ka Juice"]),
    ("Jango", "food", ["Jango"]),
    ("Retro Cafe", "food", ["RETRO"]),
    ("NSTP Cafe", "food", ["NSTP Cafe"]),
    ("Shawarma Ladz", "food", ["Shawarma Ladz"]),
    ("Corn Khoka", "food", ["corn khoka"]),
    ("SCME Canteen", "food", ["SCME Canteen"]),
    ("Bhittai Mess", "food", ["Bhittai Mess 1"]),
    ("Iqbal Mess", "food", ["Iqbal Mess"]),
    ("Maryam Mess", "food", ["Maryam Mess"]),
    ("Ibrahim Mess", "food", ["NUST Ibrahim Mess"]),
    ("Sir Syed Mess", "food", ["Sir Syed Mess"]),
    # ---- gates ----
    ("Gate 1 (Main Gate)", "gate", ["Gate 1", "Gate-01", "NUST Reception"]),
    ("Gate 2", "gate", ["NUST Gate no. 2, H-12, Islamabad"]),
    ("Gate 4", "gate", ["NUST Gate 4"]),
    ("Gate 10", "gate", ["NUST Gate 10"]),
    ("Gate 15", "gate", ["NUST Gate 15"]),
    ("Gate 16", "gate", ["Gate 16 NUST"]),
    ("West Gate", "gate", ["NUST Gate"]),
    # ---- sports ----
    ("Sports Complex", "sports", ["Sports Complex"]),
    ("Swimming Pool", "sports", ["Swimming Pool", "Swimming Pool Area"]),
    ("Gym and Badminton Court", "sports", ["Gym and Badminton Court"]),
    ("NUST Old Gym", "sports", ["NUST Old Gym"]),
    ("Squash Court", "sports", ["Squash court"]),
    ("Skating Rink", "sports", ["Skating Rink"]),
    ("Lawn Tennis Court", "sports", ["Lawn Tennis Court"]),
    ("NUST Football Ground", "sports", ["NUST Football Ground", "Football Grounds"]),
    ("NBS Ground", "sports", ["NBS Ground", "Football Ground"]),
    ("HBL Cricket Ground", "sports", ["HBL Cricket Ground", "HBL nets"]),
    ("SCME Cricket Ground", "sports", ["SCME Cricket Ground"]),
    ("Razi Playground", "sports", ["Razi Play Ground"]),
    ("NICE Ground", "sports", ["NICE Ground"]),
    ("SNS Ground", "sports", ["SNS ground", "SNS NETS"]),
    ("IESE Court", "sports", ["IESE COURT"]),
    ("Volleyball Court", "sports", ["NUST volley ball"]),
    ("IGIS Ground", "sports", ["IGIS Ground"]),
    ("NUST Saddle Club", "sports", ["NUST Saddle Club"]),
    ("NUST Convocation Ground", "sports", ["NUST Convocation Ground"]),
    # ---- landmarks ----
    ("NUST Lake", "landmark", ["Nust Lake"]),
    ("Iqbal Square", "landmark", ["Iqbal Square"]),
]

# The 62 places in the small graph (animations, hand-checked routes, report tables). Agreed 14 December 2026:
# main schools, offices and facilities, all gates, C1-C3 and the messes, student hostels, the Sports Complex.
SMALL_GRAPH_PLACES: list[str] = [
    # schools (20)
    "SEECS UG Block", "SEECS PG Block", "SEECS Faculty Block", "NUST Business School (NBS)", "SMME", "SCME",
    "SADA", "NICE", "NIT", "IGIS", "ASAB", "S3H", "IAEC", "RIMMS", "IESE", "SINES", "NUST Law School",
    "School of Health Sciences", "SNS Old Building", "NUST Science and Technology Park (NSTP)",
    # offices and facilities (9)
    "NUST Main Office", "Admin Office", "Exam Center", "Rector House", "NUST Central Library",
    "NUST Auditorium", "NUST Medical Center", "Masjid-e-Rehmat", "Central Masjid",
    # gates (7)
    "Gate 1 (Main Gate)", "Gate 2", "Gate 4", "Gate 10", "Gate 15", "Gate 16", "West Gate",
    # food (8)
    "Concordia 1 (C1)", "Concordia 2 (C2)", "Concordia 3 (C3) / South Edge Cafe",
    "Bhittai Mess", "Iqbal Mess", "Maryam Mess", "Ibrahim Mess", "Sir Syed Mess",
    # hostels (16)
    "Amna Hostel", "Attar Hostel", "Ayesha Hostel", "Fatima I Hostel", "Fatima II Hostel",
    "Fatima III Hostel", "Ghazali Hostel 1", "Ghazali Hostel 2", "Hajveri Hostel", "Liaquat Hostel",
    "Razi Hostel", "Rehmat Hostel",
    "Rumi Hostel I", "Rumi Hostel II", "Zainab Hostel", "Zakariya Hostel",
    # sports (1)
    "Sports Complex",
]  # fmt: skip

# Places whose OpenStreetMap position is doubtful and should be checked first on satellite view.
VERIFY_FIRST = {
    "Gate 10": "OSM has a 'Gate 10' security building ~330 m from the 'NUST Gate 10' gate point;"
    " the gate point is used",
    "Rumi Hostel I": "a separate outline named 'Rumi hostels' sits ~800 m west, next to the Fatima hostels;"
    " it was dropped",
    "Fatima I Hostel": "a 'Fatima Hostels Area' outline sits ~800 m east, next to Zainab Hostel;"
    " it was dropped",
    "West Gate": "OSM names this point only 'NUST Gate' with no number",
}
