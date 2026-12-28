# Sources, borders, logos

## Borders
A wrong national outline is the most serious mistake here: it can get a post removed or cause real trouble, and it can't be fixed after posting.

- **China as a whole**: don't draw it with this skill. Maps of China shown publicly in China are expected to follow the official standard map (标准地图, with a 审图号), and the free outlines here are not that. Offer a city or a single province instead.
- **Places with disputed borders** (India, Pakistan, Ukraine, Russia, Israel, Morocco, countries around the South China Sea and others): compare the outline with what the platform's audience expects, tell Michael exactly what is shown and what is not, and let him decide before anything is built on it.
- Look at the first snapshot for missing or extra islands. A `clip` that removes territory should be mentioned in `note` if viewers would notice (主岛示意).
- Keep captions to facts. Don't say why a company moved country, or rank countries politically.

## Picture sources and what must stay on screen
| Layer | Source | Licence |
|---|---|---|
| Satellite | Sentinel-2 cloudless **2016** by EOX | CC BY 4.0. Later years forbid commercial use, so don't change the layer |
| Border (`iso`) | geoBoundaries gbOpen | differs by country: `fetch_map.mjs` prints it. If it names a source that wants credit (swisstopo, for example), add it to `note` |
| Border (`osm`), city water | OpenStreetMap | ODbL, © OpenStreetMap |
| Lakes | Natural Earth | public domain |

`build.py` writes the main credits at the bottom of every frame. Keep them. Very large countries show colour seams in the satellite picture; that is the source data.

The public servers (Nominatim, Overpass, EOX) are free and shared: one place at a time, and copy `data/map.json` for the next episode of the same place. Send only the place name, never anything about Michael or the project.

## Facts
Order of trust: the company's own contact or investor page, a government or stock-exchange page, a recent news report, Wikipedia. Directory sites and company-registry copies only show a registered address: find a second source. Write the month in `asof`.

- "总部" needs a source that uses the word. Dual headquarters: 双总部.
- A foreign parent matters: say who owns a brand when viewers assume otherwise (虎标 → 母公司总部).
- For "发明地 / 产地", check that the product really comes from that town and not only the company.
- Leave out companies in a current scandal or lawsuit, and tell Michael why.

## Logos
Use the official file (press kit, the company's site, Wikimedia Commons), never a redrawn or recoloured one. Logos belong to the companies: keep 与图中品牌无合作关系 on screen, and don't suggest a brand approves. If a company complains, remove it. No official file found: use the name only. Logos stay in the git-ignored video folder; don't commit them.

## Style
The format follows 万物图谱. Use our own map, words, series name and opening; don't reuse their pictures or their series title 中国城市家底地图.
