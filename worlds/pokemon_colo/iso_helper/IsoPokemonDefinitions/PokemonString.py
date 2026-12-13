from io import BytesIO

from CommonClient import logger
from worlds.pokemon_colo.iso_helper.fsys_helper.FsysFileEntry import REL, StringTable, DataReadHelper
# For help formatting strings correctly in the ISO files

class PokemonString:
    def __init__(self, entry: REL | StringTable | BytesIO, message_id: int, table_start: int, is_dol : bool = False) -> None:
        """
        :param message_id: Internal ID of the message in the table
        :param table_start: The start of the entire string table in the file (including the US part)
        """
        self.message_length = 0
        if type(entry) == REL or is_dol:
            self.header_start = table_start
            self.id_table_start = table_start + 0x10
        elif type(entry) == StringTable:
            self.header_start = 0x0
            self.id_table_start = 0x10
        else:
            raise Exception("Pokemon string entry is not a REL or StringTable")
        self.message_location = -1
        self.dol_file = is_dol
        if is_dol:
            self.data = bytearray(entry.getvalue())
            self.header_start += 0x4
        else:
            self.data = entry.data
        self.error = ""
        self.string = self.read_string(message_id)
        self.character_name = False
        self.dialog_end = False

    def dol_message_location(self) -> int:
        if self.dol_file:
            return self.message_location
        return -1

    def read_string(self, message_id: int) -> str:
        current_loc = self.id_table_start
        while True:
            id_check = DataReadHelper.int_from_bytes(self.data, current_loc, 4)
            msg_offset = DataReadHelper.int_from_bytes(self.data, current_loc+4, 4)
            if id_check == message_id:
                self.message_location = msg_offset + self.header_start
                break
            else:
                current_loc += 4
        if self.message_location: # Check should never fail
            current_loc = self.message_location
            chunks = bytearray()
            self.message_length = 0
            read_bytes = DataReadHelper.int_from_bytes(self.data, current_loc, 2)
            while not read_bytes.to_bytes(2, byteorder="big") == b'\x00\x00':
                current_loc += 2
                chunks.extend(read_bytes.to_bytes(2, byteorder="big"))
                read_bytes = DataReadHelper.int_from_bytes(self.data, current_loc, 2)
            self.message_length = len(chunks)
            return chunks.decode("utf-16")
        else:
            self.error += "Should not happen\n"
            raise Exception("Pokemon String - Should never happen")

    def modify_string(self, new_string: str) -> None:
        self.string = new_string

    def debug(self) -> str:
        ret_str: str = "Pokemon String Debug\n------------\n"
        ret_str += f"Message Length: {self.message_length}\n"
        ret_str += f"Dol File: {self.dol_file}\n"
        ret_str += f"String: {self.get_final_string()}\n"
        ret_str += f"Error: {self.error}\n"
        return ret_str

    def enable_character_name(self) -> None:
        self.character_name = True

    def enable_dialog_end(self):
        self.dialog_end = True

    def get_final_string(self) -> bytes:
        final_string = b''
        if self.character_name:
            final_string += b'\xff\xff\x00+\x00 \x00'
        final_string += self.string.encode("utf-16be")
        if self.dialog_end:
            final_string += b'\x00\xff\xff\x00\x02'
        final_string += b'\x00\x00'
        return final_string

    def encode_to_iso(self) -> None | bytes:
        final_string = self.get_final_string()
        if len(final_string) > self.message_length:
            self.error += "The string is too long\n"
            raise Exception("The string trying to be written is too long")
        if self.dol_file:
            return final_string
        else:
            DataReadHelper.write_int_to_bytes(self.data, self.message_location, int.from_bytes(final_string, "big"), len(final_string))
            return None