"""Mods: folders under mods/ that non-matching builds add to foresta.rel.

See mods/README.md for what a mod folder holds. configure.py calls scan() to
find the mods and their sources; the generated build step runs this file to
write the rows of the villagers that villager.json files add, which the
game's tables include.
"""

from __future__ import annotations

import argparse
import json
import math
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, NoReturn

NAME_PATTERN = re.compile(r"[a-z][a-z0-9_]*")
VILLAGER_FILE = "villager.json"
# Must match MOD_VILLAGER_SLOT_MAX in include/m_name_table.h.
SLOT_MAX = 17
# The original villagers' count, the index of slot 0 (MOD_VILLAGER_IDX_START).
SLOT_START = 236
# The villagers a new town starts with (mNpc_LOOKS_NUM, which m_npc.c checks
# the starters against).
NEW_TOWN_VILLAGERS = 6
SYMBOL_PATTERN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
# A C constant expression: names, numbers, operators, and parentheses.
VALUE_PATTERN = re.compile(r"[A-Za-z0-9_.+\-*/%()|&<>~^ ]+")
# The characters besides ASCII letters and digits that the game draws as
# themselves (include/m_font.h).
TEXT_PUNCTUATION = " !\"%&'(),-.:<=>?@_"
NAME_LEN = 8  # ANIMAL_NAME_LEN
CATCHPHRASE_LEN = 10  # ANIMAL_CATCHPHRASE_LEN
EYE_NUM = 8  # aNPC_EYE_TEX_NUM
MOUTH_NUM = 6  # aNPC_MOUTH_TEX_NUM

PERSONALITIES = {
    "normal": "mNpc_LOOKS_GIRL",
    "peppy": "mNpc_LOOKS_KO_GIRL",
    "lazy": "mNpc_LOOKS_BOY",
    "jock": "mNpc_LOOKS_SPORT_MAN",
    "cranky": "mNpc_LOOKS_GRIM_MAN",
    "snooty": "mNpc_LOOKS_NANIWA_LADY",
}
# No islanders: the island's tables are fixed.
GROWS = {
    "starter": "mNpc_GROW_STARTER",
    "move_in": "mNpc_GROW_MOVE_IN",
    "never": "mNpc_GROW_NEVER",
}

# The generated file's sections besides EXTERNS (the declarations the draw
# rows need): one per table that includes the file.
TABLE_SECTIONS = ["DRAW", "LOOKS", "DEFAULT", "GROW", "HOUSE", "NAME", "CATCHPHRASE"]
VILLAGER_FIELDS = ["slot", "name", "catchphrase", "personality", "grow", "default", "house", "draw"]
# The fields of the game's row structs, in order.
# mNpc_Default_Data_c, without catchphrase_str_idx, which the build fills in
DEFAULT_FIELDS = ["cloth", "umbrella"]
# mNpc_NpcHouseData_c
HOUSE_FIELDS = ["type", "palette", "wall_id", "floor_id", "main_layer_id", "secondary_layer_id"]
# aNPC_draw_data_c
DRAW_FIELDS = [
    "model_bank",
    "texture_bank",
    "model_skeleton",
    "tex_data",
    "scale",
    "talk_type",
    "species_sub_idx",
    "umbrella_type",
    "eye_height",
    "_5F",
    "_60",
    "voice_type",
    "col_radius",
    "col_height",
    "accessory_type",
    "accessory_joint",
]
# aNPC_draw_tex_data_c
TEX_FIELDS = ["texture", "palette", "eye_texture", "mouth_texture", "_40", "_44", "_48"]

# A slot below the highest used one that no mod takes: a villager drawn as
# the first test villager, who never moves in.
PLACEHOLDER: dict[str, Any] = {
    "name": "unused",
    "catchphrase": "unused",
    "personality": "lazy",
    "grow": "never",
    "default": {"cloth": "ITM_CLOTH244", "umbrella": 1},
    "house": {
        "type": 1,
        "palette": 2,
        "wall_id": "ITM_WALL39",
        "floor_id": "ITM_CARPET41",
        "main_layer_id": 0,
        "secondary_layer_id": 0,
    },
    "draw": {
        "model_bank": "ACTOR_OBJ_BANK_148",
        "texture_bank": "ACTOR_OBJ_BANK_153",
        "model_skeleton": "cKF_bs_r_chn_1",
        "tex_data": {
            "texture": "chn_1_tmem_txt",
            "palette": "chn_1_pal",
            "eye_texture": [f"chn_1_eye{k}_TA_tex_txt" for k in range(1, EYE_NUM + 1)],
            "mouth_texture": [None] * MOUTH_NUM,
            "_40": 0,
            "_44": 0,
            "_48": 0,
        },
        "scale": 0.009999999776482582,
        "talk_type": 1,
        "species_sub_idx": 4,
        "umbrella_type": 1,
        "eye_height": 35,
        "_5F": 0,
        "_60": 0,
        "voice_type": 1,
        "col_radius": 20,
        "col_height": 30,
        "accessory_type": -1,
        "accessory_joint": -1,
    },
}


@dataclass(frozen=True)
class Villager:
    """A villager's rows in the game's tables, as C."""

    slot: int
    # The declarations its draw row needs.
    externs: list[str]
    # Its row in each table, by section.
    rows: dict[str, str]


@dataclass(frozen=True)
class Mod:
    name: str
    path: Path
    sources: list[Path]
    villager: Villager | None


def scan(mods_dir: Path) -> list[Mod]:
    """Every mod folder in mods_dir, sorted by name, skipping hidden ones (a
    tool's folder while it writes one). Exits on an invalid mod."""
    if not mods_dir.is_dir():
        return []
    mods = [
        _read_mod(path)
        for path in sorted(mods_dir.iterdir())
        if path.is_dir() and not path.name.startswith(".")
    ]
    _check_slots(mods)
    return mods


def _check_slots(mods: list[Mod]) -> None:
    taken: dict[int, str] = {}
    for mod in mods:
        if mod.villager is None:
            continue
        slot = mod.villager.slot
        if slot in taken:
            raise SystemExit(f"mods: {mod.name} and {taken[slot]} both use villager slot {slot}")
        taken[slot] = mod.name


def villager_num(mods: list[Mod]) -> int:
    """The villager slots the mods span: one past the highest used."""
    return max((mod.villager.slot + 1 for mod in mods if mod.villager), default=0)


def villager_files(mods: list[Mod]) -> list[Path]:
    return [mod.path / VILLAGER_FILE for mod in mods if mod.villager]


def starters(items: str, mods: list[Mod]) -> tuple[list[int], list[Path]]:
    """The villager indices that configure's --starters names, in order: each
    comma-separated item is an index or the name of a mod with a villager.
    Also returns the villager files of the mods it names, whose slots the
    indices depend on. Raises ValueError naming the item at fault."""
    by_name = {mod.name: mod for mod in mods}
    mod_indices = {SLOT_START + mod.villager.slot: mod for mod in mods if mod.villager}
    indices: list[int] = []
    files: list[Path] = []
    for item in items.split(","):
        item = item.strip()
        if re.fullmatch(r"[0-9]+", item):
            index = int(item)
            if index >= SLOT_START and index not in mod_indices:
                in_use = ", ".join(str(i) for i in sorted(mod_indices))
                mod_villagers = f"mod villagers are {in_use}" if in_use else "no mod has a villager"
                raise ValueError(
                    f"{item}: no villager has index {index}; the original villagers are "
                    f"0 to {SLOT_START - 1}, and {mod_villagers}"
                )
            mod = mod_indices.get(index)
        elif item in by_name:
            mod = by_name[item]
            if mod.villager is None:
                raise ValueError(f"{item}: mod {item} has no {VILLAGER_FILE}")
            index = SLOT_START + mod.villager.slot
        elif NAME_PATTERN.fullmatch(item):
            raise ValueError(f"{item}: no mod named {item} in mods/")
        else:
            raise ValueError(f"{item!r} is neither a villager index nor a mod name")
        if index in indices:
            raise ValueError(f"{item}: names villager {index} again")
        indices.append(index)
        if mod is not None:
            files.append(mod.path / VILLAGER_FILE)
    if len(indices) > NEW_TOWN_VILLAGERS:
        raise ValueError(f"names {len(indices)} villagers, but a new town starts with {NEW_TOWN_VILLAGERS}")
    return indices, files


def registry(mods: list[Mod]) -> str:
    """Every villager slot's rows, in slot order, in one section per table."""
    by_slot = {
        mod.villager.slot: ((mod.path / VILLAGER_FILE).as_posix(), mod.villager)
        for mod in mods
        if mod.villager
    }
    villagers = [
        by_slot.get(slot) or ("unused", _villager(Path(__file__), {**PLACEHOLDER, "slot": slot}))
        for slot in range(villager_num(mods))
    ]
    externs = dict.fromkeys(d for _, v in villagers for d in v.externs)
    out = "/* Generated by tools/mods.py from mods/. */\n"
    out += "#if defined(MOD_SECTION_EXTERNS)\n" + "".join(f"{d}\n" for d in externs)
    for section in TABLE_SECTIONS:
        out += f"#elif defined(MOD_SECTION_{section})\n"
        for source, v in villagers:
            out += f"    /* slot {v.slot}: {source} */\n    {v.rows[section]},\n"
    return out + "#endif\n"


def _read_mod(path: Path) -> Mod:
    name = path.name
    if not NAME_PATTERN.fullmatch(name):
        raise SystemExit(f"mods: folder name {name!r} must match {NAME_PATTERN.pattern}")
    sources = sorted(path.glob("*.c"))
    file = path / VILLAGER_FILE
    villager = _read_villager(file) if file.is_file() else None
    if not sources and villager is None:
        raise SystemExit(f"mods: {path} has no .c files and no {VILLAGER_FILE}")
    return Mod(name=name, path=path, sources=sources, villager=villager)


def _read_villager(file: Path) -> Villager:
    def unique(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        keys = [k for k, _ in pairs]
        repeated = sorted({k for k in keys if keys.count(k) > 1})
        if repeated:
            raise SystemExit(f"mods: {file}: has {', '.join(repeated)} more than once in an object")
        return dict(pairs)

    try:
        data = json.loads(file.read_text(encoding="utf-8"), object_pairs_hook=unique)
    except (OSError, ValueError) as e:  # JSON, UTF-8, and read errors
        raise SystemExit(f"mods: {file}: can't be read as JSON: {e}")
    return _villager(file, data)


def _villager(file: Path, data: Any) -> Villager:
    """The villager a villager file's data describes. Exits naming the field
    if the data is invalid."""

    def fail(where: str, problem: str) -> NoReturn:
        raise SystemExit(f"mods: {file}: {where} {problem}")

    def fields(where: str, value: Any, keys: list[str], *, optional: tuple[str, ...] = ()) -> dict[str, Any]:
        if not isinstance(value, dict):
            fail(where, "must be an object")
        missing = [k for k in keys if k not in value]
        if missing:
            fail(where, f"lacks {', '.join(missing)}")
        unknown = [k for k in value if k not in keys and k not in optional]
        if unknown:
            fail(where, f"has unknown fields {', '.join(unknown)}")
        return value

    def symbol(where: str, value: Any) -> str:
        if not isinstance(value, str) or not SYMBOL_PATTERN.fullmatch(value) or value == "NULL":
            fail(where, "must be the name of a C symbol")
        return value

    def symbols(where: str, value: Any, count: int) -> list[str | None]:
        if not isinstance(value, list) or len(value) != count:
            fail(where, f"must be a list of {count} C symbol names or nulls")
        return [None if v is None else symbol(f"{where}[{i}]", v) for i, v in enumerate(value)]

    def c_value(where: str, value: Any) -> str:
        if isinstance(value, int) and not isinstance(value, bool):
            return str(value)
        if isinstance(value, float) and math.isfinite(value):
            return repr(value)
        if (
            isinstance(value, str)
            and value.strip()
            and VALUE_PATTERN.fullmatch(value)
            and "//" not in value
            and "/*" not in value
        ):
            return value
        fail(where, "must be a finite number, or a C constant expression in a string")

    def values(where: str, obj: dict[str, Any], keys: list[str]) -> str:
        return ", ".join(c_value(f"{where}.{k}", obj[k]) for k in keys)

    def text(where: str, value: Any, length: int) -> bytes:
        if not isinstance(value, str):
            fail(where, "must be a string")
        if not value.strip():
            fail(where, "is blank")
        bad = [c for c in value if not (c.isascii() and c.isalnum()) and c not in TEXT_PUNCTUATION]
        if bad:
            fail(where, f"has {bad[0]!r}, which the game shows as another character")
        if len(value) > length:
            fail(where, f"{value!r} is longer than the game's {length} characters")
        return value.ljust(length).encode("ascii")

    def choice(where: str, value: Any, choices: dict[str, str]) -> str:
        if not isinstance(value, str) or value not in choices:
            fail(where, f"must be one of {', '.join(choices)}")
        return choices[value]

    top = fields("the file", data, VILLAGER_FIELDS, optional=("comment",))
    if not isinstance(top.get("comment", ""), str):
        fail("comment", "must be a string")
    slot = top["slot"]
    if isinstance(slot, bool) or not isinstance(slot, int) or not 0 <= slot < SLOT_MAX:
        fail("slot", f"must be a number from 0 to {SLOT_MAX - 1}")
    default = fields("default", top["default"], DEFAULT_FIELDS)
    house = fields("house", top["house"], HOUSE_FIELDS)
    draw = fields("draw", top["draw"], DRAW_FIELDS)
    tex = fields("draw.tex_data", draw["tex_data"], TEX_FIELDS)

    skeleton = symbol("draw.model_skeleton", draw["model_skeleton"])
    texture = symbol("draw.tex_data.texture", tex["texture"])
    palette = symbol("draw.tex_data.palette", tex["palette"])
    eyes = symbols("draw.tex_data.eye_texture", tex["eye_texture"], EYE_NUM)
    mouths = symbols("draw.tex_data.mouth_texture", tex["mouth_texture"], MOUTH_NUM)
    images = [texture, *(s for s in eyes + mouths if s is not None)]
    externs = [
        f"extern cKF_Skeleton_R_c {skeleton};",
        f"extern unsigned short {palette}[];",
        *(f"extern unsigned char {s}[];" for s in dict.fromkeys(images)),
    ]

    def pointers(names: list[str | None]) -> str:
        return ", ".join(n or "NULL" for n in names)

    def text_row(text: bytes) -> str:
        return "{ " + ", ".join(f"0x{c:02X}" for c in text) + " }"

    tail = DRAW_FIELDS[DRAW_FIELDS.index("tex_data") + 1 :]
    draw_row = (
        "{\n"
        f"        {values('draw', draw, ['model_bank', 'texture_bank'])},\n"
        f"        &{skeleton},\n"
        f"        {{ {texture}, {palette}, {{ {pointers(eyes)} }}, {{ {pointers(mouths)} }}, "
        f"{values('draw.tex_data', tex, TEX_FIELDS[4:])} }},\n"
        f"        {values('draw', draw, tail)},\n"
        "    }"
    )
    cloth = c_value("default.cloth", default["cloth"])
    umbrella = c_value("default.umbrella", default["umbrella"])
    rows = {
        "DRAW": draw_row,
        "LOOKS": choice("personality", top["personality"], PERSONALITIES),
        "DEFAULT": f"{{ {cloth}, MOD_CATCHPHRASE_STR_START + {slot}, {umbrella} }}",
        "GROW": choice("grow", top["grow"], GROWS),
        "HOUSE": f"{{ {values('house', house, HOUSE_FIELDS)} }}",
        "NAME": text_row(text("name", top["name"], NAME_LEN)),
        "CATCHPHRASE": text_row(text("catchphrase", top["catchphrase"], CATCHPHRASE_LEN)),
    }
    return Villager(slot=slot, externs=externs, rows=rows)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Write the rows of the villagers that villager.json files add.",
        allow_abbrev=False,
    )
    parser.add_argument(
        "--villager-num",
        type=int,
        required=True,
        help="the villager slot count configure.py built the game's tables for",
    )
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "villagers",
        type=Path,
        nargs="*",
        help="each mod's villager.json, as configure.py found them",
    )
    args = parser.parse_args()
    mods = [_read_mod(path.parent) for path in args.villagers]
    _check_slots(mods)
    if villager_num(mods) != args.villager_num:
        raise SystemExit("mods: the villager slots changed since configure.py ran; run it again")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(registry(mods), encoding="utf-8")


if __name__ == "__main__":
    main()
