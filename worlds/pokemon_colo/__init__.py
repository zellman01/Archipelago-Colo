import os

from worlds.AutoWorld import World, WebWorld
from worlds.LauncherComponents import Component, SuffixIdentifier, Type, components, launch_subprocess
from typing import Dict, ClassVar, List, Any
from .Options import *
from .Locations import ColosseumLocation, all_locations, set_location_options
from .Items import ColosseumItem, all_items, base_id, filler, set_items_used
from .Regions import construct_region_list
from .Rules import ColosseumRules
from .Strings import Categories, Items, Events, Locations
from .Presets import option_presets
from .client.constants import CLIENT_VERSION, AP_WORLD_VERSION_NAME
from .iso_helper.colo_rom import ColoPlayerContainer
from .PokemonList import PokemonList
from Options import OptionGroup
from BaseClasses import Region, Item, ItemClassification, Tutorial, Location
from .client.colosseum_settings import PokemonColosseumSettings

def run_client(*args):
    from .PCClient import main
    launch_subprocess(main, name="PokemonColosseumClient", args=args)

# Adds launcher for our component
components.append(
    Component("Pokemon Colosseum Client", func=run_client, component_type=Type.CLIENT, file_identifier=SuffixIdentifier(".apcolo")))

class ColosseumWeb(WebWorld):
    option_groups = [
        OptionGroup("Goal Settings", [
            Goal,
            RealgamTowerUnlock,
            PurifyUnlockAmount
        ]),
        OptionGroup("Location Settings", [
            AddMtBattle,
            MirakleB,
            ColosseumSanity
        ]),
        OptionGroup("Shadow Pokemon Settings", [
            RuiUnlock,
            ShadowPokemonAsItems,
            PhenacStarterChoice,
            PostgameShadowPokemon
        ]),
        OptionGroup("Randomization Settings", [
            Randomizer
        ])
    ]
    options_presets = option_presets
    theme = "stone"

    tutorials = [
        Tutorial(
            "Multiworld Setup Guide",
            "A guide to connect Pokemon Colosseum randomizer to an Archipelago Multiworld",
            "English",
            "setup_en.md",
            "setup/en",
            ["zellman01"],
        )
    ]

class ColosseumWorld(World):
    """In the new Orre region, a sinister organization is capturing Pokémon and misusing them. It's up to you to restore balance. Seek out all the Shadow Pokémon, snag them, and restore their spirit."""
    game = "Pokemon Colosseum"
    options_dataclass = ColosseumOptions
    options: ColosseumOptions
    item_name_to_id = {item["name"]: i + base_id for i, item in enumerate(all_items)}
    location_name_to_id = {location: i + base_id for i, location in enumerate(all_locations.keys())}
    settings: ClassVar[PokemonColosseumSettings]
    region_list: Dict[str, List[str]]
    web = ColosseumWeb()

    item_name_groups = {
        Categories.shadow_pokemon: {
            Items.Progression.makuhita,
            Items.Progression.bayleef,
            Items.Progression.quilava,
            Items.Progression.croconaw,
            Items.Progression.misdreavus,
            Items.Progression.noctowl,
            Items.Progression.flaffy,
            Items.Progression.skiploom,
            Items.Progression.quagsire,
            Items.Progression.furret,
            Items.Progression.yanma,
            Items.Progression.remoraid,
            Items.Progression.mantine,
            Items.Progression.qwilfish,
            Items.Progression.meditite,
            Items.Progression.dunsparce,
            Items.Progression.swablu,
            Items.Progression.sudowoodo,
            Items.Progression.hitmontop,
            Items.Progression.entei,
            Items.Progression.ledian,
            Items.Progression.suicune,
            Items.Progression.gligar,
            Items.Progression.stantler,
            Items.Progression.piloswine,
            Items.Progression.sneasel,
            Items.Progression.aipom,
            Items.Progression.murkrow,
            Items.Progression.forretress,
            Items.Progression.ariados,
            Items.Progression.granbull,
            Items.Progression.vibrava,
            Items.Progression.raikou,
            Items.Progression.sunflora,
            Items.Progression.delibird,
            Items.Progression.heracross,
            Items.Progression.skarmory,
            Items.Progression.miltank,
            Items.Progression.absol,
            Items.Progression.houndoom,
            Items.Progression.tropius,
            Items.Progression.metagross,
            Items.Progression.tyranitar,
            Items.Progression.smeargle,
            Items.Progression.ursaring,
            Items.Progression.shuckle,
            Items.Progression.togetic
        },
    }

    def __init__(self, multiworld, player):
        super(ColosseumWorld, self).__init__(multiworld, player)
        self.regions = None
        self.used_items = None
        self.items_created = 0
        """
        Items created outside of the create_items step
        """

    def location_count(self) -> int:
        total = 0
        for key, value in self.regions.items():
            total += len(value)
        return total

    def create_item(self, name: str) -> ColosseumItem:
        item_id = self.item_name_to_id[name]
        item_data = all_items[item_id - base_id]
        return ColosseumItem(name, item_data["classification"], item_id, self.player)

    def generate_early(self) -> None:
        self.regions = set_location_options(self.options)
        self.used_items = set_items_used(self.options)

    def create_regions(self) -> None:
        self.region_list = construct_region_list(self.options)
        for name in self.region_list.keys():
            self.multiworld.regions.append(Region(name, self.player, self.multiworld))

        for region_name, region_connections in self.region_list.items():
            region = self.get_region(region_name)
            region.add_exits(region_connections)
            region.add_locations({
                location: self.location_name_to_id[location] for location in self.regions[region_name]
            }, ColosseumLocation)

    def optioned_items(self) -> None:
        # Set item rules according to world options
        # Rui's options
        #if self.options.rui_unlock == RuiUnlock.option_auto:
        #    self.multiworld.push_precollected(self.create_item(Items.Progression.rui)) # Force Rui to be given to the player at the start
        #    self.items_created += 1
        #elif self.options.rui_unlock == RuiUnlock.option_sphere_1:
        #    self.multiworld.local_early_items[self.player][Items.Progression.rui] = 1 # Force Rui to be in sphere one, to prevent needing to restart to get early shadow pokemon capture checks
        # Goal options
        goal_item = ColosseumItem(Events.goal, ItemClassification.progression, self.item_name_to_id[Events.goal], self.player)
        win_loc: Location = None
        if self.options.goal == Goal.option_evice:
            win_loc = self.multiworld.get_location(Locations.Trainers.evice, self.player)
        if self.options.goal == Goal.option_mirorb:
            win_loc = self.multiworld.get_location(Locations.Misc.mirorb_defeated, self.player)
        if self.options.goal == Goal.option_dakim:
            win_loc = self.multiworld.get_location(Locations.Misc.dakim_defeated, self.player)
        win_loc.place_locked_item(goal_item)
        self.items_created += 1
        if self.options.shadow_pokemon_as_items == True or True: # Will always return true as option needs to currently be ignored, will be used once shadow pokemon can be items in Multiworld
           self.shadow_pokemon_event_item()
        if self.options.colosseum_sanity != ColosseumSanity.option_off:
            self.colosseum_items()
        self.unlock_items()

    def shadow_pokemon_event_item(self) -> None:
        total_created = 0
        for poke in PokemonList:
            if self.options.goal < Goal.option_snagem_hideout: # Check to see if only one of Quilava, Bayleaf or Croconaw is obtainable before goal, and if the extra shadow pokemon can be caught
                if self.options.phenac_starter_choice == PhenacStarterChoice.option_bayleaf and (poke.pokemon_name == Items.Progression.quilava or poke.pokemon_name == Items.Progression.croconaw):
                    continue
                elif self.options.phenac_starter_choice == PhenacStarterChoice.option_quilava and (poke.pokemon_name == Items.Progression.bayleaf or poke.pokemon_name == Items.Progression.croconaw):
                    continue
                elif self.options.phenac_starter_choice == PhenacStarterChoice.option_croconaw and (poke.pokemon_name == Items.Progression.bayleaf or poke.pokemon_name == Items.Progression.quilava):
                    continue
                if poke.is_postgame:
                    continue
            if self.options.goal == Goal.option_mirorb and total_created == 17:
                continue
            if self.options.goal == Goal.option_dakim and total_created == 19:
                continue
            tmp_loc = self.multiworld.get_location(poke.static_location_name, self.player)
            tmp_item = ColosseumItem(poke.pokemon_name, ItemClassification.progression, self.item_name_to_id[poke.pokemon_name], self.player)
            tmp_loc.place_locked_item(tmp_item)
            self.items_created += 1
            total_created += 1

    def colosseum_items(self) -> None:
        created_items: List[ColosseumItem] = []
        required_colo_unlock_amount = 0
        if self.options.goal <= Goal.option_dakim:
            required_colo_unlock_amount = 2
        for _ in range(required_colo_unlock_amount):
            created_items.append(self.create_item(Items.Progression.colosseum_unlock))
            self.items_created += 1
        self.multiworld.itempool += created_items

    def unlock_items(self) -> None:
        created_items: List[ColosseumItem] = []
        if self.options.region_unlock_setting == RegionUnlockSetting.option_progressive:
            required_progressive_unlock_amount = 0
            if self.options.goal == Goal.option_mirorb: required_progressive_unlock_amount = 1
            if self.options.goal == Goal.option_dakim: required_progressive_unlock_amount = 3
            for _ in range(required_progressive_unlock_amount):
                created_items.append(self.create_item(Items.Progression.region_unlock))
                self.items_created += 1
        else:
            if self.options.goal >= Goal.option_mirorb:
                created_items.append(self.create_item(Items.Progression.pyrite_unlock))
                self.items_created += 1
            if self.options.goal >= Goal.option_dakim:
                created_items.append(self.create_item(Items.Progression.agate_unlock))
                created_items.append(self.create_item(Items.Progression.mt_battle_unlock))
                self.items_created += 2
        self.multiworld.itempool += created_items


    def event_items(self) -> None:
        # Set event items
        defeat_mirorb_loc = self.multiworld.get_location(Locations.Misc.mirorb_defeated, self.player)
        mirorb_event = ColosseumItem(Items.Progression.mirorb_defeated, ItemClassification.progression,
                                     self.item_name_to_id[Items.Progression.mirorb_defeated], self.player)
        if not defeat_mirorb_loc.locked:
            defeat_mirorb_loc.place_locked_item(mirorb_event)
            self.items_created += 1

        if self.options.goal >= Goal.option_dakim:
            defeat_dakim_loc = self.multiworld.get_location(Locations.Misc.dakim_defeated, self.player)
            dakim_event = ColosseumItem(Items.Progression.dakim_defeated, ItemClassification.progression, self.item_name_to_id[Items.Progression.dakim_defeated], self.player)
            if not defeat_dakim_loc.locked: # Make sure that the location is not already locked from the goal possibly being placed in this item spot
                defeat_dakim_loc.place_locked_item(dakim_event)
                self.items_created += 1
        
            dukings_mail_read = self.multiworld.get_location(Locations.Misc.dukings_mail_read, self.player)
            dukings_mail_event = ColosseumItem(Items.Progression.dukings_mail_read, ItemClassification.progression, self.item_name_to_id[Items.Progression.dukings_mail_read], self.player)
            dukings_mail_read.place_locked_item(dukings_mail_event)
            self.items_created += 1

        if self.options.goal >= Goal.option_ein:
            dukings_second_mail_received = self.multiworld.get_location(Locations.Misc.dukings_second_mail_received, self.player)
            dukings_second_mail_event = ColosseumItem(Items.Progression.dukings_second_mail_received, ItemClassification.progression, self.item_name_to_id[Items.Progression.dukings_second_mail_received], self.player)
            dukings_second_mail_received.place_locked_item(dukings_second_mail_event)
            self.items_created += 1

    def create_items(self) -> None:
        list = self.used_items.copy()
        created_items: List[ColosseumItem] = []
        self.optioned_items()
        self.event_items()
        items_added = self.items_created
        collected_names = [item.name for item in self.multiworld.precollected_items[self.player]]

        for item in list:
            if item["name"] in collected_names:
                continue
            for _ in range(item["count"]):
                item_holder = self.create_item(item["name"])
                created_items.append(item_holder)
                items_added += 1

        loc_left = self.location_count() - items_added

        for i in range(loc_left):
            index = i % len(filler)
            filler_item = self.create_item(filler[index]["name"])
            created_items.append(filler_item)
        self.multiworld.itempool += created_items

    def set_rules(self) -> None:
        Rules.ColosseumRules(self).set_rules()

    def generate_output(self, output_directory: str) -> None:
        output_data = {
            "Seed": self.multiworld.seed,
            "Slot": self.player,
            "Name": self.player_name,
            "Goal": self.options.goal.value,
            "Difficulty": self.options.difficulty.value,
            "Randomizer": self.options.randomizer.value,
            "XPModifier": self.options.expmodifier.value,
            "PhenacStarter": self.options.phenac_starter_choice.value,
            "ColosseumSetting": self.options.colosseum_sanity.value,
            "Locations": {},
            AP_WORLD_VERSION_NAME: CLIENT_VERSION
        }

        # Output which item has been placed at each location
        locations = self.get_locations()
        for location in locations:
            roomid = self.region_list[location.parent_region.name]
            item_info = {
                "player": location.item.player,
                "name": location.item.name,
                "game": location.item.game,
                "classification": location.item.classification.name,
            }
            output_data["Locations"][location.name] = item_info
        # Create output path based on current player and expected file ending
        patch_path = os.path.join(output_directory, f"{self.multiworld.get_out_file_name_base(self.player)}"
            f"{ColoPlayerContainer.patch_file_ending}")
        # Create a zip that will contain necessary output files for us for patching
        pc_container = ColoPlayerContainer(output_data, patch_path, self.multiworld.player_name[self.player], self.player)
        # Write expected zip container to Generated Seed folder
        pc_container.write()
        #from Utils import visualize_regions
        #visualize_regions(self.multiworld.get_region("Menu", self.player), "my_world.puml")

    # Data for PC tracker
    def fill_slot_data(self) -> Dict[str, Any]:
        return {
            "Goal": self.options.goal.value,
            "RealgamTowerUnlock": self.options.realgam_tower_unlock.value,
            "PurifyUnlockAmount": self.options.purify_unlock_amount.value,
            "PhenacStarterChoice": self.options.phenac_starter_choice.value,
            "RuiUnlock": self.options.rui_unlock.value,
            "ColosseumSanity": self.options.colosseum_sanity.value,
            "PostgameShadowPokemon": self.options.postgame_shadow_pokemon.value,
            "MirakleB": self.options.mirakle_b.value,
            "Rematches": self.options.rematches.value,
            "RegionUnlock": self.options.region_unlock_setting.value,
            "Seed": self.multiworld.seed,
            "TotalLocations": self.location_count(),
            "Version": CLIENT_VERSION,
        }
