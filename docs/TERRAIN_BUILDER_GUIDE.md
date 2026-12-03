# Terrain Builder walkthrough (1024)

A checklist that takes this repo to a Terrain Builder world. Tick each box as you go.

This is the same 25.6 km Aotearoa island as [aotearoa-terrain](https://github.com/KeybroAU/aotearoa-terrain), sampled on a 1024 grid. Each cell is 25 m. Put it in its own folder so it does not replace the 4096 project.

**Disk:** a few GB on the drive that holds P:. The heightmap file is about 8 MB once converted.
**Memory:** 16 GB is plenty at this size. Layer generation is much smaller than the 25600 px satellite.

---

## 0. Before you start

- [ ] **DayZ Tools** installed from Steam (Library → Tools → DayZ Tools).
- [ ] **Python 3.10+** installed with "Add python.exe to PATH" ticked.
- [ ] **P: drive mounted.** DayZ Tools → **Settings**, set the Work Drive path, click **Mount**.
- [ ] **Game data extracted to P:.** DayZ Tools → **Tools → Extract Game Data**. `P:\DZ\structures`, `P:\DZ\plants` and `P:\DZ\surfaces` should exist, and the DLC folders `P:\DZ\structures_bliss` and `P:\DZ\plants_takistan` if you use those models.

> Check: `P:\DZ\surfaces\data\terrain\cp_grass.rvmat` exists.

---

## 1. Put the source on P:

- [ ] Clone this repo to **`P:\maps\aotearoa1024`**. The folder name is the PBO prefix. `source\layers.cfg` looks for the legend at `maps\aotearoa1024\source\mapLegend.png`.
- [ ] In a Command Prompt:

```bat
cd /d P:\maps\aotearoa1024
pip install -r tools\requirements.txt
python tools\png_to_asc.py
```

> Check: the script prints about **2.0 .. 583.5 m**, and `source\heightmap_1024.asc` exists. The header is easting 200000, northing 0, cell size 25.

---

## 2. Create the project

- [ ] Open **Terrain Builder** (DayZ Tools → Terrain Builder).
- [ ] **File → New project**. Name it `aotearoa`, location `P:\maps\aotearoa1024\source`.
- [ ] **File → Save project**.

The console may say it cannot enumerate `aotearoa.cache`. That folder appears on the first save or import.

---

## 3. Mapframe properties

- [ ] In the **Mapframes** panel, right-click the mapframe → **Properties**.

### Location

| Field | Value |
|---|---|
| Easting | **200000** |
| Northing | **0** |

### Samplers

| Field | Value |
|---|---|
| Terrain grid size | **1024 x 1024** |
| Terrain cell size | **25** m |
| Terrain size (shown) | **25600** m |
| Satellite / surface mask image size | **1024 x 1024** px |
| Satellite resolution (shown) | **25** m per px |

### Processing

| Field | Value |
|---|---|
| Tile size | **512** px |
| Desired overlap | **16** px |
| Layers configuration file | `P:\maps\aotearoa1024\source\layers.cfg` |
| Output root folder | `P:\maps\aotearoa1024\data\layers` |

- [ ] Click **OK** and save.

> Check: the mapframe is a square. The bottom-left corner is about 200000, 0 and the top-right is about 225600, 25600.

---

## 4. Import the heightmap

- [ ] **File → Import → Terrain**, choose `P:\maps\aotearoa1024\source\heightmap_1024.asc`.
- [ ] Accept the defaults. The header already has the corner and the 25 m cell.
- [ ] Save, close the 3D view, and open it again (**View → 3D view**).

> Check: two islands, north-up. The lowest point is about 2 m and the highest about 583 m. Land sits above the sea plane at height 0. The old shoreline is about 55 m.

---

## 5. Import the satellite and the surface mask

- [ ] **File → Import → Satellite image**, choose `source\satellite_1024.png`.
- [ ] **File → Import → Surface mask**, choose `source\mask_1024.png`.

The satellite is a shaded relief coloured from the surface mask, at 25 m per pixel. It is not the 1 m photo from the 4096 project.

> Check: towns read as blocks of colour, roads as pale lines, lakes as blue-grey. Mask colours match `layers.cfg`:

| Layer | RGB |
|---|---|
| beach | 255, 230, 140 |
| pasture | 120, 190, 60 |
| farmland | 200, 200, 90 |
| bush | 20, 90, 30 |
| pine | 60, 110, 70 |
| tussock | 190, 160, 80 |
| scree | 150, 150, 150 |
| rock | 90, 80, 75 |
| volcanic | 120, 60, 50 |

`source\water_1024.png` is the lake and river picture (red lakes, green riverbeds). It is only a picture. This test does not place a lake surface. The water-plane model stays on the main map.

---

## 6. Template libraries

Terrain Builder places objects by template name: the model file name in lowercase, without `.p3d`. Build the libraries before importing objects.

- [ ] **Window → Library manager**.
- [ ] For each folder: right-click → **Create library from folder**.

| Library | Folder | Used by |
|---|---|---|
| residential | `P:\DZ\structures\residential` | towns, baches, holiday parks, huts |
| industrial | `P:\DZ\structures\industrial` | ports, containers, factories, sheds, power station |
| military | `P:\DZ\structures\military` | bases, tents, towers, Devonport |
| specific | `P:\DZ\structures\specific` | airfields, lighthouse, bus stop |
| rail | `P:\DZ\structures\rail` | track, rail bridges, stations |
| roads | `P:\DZ\structures\roads` | bridges, lamps, guardrails, wrecks |
| walls | `P:\DZ\structures\walls` | farm and garden fences |
| trees | `P:\DZ\plants\tree` | forest, garden trees |
| bushes | `P:\DZ\plants\bush` | understorey, hedgerows |
| rocks | `P:\DZ\rocks` | rocks and stones |
| wrecks | `P:\DZ\structures\wrecks` | roadside and town wrecks |
| trees_takistan | `P:\DZ\plants_takistan\tree` | pine plantations, garden plum trees |
| bushes_takistan | `P:\DZ\plants_takistan\bush` | tree ferns in the native bush |
| bliss | `P:\DZ\structures_bliss` | bunkers, control tower, guardhouse, church ruin |

- [ ] Save.

> Check: the library finds `house_1w01`, `t_pinusbrutia_2s`, `b_cycas_2s` and `wall_fen1_5`.

---

## 7. Import the objects

One file per layer. **File → Import → Objects**, format **Text file** (`"template";x;y;yaw;pitch;roll;scale;zoffset;`).

| Layer | File in `source\objects\` | Objects |
|---|---|---|
| towns | `towns_tb.txt` | 3,123 |
| sites | `pois_tb.txt` | 789 |
| setpieces | `setpieces_tb.txt` | 54 |
| bridges | `bridges_tb.txt` | 73 |
| rail | `rail_tb.txt` | 1,572 |
| powerlines | `powerlines_tb.txt` | 978 |
| guardrails | `guardrails_tb.txt` | 2,880 |
| fences | `fences_tb.txt` | 3,500 |
| wrecks | `wrecks_tb.txt` | 142 |
| streetlamps | `streetlamps_tb.txt` | 4,015 |
| busstops | `busstops_tb.txt` | 48 |
| townwrecks | `townwrecks_tb.txt` | 145 |
| gardenfences | `gardenfences_tb.txt` | 6,786 |
| gardentrees | `gardentrees_tb.txt` | 1,362 |
| hedgerows | `hedgerows_tb.txt` | 13,836 |
| rocks | `rocks_tb.txt` | 20,865 |
| props | `props_tb.txt` | 14 |
| forest | `forest_tb.txt` | 356,341 (slow, save first) |

Every object in those files is a vanilla DayZ model. The 16 DOC hut sites are not imported. The custom bach, woolshed, dairy, sign and lake-plane models are not in this repo either. Those stay on the main map. Positions match the 4096 map, so they land on this mapframe. Save after the forest import.

> Check: Auckland has a grid of houses. A highway river crossing has a bridge. Forest is thick on the West Coast.

---

## 8. Roads

- [ ] Add a layer called `roads`.
- [ ] **File → Import → Shapes**, choose `P:\maps\aotearoa1024\data\roads\roads.shp`. Keep `RoadsLib.cfg` in that folder.

| ID | Type | Width |
|---|---|---|
| 1 | highway | 8 m |
| 2 | street | 6 m |
| 3 | track | 4 m |
| 4 | gravel | 5 m |

> Check: SH1 runs the length of both islands.

---

## 9. Generate layers and export

- [ ] Save.
- [ ] Right-click the mapframe → **Generate layers**. Tiles go to `data\layers`.
- [ ] **File → Export → WRP** and save `P:\maps\aotearoa1024\world\aotearoa1024.wrp`.

> Check: `data\layers` contains `s_*.paa`, `m_*.paa` and `p_*.rvmat`, and `world\aotearoa1024.wrp` exists.

If a material in `layers.cfg` cannot be opened, `P:\DZ\surfaces\data\terrain\` is missing that `cp_*.rvmat`. Extract game data again. If a tile reports too many surfaces, merge farmland into pasture in the mask and in `layers.cfg`, then import the mask again.

---

## 10. Pack the test mod and play it

This is a separate world from the 4096 `@Aotearoa` mod. The class is `aotearoa1024` and the mod folder is `@Aotearoa1024`.

- [ ] Double-click **`pack.bat`** in `P:\maps\aotearoa1024`.
- [ ] Copy `dist\@Aotearoa1024` into the DayZ client and the DayZ Server folder.
- [ ] Copy `dist\server\serverDZ.cfg`, `dist\server\start_server.bat` and `dist\server\mpmissions\dayzOffline.aotearoa1024` into the server. Set `passwordAdmin`.
- [ ] Run `start_server.bat`.
- [ ] Start DayZ with `-mod=@Aotearoa1024` and connect to `127.0.0.1:2302`.

> Check, in game: you spawn on a coast in Farmer, Tramper or Beach gear. The map (M) shows the town names and the 1 km grid. Walking into a town finds buildings. The server `.RPT` names the world `aotearoa1024`.

Leave `@Aotearoa` off this test. The two worlds use different prefixes, so they can both be installed, and only one is loaded.

Loot is the vanilla economy on this terrain's positions. New Zealand food, town signs, DOC huts and the other custom models stay on the main map. Infected stand still until you generate `navmesh\aotearoa1024.nm` with NavMeshGenerator and pack again.
