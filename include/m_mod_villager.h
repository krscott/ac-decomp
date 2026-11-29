#ifndef M_MOD_VILLAGER_H
#define M_MOD_VILLAGER_H

#include "types.h"
#include "m_name_table.h"
#include "m_npc.h"
#include "m_string.h"
#include "m_lib.h"
#include "libultra/libultra.h"

/* Villagers added by mods (see mods/README.md). The original game loads
 * villager names and catchphrases from the disc; mod villagers' come from
 * these compiled tables, indexed by slot. */

#if MOD_VILLAGER_NUM > 0

/* A mod villager's catchphrase_str_idx: string numbers past the disc's that
 * mString_Load_StringFromRom serves from mod_villager_catchphrase_tbl. */
#define MOD_CATCHPHRASE_STR_START mString_MAX_STR
#define MOD_CATCHPHRASE_STR(slot) (MOD_CATCHPHRASE_STR_START + (slot))

extern u8 mod_villager_name_tbl[MOD_VILLAGER_NUM][ANIMAL_NAME_LEN];
extern u8 mod_villager_catchphrase_tbl[MOD_VILLAGER_NUM][ANIMAL_CATCHPHRASE_LEN];

#endif

#endif
