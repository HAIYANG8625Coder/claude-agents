# place.json

```json
{
  "place": "瑞士",
  "series": "国家家底地图 · 第1集",
  "sub": "公司、产品和雪山",
  "unit": "个",
  "border": {"iso": "CHE"},
  "areas": "spread",
  "spread": 1,
  "asof": "2026年12月",
  "note": "与图中品牌无合作关系",
  "items": [
    {"id": "nestle", "name": "雀巢", "tag": "全球总部", "kind": "company", "lat": 46.462, "lon": 6.842, "logo": "nestle.svg", "source": "https://..."},
    {"id": "lindt", "name": "瑞士莲", "tag": "巧克力", "kind": "product", "lat": 47.32, "lon": 8.55, "source": "https://..."}
  ],
  "lines": [
    {"say": "瑞士人口九百万。", "show": "只有*900万*人", "card": {"big": "900万", "small": "人口（约）"}},
    {"say": "喝的雀巢，吃的瑞士莲。", "show": "喝的{nestle:雀巢}|吃的{lindt:瑞士莲}"}
  ],
  "cover": {"pill": "国家家底地图 · 第1集", "title": "一个*瑞士*|装得下多少名牌？", "foot": "你用过几个？"}
}
```

`"lang": "en"` makes an English video (TikTok): English counter and notes, smaller captions placed higher, faster silent timing. Keep a caption line under about 32 characters and name a company early in its line, so its logo shows while the caption is still up. Drop `name` when the logo already spells it.

## Border
| Value | Use |
|---|---|
| `{"iso": "CHE"}` | a country, by three-letter code |
| `{"iso": "MYS", "level": "ADM1", "name": "Pulau Pinang"}` | a state or province (`ADM2`: district or city). A wrong name prints close ones |
| `{"osm": "Xiamen, Fujian, China"}` | a city by name. The sea is cut off along the real coastline; `"coast": false` turns that off |
| `{"osm": ["余杭区, 杭州市, 浙江省, 中国", "西湖区, 杭州市, 浙江省, 中国"], "coast": false}` | several districts joined into one outline. Use it for a large Chinese city: on the whole of 杭州 the spread put 阿里巴巴 on 千岛湖; five central districts with `"spread": 0` kept all six in the right place |
| add `"clip": [west, south, east, north]` | drop far-away islands (France, Netherlands, USA, Spain) |

City outlines from `iso` are often crude. If `fetch_map.mjs` warns about few points, or a snapshot shows the outline missing the coast, use `osm`.

## Areas
- `"spread"` (default): every item gets an area around its place. `"spread": 0` keeps areas true to place but uneven; 8 makes them nearly equal, for many offices crowded into one district (Singapore episode 1). Default 3; use 0-2 for countries and landmarks. The video says 分区仅为示意.
- `"regions"`: the real provinces or states light up, one item per region, the rest stay red. Best for "每个省的特产" in countries with large regions. Tiny regions (Basel, Geneva) give unreadable labels. Needs `border.iso`; `regions_level` defaults to `ADM1`. An item can name its `region` if its coordinates are near a border.

`water`: `"osm"` for cities, `"lakes"` for wide countries, `false` for none. Chosen by size when left out.

## Items
- `lat`, `lon`: the real address, at least to street level.
- `name` and/or `logo` (svg, png or jpg in `assets/logos/`). With no logo, the name is drawn large. A logo that already contains the Chinese name needs no `name`. White logos need a dark plate behind them, inside the image file.
- `kind` sets the colour: company (white), product (yellow), food (orange), place (green), school (blue). `color` overrides it. Keep a companies-only video all white.
- `tag`: up to about 6 characters.
- `zoom`: how close the camera may go for this item (default 4.3, with `regions` 7). Raise it, 6-7, when a small label looks lost in its close-up.
- `grow`: makes a squeezed area bigger at its neighbours' cost (default 0; try 40-120) when its label is TOO SMALL and more `spread` doesn't help, e.g. on a narrow tip of land.
- `pin`: `true` puts the label as close to the real `lat`/`lon` as its area allows, instead of in the middle of the area, and keeps it there in the last shot. Use it when viewers would notice the label in the wrong part of a country.
- `at`: the words the voice says when it lights up, if they differ from the text in `show`.

## Lines
- `say` is what the voice reads: numbers as Chinese words, letters spaced ("小C K"). `show` is the caption (left out: same as `say`).
- `{id:text}` lights that item when its words are spoken. Every item is lit exactly once. `*yellow*`, and `|` for a new line. About 14 characters fit on one caption line.
- To change the caption inside one sentence, use a list: `"show": [{"text": "你背的*小CK*"}, {"at": "总部其实", "text": "总部其实在{ck:新加坡}"}]`.
- `card` shows one big number over the whole map during that line.
- The last item is the finale, shown on the full map. `"finale": false` flies to it like the others.

`counter` replaces 已点亮, `unit` is 家 for companies and 个 for a mix.
