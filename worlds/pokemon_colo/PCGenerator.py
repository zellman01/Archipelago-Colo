import json, os
from random import Random
import struct

import Utils

from CommonClient import logger

from gclib.gcm import GCM

from worlds.pokemon_colo import ColosseumSanity, Goal
from worlds.pokemon_colo.TrainerList import TrainerList
from worlds.pokemon_colo.iso_helper.IsoPokemonDefinitions.PokemonScript import PokemonScript
from worlds.pokemon_colo.iso_helper.IsoPokemonDefinitions.PokemonString import PokemonString
from .iso_helper.IsoPokemonDefinitions.PokemonItem import PokemonItem

from .iso_helper.fsys_helper.FsysFileDetail import FileType
from .iso_helper.IsoPokemonDefinitions.Pokemarts import Pokemart
from .iso_helper.IsoPokemonDefinitions.TrainerPokemon import TrainerPokemon
from .iso_helper.IsoPokemonDefinitions.Treasure import Treasure
from .iso_helper.fsys_helper.FsysFileEntry import REL, SCD, StringTable
from .iso_helper.fsys_helper.FsysFile import FsysFile
from .Helpers import StringByteFunction as sbf
from .client.constants import CLIENT_VERSION, AP_WORLD_VERSION_NAME, AP_ITEM_ID
from .GameItemList import GameItems
from .TreasureIDMap import Chests
from .Strings import Locations
from .Options import PhenacStarterChoice

class ColosseumRandomizer:
    def __init__(self, iso_path: str, randomized_output_file_path: str, ap_output_data: bytes, debug_flag=False):
        # Notes randomized folder path and if files should be exported instead of making an ISO
        self.debug = debug_flag
        self.clean_iso_path = iso_path
        self.randomized_output_file_path = randomized_output_file_path

        try:
            if os.path.isfile(randomized_output_file_path):
                tmp_file = open(randomized_output_file_path, "r+")
                tmp_file.close()
        except IOError:
            raise Exception("'" + randomized_output_file_path + "' is currently in use by another application.")

        self.output_data = json.loads(ap_output_data.decode('utf-8'))

        # Server and client version need to match before continuing
        self._check_versions(self.output_data)

        # Read entire ISO contents into memory
        self.gcm = GCM(self.clean_iso_path)
        self.gcm.read_entire_disc()

        # Set random seed
        self.random = Random()
        local_seed: str = str(self.output_data["Seed"])
        self.random.seed(local_seed)

        # Game ID change for save files to be different
        logger.info("Update ISO game ID locations with AP generated seed")
        three_char_seed = local_seed[:3]
        bin_data = self.gcm.read_file_data("sys/boot.bin")
        bin_data.seek(0x00)
        bin_data.write(sbf.string_to_bytes(three_char_seed, len(three_char_seed)))
        bin_data.seek(0x08)
        bin_data.write(sbf.string_to_bytes(self.output_data["Name"], len(self.output_data["Name"])))
        dol_data = self.gcm.read_file_data("sys/main.dol")
        dol_data.seek(0x399B74)
        dol_data.write(sbf.string_to_bytes(three_char_seed, len(three_char_seed)))
        dol_data.seek(0x39A754)
        dol_data.write(sbf.string_to_bytes(three_char_seed, len(three_char_seed)))

        # Test changing strings in start.dol (message originally is [7]{00}POKéMON
        ps1 = PokemonString(dol_data, 310, 0x2CC810, True)
        ps1.modify_string("NO")
        dol_data.seek(ps1.dol_message_location())
        dol_data.write(ps1.encode_to_iso())

        # Not currently needed, kept just in case it is actually needed for some reason
        #key_item_ids = list(range(349, 397))
        #scanned_samples = list(range(12, 29, 2))
        #key_item_ids.append(84)
        #for id in scanned_samples:
        #    del key_item_ids[id] # Remove scanned DNA samples from all key item list
        #for id in key_item_ids: # Updates all key items remaining to not be added to the bag upon obtaining them
        #    item = PokemonItem(dol_data, id)
        #    item.change_pocket(0)

        # Set the AP ITEM to not go into any pocket
        PokemonItem(dol_data, 84).change_pocket(0)
        # Inject custom code
        logger.info("Injecting code into the game")
        self.inject_custom_code(dol_data)

        self.gcm.changed_files["sys/boot.bin"] = bin_data
        self.gcm.changed_files["sys/main.dol"] = dol_data

        # Change the Outskirt Stand to have a pokeballs instead of a antidote in the shop from the beginning
        # Proof of Concept implementation, can be used for Shopsanity or balancing
        pocket_menu = self.gcm.read_file_data("files/pocket_menu.fsys")
        pocket_menu_fsys = FsysFile("pocket_menu.fsys", pocket_menu)
        pocket_menu_rel = pocket_menu_fsys.get_entry_by_filename("pocket_menu", FileType.REL)

        if isinstance(pocket_menu_rel, REL):
            pocket_menu_rel.decode()
            logger.info("Modifying shop values (PoC only currently)")
            outskirts_mart_before_pokeballs = Pokemart(0, pocket_menu_rel)
            outskirts_mart_before_pokeballs.write_item_at_index(0x0003, 0) 
            outskirts_mart_before_pokeballs.write_item_at_index(0x0004, 1)
            pocket_menu_rel.encode()

        self.gcm.changed_files["files/pocket_menu.fsys"] = pocket_menu_fsys.save()

        TrainerPokemon.pokemon_ids = list(range(1, 411))
        del TrainerPokemon.pokemon_ids[251:275]
        common = self.gcm.read_file_data("files/common.fsys")
        common_fsys = FsysFile("common.fsys", common)
        common_rel = common_fsys.get_entry_by_filename("common_rel", FileType.REL)

        if isinstance(common_rel, REL):
            common_rel.decode()
            diff = self.output_data["Difficulty"]
            random = self.output_data["Randomizer"]
            # Change strings in common_rel
            ps2 = PokemonString(common_rel, 5071, 0x59890)
            ps2.modify_string("AP ITEM")
            ps2.encode_to_iso()
            # Changes Willie's pokemon species to random pokemon (PoC)
            logger.info("Modifying trainer pokemon")
            boss_region_int = self.output_data["Goal"]
            for trainer in TrainerList:
                if trainer.boss_region > boss_region_int: # Make sure we are only changing the trainers valid for the multiworld
                    continue
                trainer_data = TrainerPokemon(trainer.first_pokemon, common_rel)
                trainer_data.generation(trainer.pokemon_amount, diff, random, trainer.shadow_loc)
            # Get ID of all chests
            logger.info("Modifying treasures")
            for chest in Chests:
                if chest.boss_region > boss_region_int or not chest.is_chest:
                    continue
                tmpcht = Treasure(chest.id, common_rel)
                itm_name: str = self.retrieve_item_name(chest.location)
                if itm_name is None: # The above chest is not in output_data
                    continue
                tmpcht.modify_item(self.get_item_id(chest.location))
                tmpcht.modify_quantity(1)
            common_rel.encode()

        self.gcm.changed_files["files/common.fsys"] = common_fsys.save()

        # Handle rest of game randomization/AP related modifications to files
        # D4 - Realgam Tower/Construction Site
        logger.info("Modifying Construction Site")
        D4_out = self.gcm.read_file_data("files/D4_out.fsys")
        D4_out_fsys = FsysFile("D4_out.fsys", D4_out)
        D4_out_scd = D4_out_fsys.get_entry_by_filename("D4_out", FileType.SCD)
        D4_out_msg = D4_out_fsys.get_entry_by_filename("D4_out", FileType.MSG)
        gear_item = self.retrieve_item_name(Locations.Misc.windmill_gear)
        gear_id = self.get_item_id(Locations.Misc.windmill_gear)

        logger.info("Modifying the gear item")
        if isinstance(D4_out_scd, SCD):
            D4_out_scd.decode()
            script = PokemonScript(D4_out_scd)
            script.modify_script_item(0x322, gear_id)
            D4_out_scd.encode()

        if isinstance(D4_out_msg, StringTable):
            D4_out_msg.decode()
            msg1 = PokemonString(D4_out_msg, 16734, 0)
            msg1.modify_string("Found the gear? Maybe!")
            msg1.enable_dialog_end()
            msg1.encode_to_iso()

            msg2 = PokemonString(D4_out_msg, 23678, 0)
            msg2.modify_string("Got a check!")
            msg2.enable_dialog_end()
            msg2.encode_to_iso()
            D4_out_msg.encode()

        self.gcm.changed_files["files/D4_out.fsys"] = D4_out_fsys.save()

        # Phenac City Pregym
        logger.info("Modifying Pregym")
        M1_gym_1F = self.gcm.read_file_data("files/M1_gym_1F.fsys")
        M1_gym_1F_fsys = FsysFile("M1_gym_1F.fsys", M1_gym_1F)
        M1_gym_1F_scd = M1_gym_1F_fsys.get_entry_by_filename("M1_gym_1F", FileType.SCD)
        M1_gym_1F_msg = M1_gym_1F_fsys.get_entry_by_filename("M1_gym_1F", FileType.MSG)
        white_herb_item_id = self.get_item_id(Locations.Misc.complete_pre_gym)

        if isinstance(M1_gym_1F_scd, SCD):
            M1_gym_1F_scd.decode()
            script = PokemonScript(M1_gym_1F_scd)
            script.modify_script_item(0x22D8, white_herb_item_id)
            M1_gym_1F_scd.encode()

        if isinstance(M1_gym_1F_msg, StringTable):
            M1_gym_1F_msg.decode()
            str1 = PokemonString(M1_gym_1F_msg, 20128, 0)
            str1.modify_string(" got a check")
            str1.encode_to_iso()
            M1_gym_1F_msg.encode()

        self.gcm.changed_files["files/M1_gym_1F.fsys"] = M1_gym_1F_fsys.save()

        # Phenac City Outside
        logger.info("Modifying Phenac City Outside")
        M1_out = self.gcm.read_file_data("files/M1_out.fsys")
        M1_out_fsys = FsysFile("M1_out.fsys", M1_out)
        M1_out_scd = M1_out_fsys.get_entry_by_filename("M1_out", FileType.SCD)
        M1_out_msg = M1_out_fsys.get_entry_by_filename("M1_out", FileType.MSG)
        kaid_item = self.retrieve_item_name(Locations.Misc.tm41)
        kaid_item_id = self.get_item_id(Locations.Misc.tm41)
        verde_info = {"fight_loc": 0xAB1B, "defeat_loc": 0xAB9D, "fight_id": 0X020000001B, "defeat_flag": 0x02000009D2}
        rosso_info = {"fight_loc": 0xADCA, "defeat_loc": 0xAE4C, "fight_id": 0x020000001E, "defeat_flag": 0x02000009D3}
        bluno_info = {"fight_loc": 0xB079, "defeat_loc": 0xB0FB, "fight_id": 0x0200000021, "defeat_flag": 0x02000009D4}

        if isinstance(M1_out_scd, SCD):
            M1_out_scd.decode()
            script = PokemonScript(M1_out_scd)
            # Block out Construction Site access from the game
            script.replace_instruction(0x74fb, 0x0, 0x0)
            script.replace_instruction(0x7501, 0x0, 0x0)
            script.replace_instruction(0x7507, 0x0, 0x0)
            # Should stop Wes always running from Rui
            script.replace_instruction(0x7B64, 0x8, 0x02000003DF)
            # Replace the item from Kaid
            script.modify_script_item(0x793B, kaid_item_id)
            starter_fight_id = 0x0
            defeat_flag = 0x0
            if self.output_data["PhenacStarter"] == PhenacStarterChoice.option_bayleef:
                starter_fight_id = verde_info["fight_id"]
                defeat_flag = verde_info["defeat_flag"]
            elif self.output_data["PhenacStarter"] == PhenacStarterChoice.option_quilava:
                starter_fight_id = rosso_info["fight_id"]
                defeat_flag = rosso_info["defeat_flag"]
            elif self.output_data["PhenacStarter"] == PhenacStarterChoice.option_croconaw:
                starter_fight_id = bluno_info["fight_id"]
                defeat_flag = bluno_info["defeat_flag"]
            script.replace_instruction(verde_info["fight_loc"], 0x8, starter_fight_id)
            script.replace_instruction(verde_info["defeat_loc"], 0x8, defeat_flag)
            script.replace_instruction(rosso_info["fight_loc"], 0x8, starter_fight_id)
            script.replace_instruction(rosso_info["defeat_loc"], 0x8, defeat_flag)
            script.replace_instruction(bluno_info["fight_loc"], 0x8, starter_fight_id)
            script.replace_instruction(bluno_info["defeat_loc"], 0x8, defeat_flag)
            M1_out_scd.encode()

        if isinstance(M1_out_msg, StringTable):
            M1_out_msg.decode()
            msg1 = PokemonString(M1_out_msg, 20231, 0)
            msg1.modify_string(f"{kaid_item}")
            msg1.enable_dialog_end()
            msg1.encode_to_iso()
            M1_out_msg.encode()

        self.gcm.changed_files["files/M1_out.fsys"] = M1_out_fsys.save()

        if self.output_data["ColosseumSetting"] != ColosseumSanity.option_off:
            # Phenac Colosseum
            logger.info("Modifying Phenac Colosseum")
            M1_stadium_1F = self.gcm.read_file_data("files/M1_stadium_1F.fsys")
            M1_stadium_1F_fsys = FsysFile("M1_stadium_1F.fsys", M1_stadium_1F)
            M1_stadium_1F_scd = M1_stadium_1F_fsys.get_entry_by_filename("M1_stadium_1F", FileType.SCD)
            tm18_item_id = self.get_item_id(Locations.Misc.tm18)
            tm11_item_id = self.get_item_id(Locations.Misc.tm11)
            tm19_item_id = self.get_item_id(Locations.Misc.tm19)
            tm22_item_id = self.get_item_id(Locations.Misc.tm22)

            if isinstance(M1_stadium_1F_scd, SCD):
                M1_stadium_1F_scd.decode()
                script = PokemonScript(M1_stadium_1F_scd)
                # Allow shadow pokemon into the stadium
                script.replace_instruction(0x171E, 0x06, 0x0000175B)
                # Replace first reward with randomized item
                script.modify_script_item(0x0E22, tm18_item_id)
                # Replace second reward with randomized item
                script.modify_script_item(0x0E9B, tm11_item_id)
                # Replace third reward with randomized item
                script.modify_script_item(0x0EF4, tm19_item_id)
                # Replace fourth reward with randomized item
                script.modify_script_item(0x0DA9, tm22_item_id)
                M1_stadium_1F_scd.encode()

            self.gcm.changed_files["files/M1_stadium_1F.fsys"] = M1_stadium_1F_fsys.save()

        # Pryite Town Outside
        logger.info("Modifying Pyrite Town Outside")
        M2_out = self.gcm.read_file_data("files/M2_out.fsys")
        M2_out_fsys = FsysFile("M2_out.fsys", M2_out)
        M2_out_scd = M2_out_fsys.get_entry_by_filename("M2_out", FileType.SCD)

        if isinstance(M2_out_scd, SCD):
            M2_out_scd.decode()
            script = PokemonScript(M2_out_scd)
            # Remove getting Agate Village from the game
            script.replace_instruction(0x8978, 0x8, 0x0200000051)
            M2_out_scd.encode()

        self.gcm.changed_files["files/M2_out.fsys"] = M2_out_fsys.save()

        # Pyrite Town Colosseum
        logger.info("Modifying Pyrite Town Colosseum")
        M2_enter_1F = self.gcm.read_file_data("files/M2_enter_1F.fsys")
        M2_enter_1F_fsys = FsysFile("M2_enter_1F.fsys", M2_enter_1F)
        M2_enter_1F_scd = M2_enter_1F_fsys.get_entry_by_filename("M2_enter_1F", FileType.SCD)
        tm06_item_id = self.get_item_id(Locations.Misc.tm06)

        if isinstance(M2_enter_1F_scd, SCD):
            M2_enter_1F_scd.decode()
            script = PokemonScript(M2_enter_1F_scd)
            script.modify_script_item(0x1156, tm06_item_id)
            script.modify_script_item(0x1235, tm06_item_id)
            M2_enter_1F_scd.encode()

        self.gcm.changed_files["files/M2_enter_1F.fsys"] = M2_enter_1F_fsys.save()

        # Modifying Eagun's house in Agate
        if self.output_data["Goal"] >= Goal.option_dakim:
            logger.info("Modifying Eagun's House")
            M3_houseC_1F = self.gcm.read_file_data("files/M3_houseC_1F.fsys")
            M3_houseC_1F_fsys = FsysFile("M3_houseC_1F.fsys", M3_houseC_1F)
            M3_houseC_1F_scd = M3_houseC_1F_fsys.get_entry_by_filename("M3_houseC_1F", FileType.SCD)
            small_tablet_id = self.get_item_id(Locations.Misc.small_tablet)

            if isinstance(M3_houseC_1F_scd, SCD):
                M3_houseC_1F_scd.decode()
                script = PokemonScript(M3_houseC_1F_scd)
                # Revent Mt. Battle from being accessible
                script.replace_instruction(0X2E06, 0x3, 0x820002)
                # Replace the Small Tablet item
                script.modify_script_item(0x296C, small_tablet_id)
                M3_houseC_1F_scd.encode()

            self.gcm.changed_files["files/M3_houseC_1F.fsys"] = M3_houseC_1F_fsys.save()

            # TODO: Modify Time Flute script item for Venus goal

        # Outpost Stand (PoC for modifying what battle gets called)
        #S1_out = self.gcm.read_file_data("files/S1_out.fsys")
        #S1_out_fsys = FsysFile("S1_out.fsys", S1_out)
        #S1_out_scd = S1_out_fsys.get_entry_by_filename("S1_out", FileType.SCD)

        #if isinstance(S1_out_scd, SCD):
        #    S1_out_scd.decode()
        #    s1_code = PokemonScript(S1_out_scd)
        #    s1_code.replace_instruction(0x2686, 0x08, 0x2000001B7)
        #    S1_out_scd.encode()

        #self.gcm.changed_files["files/S1_out.fsys"] = S1_out_fsys.save()
        # Saves randomized iso file, with files updated
        self.save_randomized_iso()

    def retrieve_item_name(self, name: str) -> str:
        return self.output_data["Locations"][name]["name"]

    def get_item_id(self, name: str) -> int:
        item_id = AP_ITEM_ID
        item_name = self.retrieve_item_name(name)
        if self.output_data["Slot"] == self.output_data["Locations"][name]["player"]:
            for itm in GameItems:
                if item_name == itm.item_name:
                    item_id = itm.item_id
                    break
        return item_id


    def inject_custom_code(self, dol_data):
        # We inject our code into this line. It is called a few times after changing rooms or events
        # Not quite sure what the method does, but it gets called often so we can inject custom code here
        addr_caller = self.t1_memroy_to_dol_address(0x801904e8)
        caller_method = [
            0x4BE72FF9,  # bl    0x800034E0
        ]
        dol_data.seek(addr_caller)
        for instr in caller_method:
            dol_data.write(struct.pack(">I", instr))

        # We inject our code into the T0 section where there are a lot of empty bytes scattered around
        # We can use them to place our function into main.dol
        # On load it gets loaded into the memory range of T0
        # We can place custom code here, for example to modfiy items to be always available and not missable
        # This is just a test for now. These bits could also be changed through the client, but would require it to be open
        # all the time in order to play the game. So more critical stuff can be placed here directly into the iso
        addr_code = self.t0_memroy_to_dol_address(0x800034E0)        
        custom_method = [
            0x7C1E212E,  # stwx  r0, r30, r4  (original replaced instruction)

            # Load primary pointer
            0x3CA08048,  # lis   r5, 0x8048
            0x80A5ADB8,  # lwz   r5, 0xADB8(r5)    r5 = *(0x8047ADB8)

            # Makes Tm46 always visible (still needs jail key)
            # Set bit 0 (*(ptr) + 0x1C177)
            0x3CE50002,  # addis r7, r5, 2         r7 = r5 + 0x20000
            0x88C7C177,  # lbz   r6, 0xC177(r7)
            0x60C60001,  # ori   r6, r6, 0x0001
            0x98C7C177,  # stb   r6, 0xC177(r7)

            # Makes Jail Key always visible (no story needed and cant miss it if other locations are visited first)
            # Set bit 5 (*(ptr) + 0x1C119)
            0x88C7C119,  # lbz   r6, 0xC119(r7)
            0x60C60020,  # ori   r6, r6, 0x0020
            0x98C7C119,  # stb   r6, 0xC119(r7)

            0x4E800020,  # blr
        ]
        dol_data.seek(addr_code)
        for instr in custom_method:
            dol_data.write(struct.pack(">I", instr))
            
    def t0_memroy_to_dol_address(self, mem_address):
        return 0x100 + (mem_address - 0x80003100)

    def t1_memroy_to_dol_address(self, mem_address):
        return 0x25E0 + (mem_address - 0x800055e0)

    def _check_versions(self, output_data):
        """
        Compares patch version with client's version
        
        :param output_data: The patch's output data where we attempt to aquire the generated version.
        """
        ap_world_version="<0.1.0"

        if AP_WORLD_VERSION_NAME in output_data:
            ap_world_version = output_data[AP_WORLD_VERSION_NAME]
        if ap_world_version != CLIENT_VERSION:
            raise Utils.VersionException("Error! Server was generated with a different Pokemon Colosseum " +
                        f"APWorld Version.\nThe client version is {CLIENT_VERSION}, which is incompatable with the given version of {ap_world_version}.")

    def save_randomized_iso(self):
        for _, _ in self.export_files_from_memory():
            continue

    def export_files_from_memory(self):
        yield from self.gcm.export_disc_to_iso_with_changed_files(self.randomized_output_file_path)

if __name__ == '__main__':
    print("Run this from Launcher.py instead")
