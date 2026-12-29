# List to randomize/modify trainer pokemon data

import enum
from .Strings import Locations

class TrainerList(enum.Enum):
    WILLIE_1 = (238, 2, Locations.Trainers.willie)
    TRUDLY = (63, 3, Locations.Trainers.trudly, 0, 3)
    VERDE_1 = (112, 3, Locations.Trainers.verde, 0, 1)
    ROSSO_1 = (119, 3, Locations.Trainers.rosso, 0, 1)
    BLUNO_1 = (126, 3, Locations.Trainers.bluno, 0, 1)
    NOVER = (154, 3, Locations.Trainers.nover, 0, 1)
    DIOGO = (161, 2, Locations.Trainers.diogo, 0, 1)
    LEBA = (168, 3, Locations.Trainers.leba, 0, 1)
    DIVEL = (175, 2, Locations.Trainers.divel, 0, 1)
    VANT = (182, 3, Locations.Trainers.vant, 0, 1)
    NORE = (231, 4, Locations.Trainers.nore, 0, 1)
    CAIL = (196, 4, Locations.Trainers.cail, 0, 1)
    LON = (189, 4, Locations.Trainers.lon, 0, 1)
    REATH = (2366, 3, Locations.Trainers.reath, 0, 1)
    FERMA = (2373, 4, Locations.Trainers.ferma, 0, 1)
    DOKEN = (2380, 3, Locations.Trainers.doken, 0, 1)
    TWAN = (2415, 3, Locations.Trainers.twan, 0, 1)
    SOSH = (2429, 3, Locations.Trainers.sosh, 0, 1)
    ZALO = (2443, 4, Locations.Trainers.zalo, 0, 1)
    MIRORB_1 = (2478, 5, Locations.Trainers.mirorb, 1, 1)
    SKRUB = (2632, 4, Locations.Trainers.skrub, 1, 1)
    DAKIM_1 = (2555, 5, Locations.Trainers.dakim_1, 2, 1)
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
    def __init__(self, first_pokemon: int, pokemon_amount: int, debug_str: str, boss_region: int = 0, shadow_loc: int = 0) -> None:
        self.first_pokemon = first_pokemon
        self.pokemon_amount = pokemon_amount
        self.debug_str = debug_str
        self.boss_region = boss_region
        self.shadow_loc = shadow_loc - 1