# List to randomize/modify trainer pokemon data

import enum
from .Strings import Locations

class TrainerList(enum.Enum):
    WILLIE_1 = (238, 2, Locations.Trainers.willie)
    # More trainers here
    FLITZ = (3543, 2, Locations.ColosseumTrainers.phenac_r1_1)
    GREB = (3550, 2, Locations.ColosseumTrainers.phenac_r1_2)
    ADEL = (3557, 2, Locations.ColosseumTrainers.phenac_r1_3)
    REWN = (3564, 3, Locations.ColosseumTrainers.phenac_r1_4)
    LANG = (3571, 2, Locations.ColosseumTrainers.phenac_r2_1)
    BILAL = (3578, 2, Locations.ColosseumTrainers.phenac_r2_2)
    ORIS = (3585, 2 , Locations.ColosseumTrainers.phenac_r2_3)
    BUNA = (3592, 3, Locations.ColosseumTrainers.phenac_r2_4)
    RIMA = (3599, 2, Locations.ColosseumTrainers.phenac_r3_1)
    VARL = (3606, 2, Locations.ColosseumTrainers.phenac_r3_2)
    EMIA = (3613, 2, Locations.ColosseumTrainers.phenac_r3_3)
    HOLEN = (3620, 3, Locations.ColosseumTrainers.phenac_r3_4)
    HARL = (3627, 2, Locations.ColosseumTrainers.phenac_r4_1)
    BRIN = (3634, 2, Locations.ColosseumTrainers.phenac_r4_2)
    TOCK = (3641, 2, Locations.ColosseumTrainers.phenac_r4_3)
    GLAIS = (3648, 3, Locations.ColosseumTrainers.phenac_r4_4)
    def __init__(self, first_pokemon: int, pokemon_amount: int, debug_str: str, boss_region: int = 0, shadow_loc: int = -1) -> None:
        self.first_pokemon = first_pokemon
        self.pokemon_amount = pokemon_amount
        self.debug_str = debug_str
        self.boss_region = boss_region
        self.shadow_loc = shadow_loc