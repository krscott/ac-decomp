# Mods

Each folder here is a mod, which non-matching builds
(`python configure.py --non-matching`) add to `foresta.rel`. Matching builds
and PAL builds ignore this folder. Adding, removing, or replacing a mod's
folder re-runs `configure.py` on the next `ninja`; after adding or removing a
file in a mod, or changing a villager's slot in place, run `configure.py`
again yourself. Changing the highest slot used rebuilds every object.

A mod folder's name must match `[a-z][a-z0-9_]*`; folders starting with `.`
are skipped. It holds any number of `.c` files, each built as its own object,
and optionally a `villager.inc` that adds one villager.

## Villagers

A mod villager gets a new villager ID instead of replacing one: the slot it
names, from 0 to 16, makes its index `238 + slot` (ID `0xE0EE + slot`). Save
files store villagers by ID, so once a save has met a villager, its mod must
stay, in the same slot. Two mods can't share a slot, and slots below the
highest one used that no mod takes become villagers who never move in.

The original game loads villager names and catchphrases from the disc; a mod
villager's come from its `villager.inc`. Its dialogue comes from its
personality, as every villager's does. It can be a starter or move in, but
not an islander, whose tables are fixed.

`villager.inc` has one line `// villager slot: N`, and one section per table
the villager needs a row in. The game's tables each include every villager's
file with one `MOD_SECTION_*` macro defined:

```c
// villager slot: 0
#if defined(MOD_SECTION_EXTERNS)
/* declarations of what the draw row below refers to */
extern cKF_Skeleton_R_c cKF_bs_r_cat_1;
extern unsigned short mod_wolfcat_pal[];
extern unsigned char mod_wolfcat_tmem_txt[];
/* ... */
#elif defined(MOD_SECTION_DRAW)
    { /* an aNPC_draw_data_c, as in src/data/npc/npc_draw_data.c */ },
#elif defined(MOD_SECTION_LOOKS)
    mNpc_LOOKS_BOY,
#elif defined(MOD_SECTION_DEFAULT)
    { ITM_CLOTH003, MOD_CATCHPHRASE_STR, 0x00 }, /* cloth, catchphrase, umbrella */
#elif defined(MOD_SECTION_GROW)
    mNpc_GROW_MOVE_IN,
#elif defined(MOD_SECTION_HOUSE)
    { 1, 2, ITM_WALL03, ITM_CARPET03, 0x0226, 0x0227 }, /* as in src/data/npc/house_list.c */
#elif defined(MOD_SECTION_NAME)
    { 0x57, 0x6F, 0x6C, 0x66, 0x63, 0x61, 0x74, 0x20 }, /* 8 characters, space-padded */
#elif defined(MOD_SECTION_CATCHPHRASE)
    { 0x72, 0x61, 0x77, 0x72, 0x20, 0x20, 0x20, 0x20, 0x20, 0x20 }, /* 10 characters */
#endif
```

The catchphrase's string number is `MOD_CATCHPHRASE_STR`, which names the
villager's own: the build defines `MOD_VILLAGER_SLOT` as its slot around its
rows. Each table section (all but `MOD_SECTION_EXTERNS`) must hold exactly one
row. The build checks that every section is there and that each table has a
row per villager, but not which villager each row came from. Names and
catchphrases use the game's character codes (`include/m_font.h`), which match
ASCII for letters, digits, and some punctuation.

A villager drawn on a new model defines the model and textures in the mod's
`.c` files. Starting their names with `mod_<mod name>` keeps them from
clashing with the game's or other mods'.
