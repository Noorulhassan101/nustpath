# Third-party notices

nustpath's own code is under the MIT License (`LICENSE`). It uses the data and software below, each under its
own licence. Versions are those pinned in `backend/pyproject.toml` and `frontend/package-lock.json`.

## Map data

| What | Licence | Required attribution |
| --- | --- | --- |
| OpenStreetMap data: the campus walkways, places and boundary in `backend/data/campus/` (snapshot of 14 December 2026, plus derived graph files) | [Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/) | "© OpenStreetMap contributors", shown on every map view, in the data files' headers and in the README |
| OpenStreetMap standard map tiles (the map background on the website) | [Tile usage policy](https://operations.osmfoundation.org/policies/tiles/); map © OpenStreetMap contributors | Shown in the map's attribution corner |

The derived campus graph files are a Derivative Database under the ODbL. If they are shared publicly they must
remain under the ODbL with the same attribution. The hand-added links, paths and entrances in
`backend/campus/manual_paths.py` and `backend/campus/entrances.py` were added for this project from campus
knowledge and satellite-view checks.

## Python (backend)

| Package | Version | Licence |
| --- | --- | --- |
| Flask | 3.1.3 | BSD-3-Clause |
| Werkzeug (Flask dependency) | 3.1.9 | BSD-3-Clause |
| Jinja2 (Flask dependency) | 3.1.6 | BSD-3-Clause |
| NetworkX | 3.7 | BSD-3-Clause |
| matplotlib | 3.11.2 | Matplotlib License (PSF-based) |
| NumPy (matplotlib/NetworkX dependency) | 2.5.5 | BSD-3-Clause (with bundled 0BSD, MIT, Zlib, CC0-1.0 parts) |
| pytest (development) | 9.2.0 | MIT |
| Ruff (development) | 0.17.7 | MIT |
| pip-audit (development) | 2.10.1 | Apache-2.0 |

## JavaScript (frontend)

| Package | Version | Licence |
| --- | --- | --- |
| React, React DOM | 19.3.1 | MIT |
| Vite, @vitejs/plugin-react | 8.4.2, 6.3.1 | MIT |
| Leaflet | 1.9.4 | BSD-2-Clause |
| react-leaflet | 5.0.0 | Hippocratic License 2.1 (see note below) |
| Mantine (@mantine/core, @mantine/hooks) | 9.9.1 | MIT |
| postcss-preset-mantine | 1.18.0 | MIT |
| Tabler Icons (@tabler/icons-react) | 3.58.0 | MIT |
| Recharts | 3.11.3 | MIT |
| react-markdown, remark-gfm | 10.1.0, 4.0.1 | MIT |
| oxlint (development) | 1.97.0 | MIT |

**Note on react-leaflet:** the [Hippocratic License 2.1](https://firstdonoharm.dev/) is an "ethical source" licence.
It allows free use, copying and modification like a permissive licence, with added conditions that the software
must not be used to violate human rights or the other standards it lists. This project's use (drawing walking
routes on a campus map) is consistent with it.

## Fonts

| Font | Licence |
| --- | --- |
| Inter (via @fontsource-variable/inter 5.3.2), bundled with the website | SIL Open Font License 1.1 |

Full licence texts are included with each package (`backend/.venv/…/licenses`, `frontend/node_modules/<package>/LICENSE`).
