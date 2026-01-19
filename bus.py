from cpu import CPU
from ppu import PPU
import time

# from cartridge import Cartridge


class Bus:
    def __init__(self, cartridge):
        self.work_ram = [0] * 0x2000  # Work RAM (C000-DFFF)
        self.high_ram = [0] * 0x7F  # High RAM (FF80-FFFE)
        # self.oam = [0] * 0xA0  # Object Attribute Memory (FE00-FE9F)
        self.cpu = CPU(self)  # Reference to the CPU
        self.ppu = PPU(self)  # Reference to the PPU
        self.cartridge = cartridge  # The cartridge (ROM)
        self.serial_data = [0, 0]

    def read(self, address):
        """Read from memory or I/O."""
        if 0x0000 <= address <= 0x3FFF:
            # 16 KiB ROM Bank 00 (fixed bank from cartridge)
            return self.cartridge.read(address)
        elif 0x4000 <= address <= 0x7FFF:
            # 16 KiB ROM Bank 01-NN (switchable bank)
            return self.cartridge.read(address)
        elif 0x8000 <= address <= 0x9FFF:
            # 8 KiB Video RAM (VRAM)
            return self.ppu.read_vram(address)
        elif 0xA000 <= address <= 0xBFFF:
            # 8 KiB External RAM (Cartridge RAM, switchable if any)
            return self.cartridge.read_ram(address)
        elif 0xC000 <= address <= 0xCFFF:
            # 4 KiB Work RAM (Bank 0)
            return self.work_ram[address - 0xC000]
        elif 0xD000 <= address <= 0xDFFF:
            # 4 KiB Work RAM (Switchable bank in CGB mode)
            return self.work_ram[address - 0xC000]  # Assume single bank for simplicity
        elif 0xE000 <= address <= 0xFDFF:
            # Echo RAM (Mirror of C000-DDFF)
            return self.read(address - 0x2000)
        elif 0xFE00 <= address <= 0xFE9F:
            # Object Attribute Memory (OAM)
            return self.ppu.oam[address - 0xFE00]
        elif 0xFEA0 <= address <= 0xFEFF:
            # Unusable memory
            return 0  # Return 0 or raise an exception for invalid access
        elif 0xFF00 <= address <= 0xFF7F:
            # I/O Registers
            if address == 0xFF01:
                return self.serial_data[0]
            elif address == 0xFF02:
                return self.serial_data[1]
            elif 0xFF04 <= address <= 0xFF07:
                return self.cpu.timer.timer_read(address)
            elif address == 0xFF0F:
                return self.cpu.int_flags
            elif 0xFF40 <= address <= 0xFF4B:
                if address == 0xFF40:
                    return self.ppu.lcdc
                elif address == 0xFF41:
                    return self.ppu.lcdstat
                elif address == 0xFF42:
                    return self.ppu.scroll_y
                elif address == 0xFF43:
                    return self.ppu.scroll_x
                elif address == 0xFF44:
                    return self.ppu.ly
                elif address == 0xFF45:
                    return self.ppu.lyc
                elif address == 0xFF46:
                    # DMA
                    return 0x00
                elif address == 0xFF47:
                    return self.ppu.bg_palette
                elif address == 0xFF48:
                    return self.ppu.obj_palette[0]
                elif address == 0xFF49:
                    return self.ppu.obj_palette[1]
                elif address == 0xFF4A:
                    return self.ppu.win_y
                elif address == 0xFF4B:
                    return self.ppu.win_x
            return 0
        elif 0xFF80 <= address <= 0xFFFE:
            # High RAM (HRAM)
            return self.high_ram[address - 0xFF80]
        elif address == 0xFFFF:
            # Interrupt Enable Register
            return self.cpu.ie_register
        else:
            # Undefined memory address
            return 0

    def write(self, address, value):
        """Write to memory or I/O."""
        if 0x0000 <= address <= 0x7FFF:
            # ROM region (Cartridge), typically read-only but mappers can handle writes
            self.cartridge.write(address, value)
        elif 0x8000 <= address <= 0x9FFF:
            # 8 KiB Video RAM (VRAM)
            self.ppu.write_vram(address, value)
        elif 0xA000 <= address <= 0xBFFF:
            # 8 KiB External RAM (Cartridge RAM)
            self.cartridge.write_ram(address, value)
        elif 0xC000 <= address <= 0xCFFF:
            # 4 KiB Work RAM (Bank 0)
            self.work_ram[address - 0xC000] = value
        elif 0xD000 <= address <= 0xDFFF:
            # 4 KiB Work RAM (Switchable bank in CGB mode)
            self.work_ram[address - 0xC000] = value  # Assume single bank for simplicity
        elif 0xE000 <= address <= 0xFDFF:
            # Echo RAM (Mirror of C000-DDFF)
            self.write(address - 0x2000, value)
        elif 0xFE00 <= address <= 0xFE9F:
            # Object Attribute Memory (OAM)
            self.ppu.oam[address - 0xFE00] = value
        elif 0xFEA0 <= address <= 0xFEFF:
            # Unusable memory
            pass  # Ignore writes or raise an exception for invalid access
        elif 0xFF00 <= address <= 0xFF7F:
            # I/O Registers
            if address == 0xFF01:
                self.serial_data[0] = value
            elif address == 0xFF02:
                self.serial_data[1] = value
            elif 0xFF04 <= address <= 0xFF07:
                self.cpu.timer.timer_write(address, value)
            elif address == 0xFF0F:
                self.cpu.int_flags = value
            elif 0xFF40 <= address <= 0xFF4B:
                if address == 0xFF40:
                    self.ppu.lcdc = value
                elif address == 0xFF41:
                    self.ppu.lcdstat = value
                elif address == 0xFF42:
                    self.ppu.scroll_y = value
                elif address == 0xFF43:
                    self.ppu.scroll_x = value
                elif address == 0xFF44:
                    self.ppu.ly = value
                elif address == 0xFF45:
                    self.ppu.lyc = value
                elif address == 0xFF46:
                    self.transfer_DMA(value)
                elif address == 0xFF47:
                    self.ppu.bg_palette = value
                    self.ppu.update_palette(value, 0)
                elif address == 0xFF48:
                    self.ppu.obj_palette[0] = value
                    self.ppu.update_palette(value & 0b11111100, 1)
                elif address == 0xFF49:
                    self.ppu.obj_palette[1] = value
                    self.ppu.update_palette(value & 0b11111100, 1)
                elif address == 0xFF4A:
                    self.ppu.win_y = value
                elif address == 0xFF4B:
                    self.ppu.win_x = value

        elif 0xFF80 <= address <= 0xFFFE:
            # High RAM (HRAM)
            self.high_ram[address - 0xFF80] = value
        elif address == 0xFFFF:
            # Interrupt Enable Register
            self.cpu.ie_register = value

    def transfer_DMA(self, src):
        # http://problemkaputt.de/pandocs.htm#lcdoamdmatransfers
        dst = 0xFE00
        offset = src * 0x100
        for n in range(0xA0):
            self.write(dst + n, self.read(n + offset))

    def push_to_stack(self, value):
        self.write(self.cpu.registers["SP"] - 1, value >> 8)
        self.write(self.cpu.registers["SP"] - 2, value & 0xFF)
        self.cpu.registers["SP"] -= 2

    def pop_from_stack(self) -> int:
        value = self.read(self.cpu.registers["SP"])
        value += self.read(self.cpu.registers["SP"] + 1) << 8
        self.cpu.registers["SP"] += 2
        return value

    def load_u8(self):
        value = self.read(self.cpu.registers["PC"])
        self.cpu.registers["PC"] += 1
        return value

    def load_i8(self):
        value = self.read(self.cpu.registers["PC"])
        self.cpu.registers["PC"] += 1
        return int.from_bytes(bytes([value]), byteorder="little", signed=True)

    def load_u16(self):
        b = bytes(
            [
                self.read(self.cpu.registers["PC"]),
                self.read(self.cpu.registers["PC"] + 1),
            ]
        )
        self.cpu.registers["PC"] += 2
        return int.from_bytes(b, byteorder="little")

    def get_register(self, register_name):
        if register_name == "SP":
            return self.cpu.registers["SP"]
        if len(register_name) == 2:
            return (self.cpu.registers[register_name[0]] << 8) + self.cpu.registers[
                register_name[1]
            ]
        return self.cpu.registers[register_name]

    def set_register(self, register_name, value):
        if register_name == "SP":
            self.cpu.registers["SP"] = value
            return
        if len(register_name) == 2:
            self.set_register(register_name[0], value >> 8)
            self.set_register(register_name[1], value & 0xFF)
            return
        value = value & 0xFF

        if register_name == "F":
            value = value & 0xF0

        self.cpu.registers[register_name] = value

    def decrement(self, register_name):
        self.set_register(register_name, self.get_register(register_name) - 1)

    def increment(self, register_name):
        self.set_register(register_name, self.get_register(register_name) + 1)

    def set_bit(self, register_name, bit, value):
        if value:
            self.cpu.registers[register_name] = self.cpu.registers[register_name] | (
                1 << bit
            )
        else:
            self.cpu.registers[register_name] = self.cpu.registers[register_name] & ~(
                1 << bit
            )

    def get_bit(self, register_name, bit) -> bool:
        return bool(self.cpu.registers[register_name] & (1 << bit))

    def get_flag_condition(self, key):

        if len(key) == 2 and key.startswith("N"):
            return not self.get_flag_condition(key[1:])

        # Zero
        # This bit is set when the result of a math operation is zero
        # or two values match when using the CP instruction.
        if key == "Z":
            return self.get_bit("F", 7)

        # Subtract
        # This bit is set if a subtraction was performed in the last math instruction.
        elif key == "N":
            return self.get_bit("F", 6)

        # Half Carry
        # This bit is set if a carry occurred from the lower nibble in the last math operation.
        elif key == "H":
            return self.get_bit("F", 5)

        # Carry
        # This bit is set if a carry occurred from the last math operation or if register A is the smaller value
        # when executing the CP instruction.
        elif key == "C":
            return self.get_bit("F", 4)

        else:
            raise ValueError(f"Unhandled register flag: '{key}'")
