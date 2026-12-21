import math
import random

from worlds.pokemon_colo.iso_helper.IsoPokemonDefinitions.Pokemon import Pokemon
from worlds.pokemon_colo.iso_helper.fsys_helper.FsysFileEntry import REL, DataReadHelper
from worlds.pokemon_colo.Options import Difficulty, Randomizer

POKEMON_SLOT_OFFSET = 0x50
NEXT_MOVE_OFFSET = 0xA
START_OFFSET = 0x9FE28
EASY_DIFFICULTY_MODIFIER = 0.9
HARD_DIFFICULTY_MODIFIER = 1.1
EXTREME_DIFFICULTY_MODIFIER = 1.15

class Offsets:
    class ByteStats:
        hp = 0x0
        atk = 0x1
        _def = 0x2
        spatk = 0x3
        spdef = 0x4
        spd = 0x5
    class Stats:
        hp = 0x0
        atk = 0x2
        _def = 0x4
        spatk = 0x6
        spdef = 0x8
        spd = 0x10
    class Move:
        pp = 0x4 # Usually just 0
        move = 0x6
    class Vars:
        ability = 0x0
        gender = 0x1
        nature = 0x2
        shadowId = 0x3
        level = 0x4 # 1 byte
        aiRole = 0x6
        happiness = 0x8
        speciesId = 0xA
        pokeball = 0xC # What ball it comes out of (2 bytes)
        heldItemId = 0x10
        nameId = 0x14 # 4 bytes
        ivs = 0x1C # User ByteStats with this
        evs = 0x22 # Use Stats with this
        moveArrayStart = 0x30

class TrainerPokemon:
    """
    Internal representation of a Trainer's Pokemon. Functions may return false if fails (out of bounds for the trainer mostly)
    """
    
    pokemon_ids = []
    first_index = 0

    def __init__(self, first_index: int, rel_entry: REL):
        self.first_index = first_index
        self.rel_entry = rel_entry

    def generation(self, slot_amount, dif: Difficulty, random_option: Randomizer, shadow_pos: int) -> bool:
        """
        Runs the generation/modifying code for trainers based on AP world settings.
        Returns false only if the slotAmount is out of range

        :param slot_amount: The total amount of slots for the given trainer (max: 6 min: 2)
        :param dif: The Difficulty Options class
        :param random_option: The Randomizer Options class
        :param shadow_pos: The position of the shadow pokemon on the team, relative to first_index (-1 means no shadow)
        """
        if slot_amount > 6 or slot_amount < 2:
            return False
        level_mod = 0.0
        if dif == Difficulty.option_easy:
            level_mod = EASY_DIFFICULTY_MODIFIER # Downward adjustment
        elif dif == Difficulty.option_hard:
            level_mod = HARD_DIFFICULTY_MODIFIER
        elif dif == Difficulty.option_extreme:
            level_mod = EXTREME_DIFFICULTY_MODIFIER
        for i in range(0, slot_amount):
            self.modify_slot_start(i, level_mod, random_option, i==shadow_pos)
        return True

    def modify_slot_start(self, slot_num, level_mod: float, random_option: Randomizer, is_shadow: bool):
        """
        Will modify opponent trainer's slots. Will do nothing if above the max amount it normally has.
        """
        slot_offset = START_OFFSET + (POKEMON_SLOT_OFFSET * self.first_index) + (POKEMON_SLOT_OFFSET * slot_num)
        used = DataReadHelper.int_from_bytes(self.rel_entry.data, slot_offset + Offsets.Vars.speciesId, 2) != 0
        if used:
            self.modify_slot(slot_offset, level_mod, random_option, is_shadow)

    def modify_slot(self, slot_offset, level_mod: float, random_option: Randomizer, is_shadow: bool): # To modify a slot
        if random_option:
            DataReadHelper.write_int_to_bytes(self.rel_entry.data, slot_offset + Offsets.Vars.speciesId, random.choice(self.pokemon_ids), 2)
        if level_mod != 0.0:
            tmp_level = DataReadHelper.int_from_bytes(self.rel_entry.data, slot_offset + Offsets.Vars.level, 1)
            new_level = math.floor(tmp_level * level_mod)
            DataReadHelper.write_int_to_bytes(self.rel_entry.data, slot_offset + Offsets.Vars.level, new_level, 1)
        if is_shadow:
            DataReadHelper.write_int_to_bytes(self.rel_entry.data, slot_offset + Offsets.Vars.heldItemId, 0, 2)