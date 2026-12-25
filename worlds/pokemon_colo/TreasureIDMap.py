import enum
from .Strings import Locations

class Chests(enum.Enum):
    C1 = (Locations.Chests.phenac_chest_1, 1)
    C2 = (Locations.Misc.jail_key, 2)
    C3 = (Locations.Misc.ein_file_h, 3)
    # C4 = Windmill
    C5 = (Locations.Chests.pyrite_building_chest_3, 5)
    C6 = (Locations.Chests.pyrite_building_chest_1, 6)
    C7 = (Locations.Chests.pyrite_building_chest_2, 7)
    C8 = (Locations.Misc.ein_file_s, 8)
    C9 = (Locations.Chests.pyrite_cave_chest_1, 9)
    C10 = (Locations.Chests.pyrite_cave_chest_2, 10)
    C11 = (Locations.Chests.pyrite_cave_chest_3, 11)
    C12 = (Locations.Chests.pyrite_cave_chest_4, 12)
    C13 = (Locations.Chests.pyrite_cave_chest_11, 13)
    C14 = (Locations.Chests.pyrite_cave_chest_5, 14)
    C15 = (Locations.Chests.pyrite_cave_chest_7, 15)
    C16 = (Locations.Chests.pyrite_cave_chest_6, 16)
    C17 = (Locations.Chests.pyrite_cave_chest_8, 17)
    C18 = (Locations.Chests.pyrite_cave_chest_10, 18, 1)
    C19 = (Locations.Misc.ein_file_h, 19)
    C20 = (Locations.Chests.agate_chest_1, 20, 1)
    C21 = (Locations.Chests.agate_chest_2, 21, 1)
    C42 = (Locations.Chests.agate_chest_3, 42, 1)
    C43 = (Locations.Chests.agate_chest_4, 43, 1)
    C47 = (Locations.Misc.f_disk, 47, 2)
    C56 = (Locations.Chests.pyrite_cave_chest_9, 56, 1)
    C60 = (Locations.Misc.tm46, 60)


    def __init__(self, entry: str, c_id: int, boss_region: int = 0, script_item = False) -> None:
        self.location = entry
        self.id = c_id
        self.boss_region = boss_region
        self.is_chest = not script_item # To be able to prevent duplicate items for any item the game and client gives (prevents client)