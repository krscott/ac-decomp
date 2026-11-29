#include "m_mod_villager.h"

u8 mod_villager_name_tbl[MOD_VILLAGER_NUM][ANIMAL_NAME_LEN] = {
#define MOD_SECTION_NAME
#include "mods/villagers.inc"
#undef MOD_SECTION_NAME
};

u8 mod_villager_catchphrase_tbl[MOD_VILLAGER_NUM][ANIMAL_CATCHPHRASE_LEN] = {
#define MOD_SECTION_CATCHPHRASE
#include "mods/villagers.inc"
#undef MOD_SECTION_CATCHPHRASE
};
