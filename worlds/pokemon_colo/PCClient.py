import asyncio, time, copy, sys
from typing import Optional
import traceback
# AP imports
import Utils
from CommonClient import get_base_parser, gui_enabled, server_loop

import dolphin_memory_engine as dme

from NetUtils import ClientStatus
from .client.context.base_context import BaseContext, BaseCommandProcessor, logger
from .Items import *
from .Locations import *
from .client.constants import *
from .Helpers import StringByteFunction as sbf, PCLocType
from .iso_helper.colo_rom import PCUSAPPatch
from .TreasureIDMap import Chests

warned_locs = []
warned_items = []

def read_byte(console_addr: int):
    return int.from_bytes(dme.read_bytes(console_addr, 1))

def read_short(console_addr: int):
    return int.from_bytes(dme.read_bytes(console_addr, 2))

def read_word(console_addr: int) -> int:
    return int.from_bytes(dme.read_bytes(console_addr, 4))

def ptr_addr(console_addr: int, ptr_offset: int) -> int:
    return dme.follow_pointers(console_addr, [ptr_offset])

def write_short(console_addr: int, value: int):
    dme.write_bytes(console_addr, value.to_bytes(2))

def read_string(console_addr: int, strlen: int):
    return sbf.byte_string_strip_null_terminator(dme.read_bytes(console_addr, strlen))

async def write_bytes_and_validate(addr: int, value: bytes) -> None:
    if not isinstance(value, bytes):
        raise Exception(f"Expected bytes, got {type(value)} instead (write_bytes_and_validate).")
    dme.write_bytes(addr, value)

async def write_string(addr: int, str_list: list) -> None:
    if not isinstance(str_list, list):
        raise Exception(f"Expected list, got {type(str_list)} instead (write_string)")
    for i in range(0, len(str_list)):
        dme.write_bytes(addr, str_list[i])
        addr += 1

def bits(byte: int):
    return [byte >> i & 1 for i in range(8)]

class PCCommandProcessor(BaseCommandProcessor):
    def _cmd_dolphin(self):
        """Prints current Dolphin status to the client."""
        if isinstance(self.ctx, PCContext):
            logger.info(f"Dolphin Status: {self.ctx.dolphin_status}")

    def _cmd_debug(self):
        """Provide debug information fro Dolphin's RAM addresses while playing Pokemon Colosseum if requested"""
        if isinstance(self.ctx, PCContext):
            Utils.async_start(self.ctx.get_debug_info(), name="Get Pokemon Colosseum's debug info")

class PCContext(BaseContext):
    command_processor = PCCommandProcessor
    game = "Pokemon Colosseum"
    items_handling = 0b111

    def __init__(self, server_address, password):
        """
        Initialize the PC Context.
        
        :param server_address: Address of AP server.
        :param password: Password for server authentication.
        """
        super().__init__(server_address, password)

        # Dolphin related tasks (connection)
        self.instance_id = None
        self.dolphin_sync_task: Optional[asyncio.Task[None]] = None
        self.rom_loaded = False
        self.password_required = False
        self.dolphin_status = CONNECTION_INITIAL

        # Handle recieved items
        self.last_not_ingame = time.time()
        self.arg_seed = ""
        self.idx_check = 0
        self.ot_name = ""
        self.ot_id = 0

        # Slot options for unlocks
        self.goal = None
        self.tower_unlock = None
        self.purify_unlock = None
        self.trainer_win = False
        self.colo_win_lock = False # To prevent multiple trainer rounds in the colosseums from being sent

        # What regions are unlocked
        self.pyrite = False
        self.agate = False
        self.mt_battle = False

    async def disconnect(self, allow_autoreconnect: bool = False):
        """
        Disconnect the client from the server and reset game state variables.
        
        :param allow_autoreconnect: Allow the client to auto-reconnect to the server. Defaults to `False`.
        """
        await super().disconnect(allow_autoreconnect)
        self.auth = None
        dme.un_hook()
        self.dolphin_status = CONNECTION_LOST
        self.rom_loaded = False

    def on_package(self, cmd: str, args: dict):
        """
        Package handler to handle packages from the server.
        
        :param cmd: The command recieved from the server.
        :param args: The command arguments.
        """
        super().on_package(cmd, args)
        match cmd:
            case "Connected": # On Connect
                super().on_connected(args)
                slot_data = args["slot_data"]
                # World version needs to match
                if not slot_data["Version"] == CLIENT_VERSION:
                    local_version = str(slot_data["Version"]) if (str(slot_data["Version"])) else "N/A"
                    raise Utils.VersionException("Error - Server was generated with a different Pokemon Colosseum " +
                        f"APWorld version.\nThe client version is {CLIENT_VERSION}.\nPlease verify you are using the " +
                        f"same APWorld as the generator, which is '{local_version}'")

                self.arg_seed = str(slot_data["Seed"])
                self.goal = slot_data["Goal"]
                self.tower_unlock = slot_data["RealgamTowerUnlock"]
                self.purify_unlock = slot_data["PurifyUnlockAmount"]

            case "Bounced":
                if not hasattr(self, "instance_id"):
                    self.instance_id = time.time()

            case "ConnectionRefused":
                self.dolphin_status = AP_REFUSED
                logger.error(self.dolphin_status)

            case "RoomInfo":
                self.password_required = bool(args['password'])

    async def server_auth(self, password_requested: bool = False):
        """
        Authenticate with the AP server. Called as part of the init RoomInfo call in CommonClient

        :param password_requested: Whether the server requires a password. Defaults to `False`.
        """
        if not self.rom_loaded:
            logger.info("ROM not loaded, waiting for dolphin to be connected before trying to connect.")
            return

        if password_requested and not self.password:
            logger.info('Enter the password required to join this game:')
            self.password = await self.console_input()
        await self.send_connect()

    async def get_debug_info(self):
        logger.error("Command not implemented - Currently gathering required debugging addresses")
        return

    def hex_to_dec(self, hex) -> int:
        return int(hex, 16)

    def in_playable_state(self, byte1: int = 0x0, byte2: int = 0x0, byte3: int = 0x0, byte4: int = 0x0) -> bool:
        # Read all four bytes individuallym if not swt from the function call
        if byte1 == 0x0:
            byte1 = read_byte(MAP_ID_ADDR)
            byte2 = read_byte(MAP_ID_ADDR + 1)
            byte3 = read_byte(MAP_ID_ADDR + 2)
            byte4 = read_byte(MAP_ID_ADDR + 3)
        # Check if we are in either splash screen, title screen or main menu, and return the opposite of the result (True if we are not, False if we are)
        return not (byte1 == 0x80 and byte2 == 0x7F and ((byte3 == 0x25 and (byte4 == 0x5c or byte4 == 0xA8)) or (byte3 == 0x1F and byte4 == 0xB8) or (byte3 == 0x36 and byte4 == 0xE0)))

    def in_combat(self):
        return read_byte(IN_BATTLE) != 0x0

    def get_map_id(self) -> int:
        """
        Reads the bytes of the current map address in memory then returns what map we are on as an int.
        This is also what is mapped to the location data's map_id

        Return values
        -------------
        -1 - Not important to us

        All others listed in constants.py
        """
        # Read all four bytes individually 
        byte1 = read_byte(MAP_ID_ADDR)
        byte2 = read_byte(MAP_ID_ADDR + 1)
        byte3 = read_byte(MAP_ID_ADDR + 2)
        byte4 = read_byte(MAP_ID_ADDR + 3)
        
        map: int = -1
        if not self.in_playable_state(byte1, byte2, byte3, byte4):
            map = MENU_ID
        elif byte1 == 0x80 and byte2 == 0x7E and byte3 == 0xFD and byte4 == 0xE0:
            map = OUTSKIRT_STAND_ID
        elif byte1 == 0x80 and byte2 == 0x7E and byte3 == 0xFE and byte4 == 0x78:
            map = PHENAC_CITY_ID
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x12 and byte4 == 0xF4:
            map = PHENAC_COLOSSEUM_ID
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x10 and byte4 == 0x94:
            map = MAYOR_HOUSE_ID
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x12 and byte4 == 0x5C:
            map = PREGYM_ID
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x13 and byte4 == 0xD8:
            map = CONSTRUCTION_LOT_ID
        elif byte1 == 0x80 and byte2 == 0x7E and byte3 == 0xFE and byte4 == 0xC4:
            map = PYRITE_ID
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x1C and byte4 == 0x28:
            map = PYRITE_POLICE_DEPARTMENT_ID
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x1C and byte4 == 0x74:
            map = PYRITE_FORTUNE_TELLING_ID
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x1D and byte4 == 0x0C:
            map = PYRITE_DUKINGS_HOUSE_ID
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x0A and byte4 == 0x0C:
            map = PYRITE_GRAND_HOTEL_ID
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x1D and byte4 == 0xF0:
            map = PYRITE_WINDMILL_ID
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x1D and byte4 == 0x58:
            map = PYRITE_DUKE_HIDEOUT_ID
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x20 and byte4 == 0x50:
            map = PYRITE_COLOSSEUM_ID   
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x1E and byte4 == 0x88:
            map = PYRITE_BUILDING_1F_ID   
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x1E and byte4 == 0xD4:
            map = PYRITE_BUILDING_2F_ID    
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x1F and byte4 == 0x20:
            map = PYRITE_BUILDING_3F_ID     
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0xFE and byte4 == 0xC4:
            map = PYRITE_BUILDING_ROOF_ID       
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x1F and byte4 == 0x6C:
            map = PYRITE_BUILDING_ROOF_INSIDE_ID        
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x0A and byte4 == 0x58:
            map = PYRITE_CAVE_ENTRANCE_ID        
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x0D and byte4 == 0x9C:
            map = PYRITE_CAVE_B1F_ID        
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x0E and byte4 == 0x34:
            map = PYRITE_CAVE_1F_ID        
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x0E and byte4 == 0x80:
            map = PYRITE_CAVE_SEWERS_ID        
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x0D and byte4 == 0xE8:
            map = PYRITE_CAVE_AFTER_SEWERS_ID        
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x0F and byte4 == 0xFC:
            map = PYRITE_CAVE_HIDEOUT_ID        
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x09 and byte4 == 0x74:
            map = AGATE_ID        
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x19 and byte4 == 0x7C:
            map = AGATE_SIDE_CAVE_ID        
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x19 and byte4 == 0x30:
            map = AGATE_MAIN_CAVE_ID        
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x19 and byte4 == 0xC8:
            map = AGATE_PURIFICATION_STONE_ID        
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x1B and byte4 == 0x44:
            map = AGATE_EUGEN_HOME_ID        
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x02 and byte4 == 0x54:
            map = MT_BATTLE_LOBBY_ID        
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x02 and byte4 == 0xA0:
            map = MT_BATTLE_PLATFORMS_1_ID        
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x02 and byte4 == 0x08:
            map = MT_BATTLE_OUTSIDE_ID        
        elif byte1 == 0x80 and byte2 == 0x7E and byte3 == 0xFE and byte4 == 0xC4:
            map = LAB_OUTSIDE_ID        
        elif byte1 == 0x80 and byte2 == 0x7E and byte3 == 0xFF and byte4 == 0x10:
            map = THE_UNDER_ID        
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x0C and byte4 == 0x20:
            map = THE_UNDER_RIGHT_ID        
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x0C and byte4 == 0xB8:
            map = THE_UNDER_RIGHT_B1F_ID        
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x0D and byte4 == 0x04:
            map = THE_UNDER_RIGHT_B1F_SIDE_ID        
        elif byte1 == 0x80 and byte2 == 0x7F and byte3 == 0x0D and byte4 == 0x50:
            map = THE_UNDER_RIGHT_SUBWAY_ID
        return map  

    async def pc_check_locations(self):
        current_map: int = self.get_map_id()
        local_missing = copy.deepcopy(self.missing_locations)
        for loc in local_missing:
            local_loc = self.location_names.lookup_in_game(loc)
            pc_loc_data: PCLocData = all_locations[local_loc]
            if pc_loc_data is None:
                if loc not in warned_locs:
                    logger.warning(f"WARNING: Location {loc} does not have any location data to it! Please inform the Pokemon Colosseum AP devs.")
                    warned_locs.append(loc)
                continue
            # If the location's map is not the current map or location's type has not been set yet, do not check
            try:
                if pc_loc_data.type is PCLocType.NONE:
                    if loc not in warned_locs:
                        logger.warning(f"WARNING: The type of the location is set to NONE for location {loc}. Please inform the Pokemon Colosseum AP devs.")
                        warned_locs.append(loc)
                    continue
                if not pc_loc_data.map_id:
                    if loc not in warned_locs:
                        logger.warning(f"WARNING: Location {loc} does not have any map data attached to it, and will not be sent when completed. Please inform the Pokemon Colosseum AP devs.")
                        warned_locs.append(loc)
                    continue
            except:
                # Should never happen, but just in case
                raise Exception(f"ERROR: {loc} passed previous check but is not able to provide type or map_id. Please inform the Pokemon Colosseum AP devs.")


            if self.check_all_ram(pc_loc_data, current_map):
                self.locations_checked.add(loc)

        await self.check_locations(self.locations_checked)
        # Special stuff to check if game has been cleared

    def check_all_ram(self, loc_data: PCLocData, cur_map) -> bool:
        if isinstance(loc_data.ram_info, list):            
            for ram_info in loc_data.ram_info:
                if self.check_ram(loc_data, ram_info, cur_map):
                    return True
            return False
        else:
            return self.check_ram(loc_data, loc_data.ram_info, cur_map)

    def check_ram(self, loc_data: PCLocData, ram_info: PCRamData, cur_map) -> bool:
        if ram_info is None:
            return False

        # Get intitial RAM data from address
        ram_data = 0x0
        addr:int = ram_info.ram_addr

        if ram_info.ptr:
            ram_data = read_byte(ptr_addr(addr, ram_info.ptr_offset))
        else:
            ram_data = read_byte(addr)

        if loc_data.debug is not None:
            logger.info(f"{loc_data.debug.loc_name}|{hex(loc_data.debug.ptr_offset)}|{bits(ram_data)[loc_data.debug.bit]}")

        if self.colo_win_lock and not self.in_combat() and read_byte(BATTLE_WIN_CHECK) == 0x0:
            self.colo_win_lock = False

        match loc_data.type:
            case PCLocType.START:
                if cur_map == OUTSKIRT_STAND_ID:
                    return True
            case PCLocType.TRAINER | PCLocType.REMATCH:
                if self.trainer_win:
                    bit = bits(ram_data)
                    if bit[ram_info.bit_pos]:
                        self.trainer_win = False
                        return True
                if not self.trainer_win and read_byte(IN_BATTLE) and read_byte(BATTLE_WIN_CHECK) == 0x02:
                        self.trainer_win = True # Enable a flag to keep checking after the fight is over to get the trainer check
            case PCLocType.LAB_FIGHT:
                bit = bits(ram_data)
                if bit[ram_info.bit_pos]:
                    if read_byte(BATTLE_WIN_CHECK) == 0x02: # Win
                        return True
                    elif read_byte(BATTLE_WIN_CHECK) == 0x03: # Lose
                        bit[ram_info.bit_pos] = bit[ram_info.bit_pos]&0 # Set the bit to 0
                        set_value = [bin(x)[2:] for x in bit]
                        write_bytes_and_validate(ptr_addr(loc_data.ram_info.ram_addr, loc_data.ram_info.ptr_offset), set_value)
            case PCLocType.COLO_FIGHT:
                bit = bits(ram_data)
                if bit[ram_info.bit_pos]:
                    if read_byte(BATTLE_WIN_CHECK) == 0x02 and not self.colo_win_lock:  # Win
                        self.colo_win_lock = True
                        return True
            case PCLocType.SHADOW:
                if read_byte(IN_BATTLE):
                    bit = bits(ram_data)
                    if bit[ram_info.bit_pos]:
                        return True
            case PCLocType.CHEST | PCLocType.EVENT | PCLocType.ITEM:
                bit = bits(ram_data)
                if bit[ram_info.bit_pos]:
                    return True
        return False

    async def give_pc_items(self):
        last_recv_idx = read_short(ptr_addr(PRIMARY_POINTER, AP_ITEM_INDEX_OFFSET))
        if len(self.items_received) == last_recv_idx:
            return

        recv_items = self.items_received[last_recv_idx:]
        for item in recv_items:
            last_recv_idx += 1
            self.idx_check = last_recv_idx
            pc_item_name = self.item_names.lookup_in_game(item.item)
            pc_item_loc = self.location_names.lookup_in_game(item.location)
            pc_item: ItemDesc

            for tmp_item in all_items:
                if pc_item_name == tmp_item["name"]:
                    pc_item = tmp_item
                    break

            if pc_item["data"] is None:
                if pc_item not in warned_items:
                    logger.error(f"Item {pc_item['name']} does not have any data associated with it! Please inform the Pokemon Colosseum AP devs.")
                    warned_items.append(pc_item)
                continue

            # Check if the item is in a chest location. If it is, skip adding it to the bag (except for shadow pokemon)
            if pc_item not in shadow_pokemon:
                skip_item = False
                for cht in Chests:
                    if pc_item_loc == cht.location and pc_item["data"].item_type != PCItemType.APPROG:
                        skip_item = True
                        break
                if skip_item: continue

            if pc_item["data"].item_type == PCItemType.APPROG:
                success = await self.progression_items(pc_item)

            if pc_item["data"].item_type == PCItemType.ITEM:
                addr = ITEMS_BAG_START_OFFSET
                is_ptr = True
                if self.in_combat():
                    addr = ITEMS_BAG_COMBAT_ADDRESS
                    is_ptr = False
                success = await self.write_into_bag(addr, 0x50, pc_item, is_ptr)
            
            if pc_item["data"].item_type == PCItemType.POKEBALL:
                addr = BALLS_BAG_START_OFFSET
                is_ptr = True
                if self.in_combat():
                    addr = BALLS_BAG_COMBAT_ADDRESS
                    is_ptr = False
                success = await self.write_into_bag(addr, 0x40, pc_item, is_ptr)
            
            if pc_item["data"].item_type == PCItemType.BERRY:
                addr = BERRIES_BAG_START_OFFSET
                is_ptr = True
                if self.in_combat():
                    addr = BERRIES_BAG_COMBAT_ADDRESS
                    is_ptr = False
                success = await self.write_into_bag(addr, 0xA0, pc_item, is_ptr)
            
            if pc_item["data"].item_type == PCItemType.TM:
                addr = TMS_BAG_START_OFFSET
                is_ptr = True
                if self.in_combat():
                    addr = TMS_BAG_COMBAT_ADDRESS
                    is_ptr = False
                success = await self.write_into_bag(addr, 0x100, pc_item, is_ptr)

            elif pc_item["data"].item_type == PCItemType.KEYITEM:
                bag_start = KEY_ITEMS_BAG_START_OFFSET
                is_ptr = True
                if self.in_combat():
                    bag_start = KEY_ITEMS_BAG_COMBAT_ADDRESS
                    is_ptr = False
                success = await self.write_item_into_list(pc_item, bag_start, 0xAC, is_ptr)
                
                if not success:                    
                    logger.error(f"Item {pc_item['name']} could not be added to Key Items because its full! Please inform the Pokemon Colosseum AP devs.")
                
        await write_bytes_and_validate(ptr_addr(PRIMARY_POINTER, AP_ITEM_INDEX_OFFSET), int.to_bytes(last_recv_idx, 2))

    async def progression_items(self, prog_item: ItemDesc) -> bool:
        was_successful = False
        match prog_item["data"].item_id:
            case 100000: # Progressive Unlock
                unlocks_received = 0
                for item in self.items_received:
                    if self.item_names.lookup_in_game(item.item) == prog_item["name"]: unlocks_received += 1
                if unlocks_received >= 1 and not self.pyrite : await self.handle_region_unlock(pyrite=True)
                if unlocks_received >= 2 and not self.agate: await self.handle_region_unlock(agate=True)
                if unlocks_received >= 3 and not self.mt_battle: await self.handle_region_unlock(mt_battle=True)
                was_successful = True
            case 100001: # Pyrite Unlock
                await self.handle_region_unlock(pyrite=True)
                was_successful = True
            case 100002: # Agate Unlock
                await self.handle_region_unlock(agate=True)
                was_successful = True
            case 100003: # Mt Battle Unlock
                await self.handle_region_unlock(mt_battle=True)
                was_successful = True
            case 999999: # Goal item
                self.finished_game = True
                await self.send_msgs([{
                    "cmd": "StatusUpdate",
                    "status": ClientStatus.CLIENT_GOAL,
                }])
                was_successful = True
        return was_successful

    async def enable_story_bit(self, bit_num: int, addr: int) -> None:
        if bit_num < 0 or bit_num > 7:
            raise Exception("Bit number to turn on cannot be higher than 7")
        await write_bytes_and_validate(addr, int.to_bytes(read_byte(addr) | (1 << bit_num)))

    async def handle_region_unlock(self, pyrite: bool = False, agate: bool = False, mt_battle: bool = False) -> None:
        if pyrite:
            await self.enable_story_bit(6, ptr_addr(PRIMARY_POINTER, 0x1C0FE))
            self.pyrite = True
        if agate:
            await self.enable_story_bit(4, ptr_addr(PRIMARY_POINTER, 0x1C0ED))
            self.agate = True
        if mt_battle:
            await self.enable_story_bit(5, ptr_addr(PRIMARY_POINTER, 0x1BED3))
            self.mt_battle = True

    async def special_startup(self):
        self.ot_id = read_short(ptr_addr(PRIMARY_POINTER, PARTY_1_ID_OFFSET) + TRAINER_ID_OFFSET)
        self.ot_name = read_string(ptr_addr(PRIMARY_POINTER, PARTY_1_ID_OFFSET) + OT_NAME_OFFSET, 20)

    async def write_into_bag(self, bag_offset, max_items, pc_item: ItemDesc, is_ptr: bool) -> bool:
        # Add the item into the battle bag if in a fight
        success = await self.write_item_into_list(pc_item, bag_offset, max_items, is_ptr)

        if not success:
            logger.info(f"Item {pc_item['name']} could not be placed in list. No more space available. Placing in PC storage instead.")
            success = await self.write_into_pc_storage(pc_item, True)

        return success    

    async def write_into_pc_storage(self, pc_item: ItemDesc, is_ptr: bool) -> bool:
        return await self.write_item_into_list(pc_item, 0x7974, 0x200, is_ptr) #TODO How Much space in the storage?
    
    async def write_item_into_list(self, pc_item: ItemDesc, start_offset, max_list_space, is_ptr: bool) -> bool:
        use_addr = 0x0
        use_addr_amount = 0x0
        amount_to_increase = 0x0
        while use_addr == 0x0:
            if amount_to_increase >= max_list_space:
                return False            

            ptr_offset = start_offset + amount_to_increase
            if is_ptr:
                pc_item_id = read_short(ptr_addr(PRIMARY_POINTER, ptr_offset))
            else:
                pc_item_id = read_short(ptr_offset)
            if pc_item_id == pc_item["data"].item_id or pc_item_id == 0:
                if is_ptr:
                    use_addr = ptr_addr(PRIMARY_POINTER, ptr_offset)
                    use_addr_amount = ptr_addr(PRIMARY_POINTER, ptr_offset + 0x2)
                else:
                    use_addr = ptr_offset
                    use_addr_amount = ptr_offset + 0x2
                break
            amount_to_increase += 0x4
        cur_item_amount = read_short(use_addr_amount) + pc_item["data"].amount
        await write_bytes_and_validate(use_addr, int.to_bytes(pc_item["data"].item_id, 2))
        await write_bytes_and_validate(use_addr_amount, int.to_bytes(cur_item_amount, 2))

        return True

    async def create_pokemon(self, pc_item: ItemDesc, start_offset, ot_name, ot_id, pokemon_name) -> bool:

        return True

    async def dolphin_sync_main_task(self):
        logger.info(f"Using Pokemon Colosseum client {CLIENT_VERSION}")
        logger.info("Starting Dolphin connector. Use /dolphin for status information.")

        try:
            while not self.exit_event.is_set():
                try:
                    # If DME is not hooked/connected already
                    if not dme.is_hooked():
                        dme.hook()
                        if dme.get_status() == dme.get_status().noEmu or dme.get_status() == dme.get_status().notRunning:
                            dme.un_hook()
                            self.dolphin_status = CONNECTION_INITIAL
                            logger.info(self.dolphin_status)
                            await self.wait_for_next_loop(WAIT_TIMER_LONG)
                            continue

                    if not self.dolphin_status == CONNECTION_CONNECTED:
                        # If game ID is the same as standard, it is not randomized
                        game_id = read_string(0x80000000, 6)
                        if game_id == "GC6E01":
                            self.dolphin_status = CONNECTION_REFUSED
                            logger.info(self.dolphin_status)
                            dme.un_hook()
                            await self.wait_for_next_loop(WAIT_TIMER_LONG)
                            continue

                        # If not connected to the server, check for player name in RAM address (not done, getting slot name from console input)
                        if not self.auth:
                            # self.auth = read_string(SLOT_NAME_ADDR, SLOT_NAME_STR_LENGTH)
                            logger.info('Enter slot name:')
                            self.auth = await self.console_input()

                            # No player name found, disconnect DME and inform player
                            if not self.auth:
                                self.auth = None
                                self.dolphin_status = NO_SLOT_NAME
                                logger.info(self.dolphin_status)
                                dme.un_hook()
                                await self.wait_for_next_loop(WAIT_TIMER_LONG)
                                continue

                            # Reset locations_checked while we wait
                            self.locations_checked = set()

                            # Inform player we are ready and waiting to connect
                            if not self.rom_loaded:
                                self.dolphin_status = CONNECTION_VERIFY
                                logger.info(self.dolphin_status)
                                self.rom_loaded = True
                                await self.server_auth(self.password_required)

                        if not self.slot:
                            await self.wait_for_next_loop(WAIT_TIMER_LONG)
                            continue

                        if not self.arg_seed.startswith(sbf.byte_string_strip_null_terminator(dme.read_bytes(0x80000000, 3))):
                            raise Exception(
                                "Incorrect Randomized Pokemon Colosseum ISO file selected. The seed does not match." +
                                "Please verify that you are using the right ISO/seed/APPC file.")

                        self.dolphin_status = CONNECTION_CONNECTED
                        logger.info(self.dolphin_status)

                    # At this point, we are connected. Update UI elements in the PCClient tab (when one is made)

                    # Lastly check any locations
                    if self.get_map_id() != MENU_ID:
                        if self.ot_id == 0:
                            await self.special_startup()
                        await self.pc_check_locations()
                        await self.give_pc_items()
                    await self.wait_for_next_loop(WAIT_TIMER_SHORT)
                except Exception as ex:
                    dme.un_hook()
                    logger.error(str(ex))
                    logger.info("Connection to Dolphin failed, attempting again in 5 seconds...")
                    self.dolphin_status = CONNECTION_LOST
                    await self.disconnect()
                    await self.wait_for_next_loop(WAIT_TIMER_LONG)
                    continue
        except Exception as threadEx:
            logger.error("Something went horribly wrong with the Pokemon Colosseum client. Details: " + str(threadEx))

def main(*launch_args: str):
    # Import dolphin<->Colosseum class
    import colorama

    server_addr: str = ""
    rom_path: str = ""

    Utils.init_logging(CLIENT_NAME)
    logger.info(f"Starting PC Client {CLIENT_VERSION}")
    #dolphin_launcher: DolphinLauncher = DolphinLauncher()

    parser = get_base_parser()
    parser.add_argument('apcolo_file', default="", type=str, nargs="?", help='Path of an APCOLO file')
    args = parser.parse_args(launch_args)

    if args.apcolo_file:
        pc_usa_patch = PCUSAPPatch()
        try:
            pc_usa_manifest = pc_usa_patch.read_contents(args.apcolo_file)
            server_addr = pc_usa_manifest["server"]
            pc_usa_patch.patch(args.apcolo_file)
        except Exception as ex:
            logger.error("Unable to patch the Pokemon Colosseum ROM as expected. Additional details:\n" + str(ex))
            Utils.messagebox("Cannot Patch Pokemon Colosseum", "Unable to patch your Pokemon Colosseum ROM as " +
                "expected. Additional details:\n" + str(ex), True)
            raise ex

    async def _main(connect, password):
        ctx = PCContext(server_addr if server_addr else connect, password)
        ctx.server_task = asyncio.create_task(server_loop(ctx), name="ServerLoop")

        ctx._main()

        if gui_enabled:
            ctx.run_gui()
        ctx.run_cli()
        await ctx.wait_for_next_loop(WAIT_TIMER_LONG)

        ctx.dolphin_sync_task = asyncio.create_task(ctx.dolphin_sync_main_task(), name="DolphinSync")

        await ctx.exit_event.wait()
        await ctx.shutdown()

        if ctx.dolphin_sync_task:
            await ctx.dolphin_sync_task

    # Open dolphin and run the program

    colorama.just_fix_windows_console()
    asyncio.run(_main(args.connect, args.password))
    colorama.deinit()

if __name__ == "__main__":
    Utils.init_logging(CLIENT_NAME, exception_logger="Client")
    main(*sys.argv[1:])
