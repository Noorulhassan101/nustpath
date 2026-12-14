"""Delivery-cost variants of the campus graph, for showing Bellman-Ford on negative weights.

Agreed 14 December 2026.

Story: a courier carries orders from food places to buildings and is paid for each delivery. A delivery leg is
a new ONE-WAY edge from the pickup to the drop-off, costing (walking time - rebate), with
rebate = REBATE_FACTOR x walking time. All ordinary walkways stay two-way and unchanged.

Why the rebate is not put on existing walkway edges: those edges are tiny (median ~8 m, ~0.1 min), so a
negative cost on one could be walked back and forth for profit, which is a negative cycle.

Why delivery legs cannot form a negative cycle: walking back from the drop-off costs at least the
leg's walking time d, so a round trip costs at least (1 - REBATE_FACTOR) * d + d = 0.5 d > 0.
The build also checks the whole graph with Bellman-Ford.

The negative-cycle variant adds one more paid leg back from SEECS UG Block to Concordia 2, so
C2 -> SEECS -> C2 costs about -1.0 x the walking time: a deliberate negative cycle.
"""

REBATE_FACTOR = 1.5

DELIVERY_LEGS: list[tuple[str, str]] = [
    ("Concordia 2 (C2)", "SEECS UG Block"),
    ("Concordia 1 (C1)", "NUST Business School (NBS)"),
    ("Concordia 3 (C3) / South Edge Cafe", "NUST Main Office"),
    ("Maryam Mess", "Zainab Hostel"),
    ("Iqbal Mess", "Ghazali Hostel 1"),
]

CYCLE_LEG: tuple[str, str] = ("SEECS UG Block", "Concordia 2 (C2)")
