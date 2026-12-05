#include "m_mod_villager.h"

u8 mModVillager_name_tbl[][ANIMAL_NAME_LEN] = {
#define MOD_SECTION_NAME
#include "mods/villagers.inc"
#undef MOD_SECTION_NAME
};

u8 mModVillager_catchphrase_tbl[][ANIMAL_CATCHPHRASE_LEN] = {
#define MOD_SECTION_CATCHPHRASE
#include "mods/villagers.inc"
#undef MOD_SECTION_CATCHPHRASE
};

MOD_ASSERT_ARRAY_COUNT(mModVillager_name_tbl, MOD_VILLAGER_NUM);
MOD_ASSERT_ARRAY_COUNT(mModVillager_catchphrase_tbl, MOD_VILLAGER_NUM);
