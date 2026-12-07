# earthquake-faults

Fault maps and earthquake-swarm graphics for breaking-news and explanatory stories, and the code to reproduce them.

## Notebooks

- **`seven-faults-story.ipynb`:** pulls named faults out of the USGS Quaternary fault database (San Andreas, Newport-Inglewood, Hayward, Hollywood, Raymond, Santa Monica, Puente Hills), merges onshore and offshore pieces and writes one line per fault to `named-faults/usgs-qfaults/`. Copy the `processFaultLines()` function for any other fault.
- **`bay-area-cluster.ipynb`:** the Calaveras fault plus the November 2025 San Ramon swarm (`input/bay-area-november-2025-cluster.json`, from the USGS event feed), drawn as scaled, time-faded circles.
- **`clusters.ipynb`:** swarm charts for San Ramon, Malibu, Ontario and El Sereno. Pulls quakes from the USGS event API and updates Datawrapper charts through `eq_functions.py`, which needs a token in `.env`.

Additional layers are in `input/`: the TIGER 2023 state boundaries, California counties and the San Ramon swarm feed. Outputs other than named faults go to `output/`, which git ignores.

## Published stories

| Date | Story | Made with |
|---|---|---|
| June 10, 2024 | [String of earthquakes rattles Southern California. Are they telling us something bigger?](https://www.latimes.com/california/story/2024-06-10/string-of-southern-california-earthquakes-are-they-warning-of-something-bigger) | The QGIS work in the old `2024-06` folder (recent quakes, Puente Hills and Compton thrust outlines, Transverse Ranges faults). Its fault files are in `named-faults/`. |
| June 24, 2025 | [7 California faults that could produce among the most devastating earthquakes](https://www.latimes.com/california/newsletter/2025-06-24/7-california-faults-that-could-produce-the-most-devastating-earthquakes) | `seven-faults-story.ipynb` |
| Dec. 9, 2025 | [Earthquake swarms keep rattling the Bay Area. What's going on?](https://www.latimes.com/california/story/2025-12-09/earthquake-swarms-keep-rattling-california-bay-area-what-is-happening) | `bay-area-cluster.ipynb` (Calaveras fault, San Ramon swarm circles) |
| Dec. 22, 2025 | [Relentless earthquake swarms rattle California. What does that mean for the Big One?] (https://www.latimes.com/california/story/2025-12-22/earthquake-swarms-rattle-california-what-it-means-for-big-one) | `clusters.ipynb` (San Ramon, Malibu, Ontario and El Sereno swarm charts in Datawrapper) |
| July 17, 2026 | [The San Andreas fault has gone ominously silent. Scientists fear when it finally snaps](https://www.latimes.com/california/story/2026-07-17/san-andreas-fault-at-highest-earthquake-strain-in-1-000-years-study-finds) | Scratch work only: the 1680, 1857 and 1906 rupture zones (`named-faults/rupture-zones/`) The main project, including the stress-map QGIS project, is in the private `cajon-pass-fault-stress-2026-07` repo on GitHub. |

## Fault source data

The notebooks read the USGS Quaternary fault database through `eq.read_qfaults()` in `eq_functions.py`, which works in two ways:
- **With `../geodata/faults/` next to this repo:** it reads the copy there. That copy is a separate personal repo, which also holds the SCEC Community Fault Model 7.0 and the 2023 NSHM fault sources.
- **Without it:** it downloads the current release from USGS (https://earthquake.usgs.gov/static/lfs/nshm/qfaults/Qfaults_GIS.zip) into `input/` the first time it runs.

Cite it as: U.S. Geological Survey, 2020, Quaternary Fault and Fold Database for the Nation, https://doi.org/10.5066/P9BCVRCK.

## Setup

```sh
pipenv install
npm install   # mapshaper
```

`clusters.ipynb` updates Datawrapper charts and needs `DATAWRAPPER_TOKEN=...` in a `.env` file (gitignored), which `pipenv run` and `pipenv shell` load automatically.

## named-faults/

Single-fault lines and polygons kept for reuse, grouped by data source.

| Folder | Files | Source |
|---|---|---|
| `usgs-qfaults/` | San Andreas fault zone (`.geojson`, and a lighter `.json` version), Hayward, Hollywood, Newport-Inglewood, Puente Hills fault system, Raymond, Santa Monica, Calaveras, San Jacinto, Compton thrust, Puente Hills blind thrust sections (Los Angeles, Santa Fe Springs, Coyote Hills) | USGS Quaternary fault database. The first eight are written by `seven-faults-story.ipynb` and `bay-area-cluster.ipynb`, and rerunning reproduces them. The rest were pulled out in QGIS for the June 2024 story. |
| `cgs/` | Newport-Inglewood–Rose Canyon, Santa Monica (with Potrero Canyon) | California Geological Survey fault traces (Alquist-Priolo maps), which are more detailed than USGS in places such as the Rodeo Drive segment of the Santa Monica fault: https://maps.conservation.ca.gov/cgs/informationwarehouse/eqzapp/ |
| `dolan/` | Compton, Puente Hills thrust (`pht-dolan`), Puente Hills | Blind-thrust outlines digitized from Dolan and colleagues' research, June 2024 story. Never used in a published map. **Kept locally only (gitignored).** |
| `usgs-surface-projections/` | Compton (`compton-hills-usgs`), Puente Hills | USGS "fault surface projection" polygons of the blind thrusts |
| `transverse-ranges/` | Transverse Ranges faults (`transverse-dissolved`), all other SoCal faults (`other-faults`), both together (`all-dissolved`), plus Mapshaper-simplified versions of the first two (`*-mapshaper.json`) | Final map linework from the June 2024 Transverse Ranges story, selected from the USGS fault database |
| `rupture-zones/` | 1680, 1857 (Fort Tejon), 1906 San Andreas ruptures | Drawn as scratch work for the July 17, 2026, San Andreas strain story; the files are dated August 2025. `2025-08/clean.ipynb` only split them into single lines. |
| `other/` | San Andreas (simple 17-line version), Santa Rosa Island fault, plate-boundary lines (`plate-boundary-san-andreas`, labeled "North America:Juan de Fuca" and running from Mexico to British Columbia, apparently from a plate-boundaries dataset) | June 2024 and August 2025 stories; source not recorded |

## Not kept

The dated folders (`2024-06`, `2025-06`, `2025-08`, `2025-12`, `2025-12-17`) held one-off story files: quake points, scaled circles, time-lapse chunks, QGIS projects and lede PNGs. Their named faults are copied above.
