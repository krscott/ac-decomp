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

/* The catchphrase_str_idx of the mod villager in slot n is
 * MOD_CATCHPHRASE_STR_START + n: string numbers past the disc's, which
 * mString_Load_StringFromRom serves from mModVillager_catchphrase_tbl. */
#define MOD_CATCHPHRASE_STR_START mString_MAX_STR

extern u8 mModVillager_name_tbl[][ANIMAL_NAME_LEN];
extern u8 mModVillager_catchphrase_tbl[][ANIMAL_CATCHPHRASE_LEN];

#endif

#endif
