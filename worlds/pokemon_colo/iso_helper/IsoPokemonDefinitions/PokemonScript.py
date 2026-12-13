from worlds.pokemon_colo.iso_helper.fsys_helper.FsysFileEntry import SCD, DataReadHelper

class PokemonScript:
    """
    ONLY use these functions on a script file once you have located the correct area you need to modify
    """
    def __init__(self, scd_entry: SCD) -> None:
        self.scd: SCD = scd_entry

    def modify_script_item(self, pos: int, item_id: int) -> None:
        """
        :param pos: The byte position in the SCD file
        :param item_id: The id of the item from the item ID list
        """
        true_id = item_id
        if true_id >= 349:
            item_id += 151
        return DataReadHelper.write_int_to_bytes(self.scd.data, pos, true_id, 2)

    def get_instruction_length(self, instruction_id: int) -> int:
        match instruction_id:
            case 0x3 | 0x10:
                return 4
            case 0x5:
                return 1
            case 0x6 | 0x25 | 0x7:
                return 5
            case 0x8:
                return 6
            case 0x14 | 0x1F | 0x17 | 0x22 | 0x1E:
                return 3
            case 0x11:
                return 2
            case 0x4:
                return 9
        return -1

    def replace_instruction(self, pos: int, new_instruction: int, args: int) -> None:
        """"
        replace an instruction in the SCD file with the same OP code
        :param pos: The byte position in the SCD file
        :param new_instruction: The OP code of the new instruction
        :param args: The new instruction arguments in int form. i.e. to callstd argc=2, it would be 0x010002 (if new_instruction is 0, 1, or 5 any int will work)
        """
        old_instruction = DataReadHelper.int_from_bytes(self.scd.data, pos, 1)
        instruction_length = self.get_instruction_length(old_instruction)
        if instruction_length == -1:
            raise Exception(f"Invalid instruction OP code at pos location: {old_instruction}")
        instruction = b''
        instruction += new_instruction.to_bytes(1, byteorder='big')
        for _ in range(instruction_length-1):
            instruction += b'\x00'
        if new_instruction == (0x0 or 0x5 or 0x1):
            return DataReadHelper.write_int_to_bytes(self.scd.data, pos, int.from_bytes(instruction), instruction_length)
        instruction_bytes = bytearray(instruction)
        arg_bytes = bytearray(args.to_bytes(instruction_length))
        if len(arg_bytes) != instruction_length:
            raise Exception(f"Invalid instruction arguments length: {len(arg_bytes)}")
        arg_bytes.reverse()
        arg_bytes.pop()
        arg_bytes.reverse()
        for i in range(len(arg_bytes)):
            instruction_bytes[1+i] = arg_bytes[i]
        return DataReadHelper.write_int_to_bytes(self.scd.data, pos, int.from_bytes(bytes(instruction_bytes)), instruction_length)