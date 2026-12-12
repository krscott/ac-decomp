# Mods

Each folder here is a mod, which non-matching builds
(`python configure.py --non-matching`) add to `foresta.rel`. Matching builds
and PAL builds ignore this folder. Adding, removing, or replacing a mod's
folder re-runs `configure.py` on the next `ninja`; after adding or removing a
file in a mod, or changing a villager's slot in place, run `configure.py`
again yourself. Changing the highest slot used rebuilds every object.

A mod folder's name must match `[a-z][a-z0-9_]*`; folders starting with `.`
are skipped. It holds any number of `.c` files, each built as its own object,
and optionally a `villager.json` that adds one villager.

## Villagers

A mod villager gets a new villager ID instead of replacing one: its slot,
from 0 to 16, makes its index `236 + slot` (ID `0xE0EC + slot`), after the
original villagers. The game's two test villagers, who never move in, follow
the highest slot used. Save files store villagers by ID, so once a save has
met a villager, its mod must stay, in the same slot. Two mods can't share a
slot, and slots below the highest one used that no mod takes become
villagers who never move in.

The original game loads villager names and catchphrases from the disc; a mod
villager's come from its `villager.json`. Its dialogue comes from its
personality, as every villager's does. It can be a starter or move in, but
not an islander, whose tables are fixed.

`villager.json` describes the villager, and the build writes its rows into
the game's tables:

```json
{
  "comment": "optional, and ignored",
  "slot": 0,
  "name": "Wolfcat",
  "catchphrase": "rawr",
  "personality": "lazy",
  "grow": "move_in",
  "default": { "cloth": "ITM_CLOTH003", "umbrella": 0 },
  "house": {
    "type": 1, "palette": 2, "wall_id": "ITM_WALL03", "floor_id": "ITM_CARPET03",
    "main_layer_id": "0x0226", "secondary_layer_id": "0x0227"
  },
  "draw": {
    "model_bank": "ACTOR_OBJ_BANK_133",
    "texture_bank": "ACTOR_OBJ_BANK_134",
    "model_skeleton": "cKF_bs_r_mod_wolfcat",
    "tex_data": {
      "texture": "mod_wolfcat_tmem_txt",
      "palette": "mod_wolfcat_pal",
      "eye_texture": ["mod_wolfcat_eye1_TA_tex_txt", "...", "mod_wolfcat_eye8_TA_tex_txt"],
      "mouth_texture": ["mod_wolfcat_mouth1_TA_tex_txt", "...", "mod_wolfcat_mouth6_TA_tex_txt"],
      "_40": 0, "_44": 32, "_48": 128
    },
    "scale": 0.009, "talk_type": 0, "species_sub_idx": 0, "umbrella_type": 0,
    "eye_height": 33, "_5F": 0, "_60": 0, "voice_type": 3, "col_radius": 18,
    "col_height": 30, "accessory_type": -1, "accessory_joint": -1
  }
}
```

- Every field but `comment` is required.
- `name` (at most 8 characters) and `catchphrase` (at most 10) use only the
  characters the game draws as ASCII: letters, digits, space, and
  `!"%&'(),-.:<=>?@_`.
- `personality` is `normal`, `peppy`, `lazy`, `jock`, `cranky`, or `snooty`;
  `grow` is `starter`, `move_in`, or `never`.
- `default`, `house`, and `draw` hold the fields of the villager's rows in
  `npc_def_list`, `npc_house_list`, and `npc_draw_data_tbl`, named as in
  `mNpc_Default_Data_c` (without the catchphrase number, which the build fills
  in), `mNpc_NpcHouseData_c`, and `aNPC_draw_data_c`. The skeleton, palette,
  and textures are C symbol names, which the build declares; `eye_texture`
  lists 8 and `mouth_texture` 6, with `null` for none. The other fields are
  numbers, or C constant expressions in strings, such as `"0x0226"`.

`configure.py` checks every `villager.json`, and fails naming the field at
fault.

A villager drawn on a new model defines the model and textures in the mod's
`.c` files. Starting their names with `mod_<mod name>` keeps them from
clashing with the game's or other mods'.

## Starting villagers

To test villagers in the game, `--starters` names villagers that a new town
starts with:

```sh
python configure.py --non-matching --starters 12,wolfcat
```

Each comma-separated item is a villager's index or the folder name of a mod
with a `villager.json`. An original villager's index is the number in its
`NPC_<NAME>` define in `include/m_name_table.h` (`NPC_ROSIE` is
`NPC_START + 12`), or its villager ID minus `0xE000`; a mod villager's is
`236 + slot`. A new town has 6 villagers: the listed ones come first, in
order, whatever their personality or whether they normally start in a town,
and the rest are random starters, each with a personality none of the others
has. A listed islander can also end up on the island. Only new towns
change; existing saves keep their villagers.
`--starters` needs `--non-matching`, and isn't supported for PAL. To change
the list, run `configure.py` again.
