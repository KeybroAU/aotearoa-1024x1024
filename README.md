# Aotearoa 1024

The Aotearoa terrain at a 1024 x 1024 heightmap. Designed by Keybro, [Keybrogaming.com](https://keybrogaming.com). Ideas and brainstorming by sirvival.

The island is the same 25.6 km square as [aotearoa-terrain](https://github.com/KeybroAU/aotearoa-terrain). The grid is a quarter of 4096 on each side, so each cell is 25 m instead of 6.25 m. Towns, roads and placed objects stay on the same metre coordinates. Black in `source/heightmap_1024.png` is 2 m and white is 588 m.

```
pip install -r tools/requirements.txt
python tools/png_to_asc.py
```

That writes `source/heightmap_1024.asc` (not committed). The script prints the range. It should read about **2.0 .. 583.5 m**. The summit is a little lower than the 4096 map because each new cell is the average of sixteen old ones. The deepest cell is still about 2 m, above the engine sea at height 0.

In Terrain Builder, set the mapframe to grid **1024**, cell **25** m, size **25600** m, easting **200000**, northing **0**. **File → Import → Terrain** and choose `source/heightmap_1024.asc`. The satellite and the surface mask are `source/satellite_1024.png` and `source/mask_1024.png` (25 m per pixel).

The checklist, through to a packed `@Aotearoa1024` test server, is [docs/TERRAIN_BUILDER_GUIDE.md](docs/TERRAIN_BUILDER_GUIDE.md). Clone the repo to `P:\maps\aotearoa1024`, export `world\aotearoa1024.wrp` from Terrain Builder, then run `pack.bat`. The world class is `aotearoa1024`, separate from the 4096 `@Aotearoa` mod. Launch with `-mod=@Aotearoa1024`.

![Relief](preview/relief_1024.jpg)
