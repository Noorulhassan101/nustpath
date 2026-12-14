"""Hand-picked main entrances for key places, from Google Maps satellite view (Noor, 14 December 2026).

A place listed here is attached to the walkway vertex nearest its entrance, instead of the vertex nearest
the centre of its OpenStreetMap outline. This puts routes on the side of the building where people actually
enter (for example, SEECS UG Block was attached to a dead-end path behind the building).

Each entry: place name (as in campus/curation.py) -> (latitude, longitude) of the entrance.
"""

ENTRANCES: dict[str, tuple[float, float]] = {
    "SEECS UG Block": (33.642536144016375, 72.99011370005113),
    "SEECS PG Block": (33.642594182204256, 72.99045930099406),
    "SEECS Faculty Block": (33.64291130949077, 72.99039159066476),
    "NUST Central Library": (33.64196466564697, 72.99261643176385),
    "NUST Business School (NBS)": (33.64467354983132, 72.99122198849224),
    "NUST Main Office": (33.642425210958876, 72.99334469329446),
    "Concordia 1 (C1)": (33.64653180881329, 72.98998821053597),
    "Concordia 2 (C2)": (33.64285134790352, 72.9880915889546),
    "Concordia 3 (C3) / South Edge Cafe": (33.642083146920086, 72.99398406688378),
    "Sports Complex": (33.640940425708564, 72.99426175104412),
    "NUST Medical Center": (33.644045429269624, 72.99778192803699),
    "Gate 1 (Main Gate)": (33.64892403980649, 72.99925766998084),
}
