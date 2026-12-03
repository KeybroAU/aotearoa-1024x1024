"""Pack the 1024 test world into dist/@Aotearoa1024 and a server folder.

Run this on Windows after Terrain Builder has exported the world:

    python tools/pack_mod.py
    python tools/pack_mod.py --tools "D:\\Steam\\steamapps\\common\\DayZ Tools"

It converts the branding images, packs maps\\aotearoa1024, and lays a
dayzOffline.aotearoa1024 mission over the vanilla Chernarus mission.
The world class is aotearoa1024, so this mod can sit beside @Aotearoa.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORLD = "aotearoa1024"
PREFIX = r"maps\aotearoa1024"
MISSION = "dayzOffline.aotearoa1024"
MOD = "@Aotearoa1024"
PACKED = ["config.cpp", "$PBOPREFIX$", "config", "data", "gui", "navmesh", "scripts", "world"]
INCLUDE = "*.paa,*.rvmat,*.wrp,*.png,*.jpg,*.shp,*.shx,*.dbf,*.cfg,*.hpp,*.txt,*.c,*.xml,*.nm,*.layout"
SKIP_DATA = ["branding/art"]
BRANDING = [
    ("logo_512.png", "logo_512_ca.paa"),
    ("icon_128.png", "icon_128_ca.paa"),
    ("icon_64.png", "icon_64_ca.paa"),
    ("loading_1.jpg", "loading_1_co.paa"),
    ("loading_2.jpg", "loading_2_co.paa"),
    ("map_picture.jpg", "map_picture_co.paa"),
]
STEAM_DIRS = [Path(r"C:\Program Files (x86)\Steam\steamapps\common"), Path(r"C:\Program Files\Steam\steamapps\common")]
CHERNARUS_ONLY = ["areaflags.map", "mapgroupdirt.xml", "cfgundergroundtriggers.json"]
CHERNARUS_CLUSTERS = "mapgroupcluster*.xml"
# Not overlaid: the 4096 economy zeros vanilla food in favour of @AotearoaFood, and the sign
# spawners need models this test does not pack.
SKIP_OVERLAY = {
    "aotearoa_ce",
    "cfgeconomycore.aotearoa.xml",
    "mapgroupproto.aotearoa.xml",
    "cfggameplay.worldsdata.json",
}


def run(cmd: list[str]) -> None:
    print(" ", " ".join(str(c) for c in cmd))
    subprocess.run([str(c) for c in cmd], check=True)


def find_tools(given: Path | None) -> Path | None:
    if given:
        return given
    try:
        import winreg

        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Bohemia Interactive\Dayz Tools") as key:
            return Path(winreg.QueryValueEx(key, "path")[0])
    except (ImportError, OSError):
        pass
    for folder in STEAM_DIRS:
        if (folder / "DayZ Tools").is_dir():
            return folder / "DayZ Tools"
    return None


def find_vanilla(given: Path | None) -> Path | None:
    if given:
        return given
    for folder in STEAM_DIRS:
        mission = folder / "DayZServer" / "mpmissions" / "dayzOffline.chernarusplus"
        if mission.is_dir():
            return mission
    return None


def tool(tools: Path, *parts: str) -> Path:
    path = tools.joinpath("Bin", *parts)
    if not path.exists():
        sys.exit(f"Can't find {path}. Pass --tools with your DayZ Tools folder.")
    return path


def convert_branding(tools: Path) -> None:
    from PIL import Image

    exe = tool(tools, "ImageToPAA", "ImageToPAA.exe")
    src_dir = ROOT / "data" / "branding"
    for src_name, dst_name in BRANDING:
        src = src_dir / src_name
        if not src.exists():
            print(f"  (no {src_name}, skipped)")
            continue
        image = src
        if src.suffix.lower() != ".png":
            image = src.with_suffix(".png")
            Image.open(src).convert("RGB").save(image)
        run([exe, image, src_dir / dst_name])


def ignore_pack(directory: str, names: list[str]) -> list[str]:
    base = Path(directory)
    skipped = []
    for name in names:
        rel = (base / name).relative_to(ROOT).as_posix()
        if any(rel == "data/" + part or rel.startswith("data/" + part + "/") for part in SKIP_DATA):
            skipped.append(name)
        if name.endswith(".png") or name.endswith(".jpg"):
            skipped.append(name)
    return skipped


def pack_pbo(tools: Path, addons: Path) -> Path:
    for need in (ROOT / "world" / f"{WORLD}.wrp", ROOT / "data" / "layers"):
        if not need.exists():
            sys.exit(f"Missing {need}. Export the world from Terrain Builder first (docs/TERRAIN_BUILDER_GUIDE.md).")
    stage = ROOT.parent / "_aotearoa1024_pack" / WORLD
    shutil.rmtree(stage.parent, ignore_errors=True)
    stage.mkdir(parents=True)
    for name in PACKED:
        src = ROOT / name
        if not src.exists():
            continue
        if src.is_dir():
            shutil.copytree(src, stage / name, ignore=ignore_pack)
        else:
            shutil.copy2(src, stage / name)
    addons.mkdir(parents=True, exist_ok=True)
    include = stage.parent / "include.txt"
    include.write_text(INCLUDE)
    run([tool(tools, "AddonBuilder", "AddonBuilder.exe"), stage, addons, "-clear",
         f"-prefix={PREFIX}", f"-include={include}", "-project=P:\\"])
    shutil.rmtree(stage.parent, ignore_errors=True)
    pbo = addons / f"{WORLD}.pbo"
    if not pbo.exists():
        sys.exit(f"AddonBuilder did not write {pbo}.")
    return pbo


def overlay_mission(dest: Path) -> None:
    gen = ROOT / "mission" / MISSION

    def ignore(directory: str, names: list[str]) -> list[str]:
        return [name for name in names if name in SKIP_OVERLAY or name in {"signs_spawner.json", "roadsigns_spawner.json", "traders_spawner.json", "foodstash_spawner.json"}]

    shutil.copytree(gen, dest, dirs_exist_ok=True, ignore=ignore)


def build_mission(dest: Path, vanilla: Path | None) -> list[str]:
    warnings = []
    if dest.exists():
        shutil.rmtree(dest)
    if vanilla and vanilla.is_dir():
        shutil.copytree(vanilla, dest)
    else:
        warnings.append("No vanilla dayzOffline.chernarusplus. Pass --vanilla-mission, or copy that folder over dist/server/mpmissions/" + MISSION + " and keep the files already there.")
        dest.mkdir(parents=True)
    for name in CHERNARUS_ONLY:
        (dest / name).unlink(missing_ok=True)
    for cluster in dest.glob(CHERNARUS_CLUSTERS):
        cluster.write_text('<?xml version="1.0" encoding="UTF-8" standalone="yes" ?>\n<map>\n</map>\n', encoding="utf-8")
    (dest / "mapgroupdirt.xml").write_text('<?xml version="1.0" encoding="UTF-8" standalone="yes" ?>\n<map>\n</map>\n', encoding="utf-8")
    (dest / "cfgundergroundtriggers.json").write_text('{\n    "Triggers": []\n}\n', encoding="utf-8")
    for entry in list(dest.iterdir()):
        if entry.name.lower() == "cfgeffectarea.json":
            entry.unlink()
    overlay_mission(dest)

    extra = json.loads((ROOT / "mission" / MISSION / "cfggameplay.worldsdata.json").read_text(encoding="utf-8"))
    gameplay = dest / "cfggameplay.json"
    if gameplay.exists():
        data = json.loads(gameplay.read_text(encoding="utf-8"))
    else:
        data = {}
        warnings.append("No cfggameplay.json in the vanilla mission; wrote one with only the Aotearoa settings.")
    merged = data
    for key, value in extra.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key].update(value)
        else:
            merged[key] = value
    gameplay.write_text(json.dumps(merged, indent=4) + "\n", encoding="utf-8")
    return warnings


def write_server(server: Path) -> None:
    server.mkdir(parents=True, exist_ok=True)
    (server / "serverDZ.cfg").write_text(f"""hostname = "Aotearoa 1024";
password = "";
passwordAdmin = "CHANGE_ME";
description = "Aotearoa test world, 1024 heightmap, 25.6 km";
maxPlayers = 8;
verifySignatures = 0;
forceSameBuild = 1;
disableVoN = 0;
vonCodecQuality = 20;
disable3rdPerson = 0;
disableCrosshair = 0;
disablePersonalLight = 1;
lightingConfig = 0;
serverTime = "SystemTime";
serverTimeAcceleration = 4;
serverNightTimeAcceleration = 8;
serverTimePersistent = 0;
guaranteedUpdates = 1;
loginQueueConcurrentPlayers = 5;
loginQueueMaxPlayers = 500;
instanceId = 1;
storageAutoFix = 1;
enableCfgGameplayFile = 1;
enableWhitelist = 0;

class Missions
{{
	class DayZ
	{{
		template = "{MISSION}";
	}};
}};
""", encoding="utf-8")
    (server / "start_server.bat").write_text(
        "@echo off\r\n"
        "rem Put this next to DayZServer_x64.exe, with @Aotearoa1024 in the server folder.\r\n"
        "set SERVER_PORT=2302\r\n"
        ":start\r\n"
        "echo starting Aotearoa 1024\r\n"
        'start "Aotearoa 1024" /min /wait DayZServer_x64.exe -config=serverDZ.cfg -port=%SERVER_PORT% "-mod=@Aotearoa1024" -profiles=profiles -cpuCount=4 -dologs -adminlog -freezecheck\r\n'
        "timeout /t 10\r\n"
        "goto start\r\n",
        encoding="utf-8",
    )


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tools", type=Path)
    ap.add_argument("--vanilla-mission", type=Path)
    ap.add_argument("--out", type=Path, default=ROOT / "dist")
    ap.add_argument("--skip-pbo", action="store_true")
    args = ap.parse_args()

    out = args.out
    mod_dir = out / MOD
    if not args.skip_pbo:
        tools = find_tools(args.tools)
        if tools is None:
            sys.exit('Can\'t find DayZ Tools. Pass --tools "C:\\\\...\\\\DayZ Tools".')
        print(f"DayZ Tools: {tools}")
        print("[1/3] Branding images to .paa")
        convert_branding(tools)
        print("[2/3] Pack the world")
        pack_pbo(tools, mod_dir / "addons")
        shutil.copy2(ROOT / "mod.cpp", mod_dir / "mod.cpp")
    print("[3/3] Mission and server folder")
    mission = out / "server" / "mpmissions" / MISSION
    warnings = build_mission(mission, find_vanilla(args.vanilla_mission))
    write_server(out / "server")
    for warning in warnings:
        print(" ", warning)
    print(f"Done. Copy {mod_dir} and {out / 'server'} next to DayZServer_x64.exe.")
    print("Clients launch with -mod=@Aotearoa1024 and connect to the aotearoa1024 world.")


if __name__ == "__main__":
    main()
