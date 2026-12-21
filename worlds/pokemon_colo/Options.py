from dataclasses import dataclass

from Options import DefaultOnToggle, Toggle, Choice, NamedRange, PerGameCommonOptions, Visibility
from worlds.ladx.Options import DefaultOffToggle

class Goal(Choice):
    """
    Sets the endgoal of the game (Only up to Dakim is supported at this time)
    Miror B - Defeat Miror B in the Pyrite Cave arena
    Dakim - Defeat Dakim in Mt. Battle on the first visit
    Venus - Defeat Venus in the Under Station (Unsupported)
    Ein - Defeat Ein in Cipher Lab (Unsupported)
    Evice - Default vanilla goal, defeat Evice in Tower Colosseum (Unsupported)
    Snagem Hideout - Defeat Gonzap in the Snagem Hideout (Unsupported)
    Purify All Pokemon - Purify every Shadow Pokemon (Unsupported)
    Mt. Battle - Clear the Mt. Battle mode from the main menu (battle 100) (Unsupported)
    """
    display_name = "Goal"
    option_mirorb = 0
    option_dakim = 1
    option_venus = 2
    option_ein = 3
    option_evice = 4
    option_snagem_hideout = 5
    option_purify_all_pokemon = 6
    option_mt_battle = 7
    default = 1 # Currently the farthest available option

class RealgamTowerUnlock(Choice):
    """When to turn the Construction Site into Realgam Tower (NOT IMPLEMENTED)"""
    display_name = "Unlock Realgam Tower"
    option_vanilla = 0
    option_purify_amount = 1
    default = 0 # Follow vanilla condition
    visibility = Visibility.none

class PurifyUnlockAmount(NamedRange):
    """Sets the amount of Pokémon needed to purify to unlock Realgam Tower, if Purify Amount is selected. Ignored otherwise (NOT IMPLEMENTED)"""
    display_name = "Purify Amount"
    range_start = 0
    range_end = 38
    special_range_names = {
        "normal": 26,
        "extreme": 38,
    }
    default = 26
    visibility = Visibility.none

class RuiUnlock(Choice):
    """
    Choose how to get Rui. (NOT IMPLEMENTED)
    Auto - Start with Rui
    Sphere 1 - Puts Rui in sphere 1 guarenteed (may still require a restart, but not as severley punishing as Multiworld)
    Multiworld - Puts Rui randomly in the multiworld (may require restarting the file once gotten, depending on what sphere) (Not currently available)
    """
    display_name = "Rui Unlock"
    option_auto = 0
    option_sphere_1 = 1
    #option_multiworld = 2
    default = 1
    visibility = Visibility.none

class ShadowPokemonAsItems(DefaultOnToggle):
    """Get Shadow Pokemon as items in the multiworld instead of from captures, freeing their checks to be something else (If off, currently still puts pokemon in the multiworld) (NOT IMPLEMENTED)"""
    display_name = "Put Shadow Pokemon in Multiworld"
    visibility = Visibility.none

class PhenacStarterChoice(Choice):
    """Sets which one of the trainers will be considered in logic at Phenac at the start of the game. Will not add the others unless doing a goal that is not Evice
    Warning: This will put capturing this starter and defeating the coresponding trainer in logic at Phenac City."""
    display_name = "Phenac Johto Starter"
    option_bayleaf = 0
    option_quilava = 1
    option_croconaw = 2

class PostgameShadowPokemon(Toggle):
    """Chooses if the post-game Shadow Pokemon are in the multiworld. Is ignored if the goal is set to Purify All Pokemon (NOT IMPLEMENTED)"""
    display_name = "Add Post-Game Shadow Pokemon"
    visibility = Visibility.none

class Difficulty(Choice):
    """Sets the primary difficulty (modifies enemy levels by a percentage)
    (Not fully implemented, only modifies Willie Phenac Colosseum, and all shadow Pokémon trainers not counting the goal boss currently)
    Easy reduces levels by 10%, normal is the base game, hard increases levels by 10%, extreme increases levels by 15%"""
    display_name = "Difficulty"
    option_easy = 0
    option_normal = 1
    option_hard = 2
    option_extreme = 3
    alias_beginner = 0 # Same as easy
    alias_standard = 1 # Same as normal
    default = 1

class AddMtBattle(Toggle):
    """Adds Mt. Battle to list of locations. This will add 100 locations, and is done from the option in the main menu. (NOT IMPLEMENTED)"""
    display_name = "Add Mt. Battle"
    visibility = Visibility.none

class MirakleB(Toggle):
    """Adds Mirakle B to the list of locations to be checked. Ignored if goal is Miror B."""
    display_name = "Mirakle B Fight"

class Rematches(DefaultOffToggle):
    """Add rematches with trainers to the list of locations to be checked"""
    display_name = "Rematches"

class ColosseumSanity(Choice):
    """Enables each round of a colosseum to be a location to check. (NOT IMPLEMENTED)
    Off: Turns the setting off, disables all colosseum round items, and all colosseum battles/completes. Pyrite Colosseum Round 0 is always included as it is part of the story.
    Not Restricted: Enables Phenac, Pyrite, Under and Deep colosseums, but does not restrict colosseum rounds behind items
    Restricted: Same as above, but adds in the round restriction items for all colosseums"""
    display_name = "ColosseumSanity"
    option_off = 0
    option_not_restricted = 1
    option_restricted = 2
    default = 1
    visibility = Visibility.none

class Randomizer(DefaultOffToggle):
    """Chooses if to randomize Pokemon in the game"""
    display_name = "Randomize Pokemon"
    visibility = Visibility.none

class ExpModifier(NamedRange):
    """Chooses what to make the EXP multiplier. Higher value is more, lower is less. Default is 1 (NOT FULLY IMPLEMENTED)"""
    display_name = "EXP Modifer"
    range_start = 0.25
    range_end = 4
    default = 1
    special_range_names = {
        "hard": 0.5,
        "easy": 2,
    }
    visibility = Visibility.none

class RegionUnlockSetting(Choice):
    """Chooses how to unlock different cities/towns in the game. Either a progressive setting, or direct unlocks (like Agate Unlock).
    Warning: Direct may softlock the game in an unexpected way currently. Progressive may as well, but less likely."""
    display_name = "Region Unlock Setting"
    option_progressive = 0
    option_direct = 1
    default = 0

#class PurifyAmountLocations
# Makes every 5 or 10 purify a location

@dataclass
class ColosseumOptions(PerGameCommonOptions):
    goal: Goal
    realgam_tower_unlock: RealgamTowerUnlock
    purify_unlock_amount: PurifyUnlockAmount
    shadow_pokemon_as_items: ShadowPokemonAsItems
    phenac_starter_choice: PhenacStarterChoice
    postgame_shadow_pokemon: PostgameShadowPokemon
    difficulty: Difficulty
    add_mt_battle: AddMtBattle
    mirakle_b: MirakleB
    rui_unlock: RuiUnlock
    colosseum_sanity: ColosseumSanity
    rematches: Rematches
    randomizer: Randomizer
    expmodifier: ExpModifier
    region_unlock_setting: RegionUnlockSetting
