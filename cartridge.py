class Cartridge:
    def __init__(self, rom_path):
        self.rom_path = rom_path
        self.rom = None  # To store the entire ROM data
        self.header = {}  # To store parsed header information
        self.mbc_type = None  # Type of Memory Bank Controller
        self.rom_size = 0
        self.ram_size = 0
        self.current_rom_bank = 1  # Default ROM bank for bank switching
        self.current_ram_bank = 0  # Default RAM bank for bank switching
        self.ram = []  # To emulate cartridge RAM (if present)

        # Load and parse the ROM file
        self.load_rom()
        self.parse_header()

    def load_rom(self):
        """Load ROM file into memory."""
        with open(self.rom_path, "rb") as f:
            self.rom = f.read()

    def parse_header(self):
        """Parse the cartridge header for useful information."""
        if self.rom is None:
            raise ValueError("ROM not loaded.")

        # Extract header information based on known offsets
        # self.header["title"] = self.rom[0x0134:0x0144].decode("ascii").strip("\x00")
        self.header["cartridge_type"] = self.rom[0x0147]
        self.header["rom_size"] = self.rom[0x0148]
        self.header["ram_size"] = self.rom[0x0149]
        self.header["cgb_flag"] = self.rom[0x0143]
        self.header["checksum"] = self.rom[0x014D]

        # Decode ROM and RAM sizes
        self.rom_size = self.decode_rom_size(self.header["rom_size"])
        self.ram_size = self.decode_ram_size(self.header["ram_size"])

        # Determine MBC type
        self.mbc_type = self.get_mbc_type(self.header["cartridge_type"])

        # Initialize RAM if cartridge supports it
        if self.ram_size > 0:
            self.ram = [0x00] * self.ram_size

        # print("Titles: ", self.header["title"])
        print("cartridge_type: ", self.header["cartridge_type"])
        print("rom_size: ", self.header["rom_size"])
        print("ram_size: ", self.header["ram_size"])
        print("cgb_flag: ", self.header["cgb_flag"])
        print("some byte rom: ", self.rom[1])

    def decode_rom_size(self, rom_size_code):
        """Decode ROM size from header."""
        return 32 * 1024 * (2**rom_size_code)  # 32KB * 2^n

    def decode_ram_size(self, ram_size_code):
        """Decode RAM size from header."""
        ram_sizes = {
            0x00: 0,  # No RAM
            0x01: 2 * 1024,  # 2KB RAM
            0x02: 8 * 1024,  # 8KB RAM
            0x03: 32 * 1024,  # 32KB RAM
            0x04: 128 * 1024,  # 128KB RAM
            0x05: 64 * 1024,  # 64KB RAM
        }
        return ram_sizes.get(ram_size_code, 0)

    def get_mbc_type(self, cartridge_type):
        """Return the MBC type based on cartridge type."""
        mbc_types = {
            0x00: "ROM_ONLY",
            0x01: "MBC1",
            0x02: "MBC1+RAM",
            0x03: "MBC1+RAM+BATTERY",
            0x05: "MBC2",
            0x06: "MBC2+BATTERY",
            0x0F: "MBC3+TIMER+BATTERY",
            0x10: "MBC3+TIMER+RAM+BATTERY",
            0x11: "MBC3",
            0x12: "MBC3+RAM",
            0x13: "MBC3+RAM+BATTERY",
            0x19: "MBC5",
            0x1A: "MBC5+RAM",
            0x1B: "MBC5+RAM+BATTERY",
            0x1C: "MBC5+RUMBLE",
            0x1D: "MBC5+RUMBLE+RAM",
            0x1E: "MBC5+RUMBLE+RAM+BATTERY",
        }
        return mbc_types.get(cartridge_type, "UNKNOWN")

    def read_rom(self, address):
        """Read a byte from ROM, accounting for bank switching."""
        if address < 0x4000:
            # Fixed bank (Bank 0)
            return self.rom[address]
        elif 0x4000 <= address < 0x8000:
            # Switchable bank
            bank_offset = self.current_rom_bank * 0x4000
            return self.rom[bank_offset + (address - 0x4000)]
        # else:
        #     raise ValueError("Address out of ROM range.")

    def write_ram(self, address, value):
        """Write to RAM if supported."""
        if self.ram_size == 0:
            return  # Cartridge has no RAM

        if address < len(self.ram):
            self.ram[address] = value

    def read_ram(self, address):
        """Read from RAM if supported."""
        if self.ram_size == 0:
            return 0xFF  # Open bus behavior

        if address < len(self.ram):
            return self.ram[address]
        return 0xFF

    def switch_rom_bank(self, bank):
        """Switch to a new ROM bank (for MBC)."""
        if self.mbc_type == "MBC1":
            self.current_rom_bank = bank & 0x1F  # Typically 5-bit bank number for MBC1
        elif self.mbc_type == "MBC3":
            # MBC3 has 9-bit bank numbers, split into high/low byte
            if bank < 0x20:
                self.current_rom_bank = bank
            else:
                self.current_rom_bank = (bank & 0xFF) | (
                    (bank >> 8) & 0x01
                )  # High byte and low byte
        elif self.mbc_type == "MBC5":
            # MBC5 can handle up to 1024 ROM banks, uses 10-bit bank number
            self.current_rom_bank = bank & 0x3FF  # 10-bit bank number

    def switch_ram_bank(self, bank):
        """Switch to a new RAM bank (for MBC)."""
        if self.mbc_type in ["MBC1", "MBC3", "MBC5"] and self.ram_size > 0:
            self.current_ram_bank = bank

    def read(self, address):
        """Read from ROM or external RAM (if available)."""
        if 0x0000 <= address <= 0x3FFF:
            # Fixed bank (Bank 0) for ROM
            return self.read_rom(address)
        elif 0x4000 <= address <= 0x7FFF:
            # Switchable ROM bank
            return self.read_rom(address)
        elif 0xA000 <= address <= 0xBFFF:
            # External RAM (if supported)
            return self.read_ram(address)
        # else:
        #     raise ValueError(f"Invalid read address {address:#04x} in cartridge.")

    def write(self, address, value):
        """Write to ROM or external RAM (if available)."""
        if 0x0000 <= address <= 0x7FFF:
            # Writing to ROM region is typically not allowed, but mappers can allow writes.
            # Handle bank-switching or special writes depending on the MBC type.
            if self.mbc_type in ["MBC1", "MBC3", "MBC5"]:
                # MBCs may support writing to switch ROM banks or modify memory banks.
                pass  # Implement bank-switching logic if necessary for specific MBCs
            # else:
            #     raise ValueError(f"Invalid write address {address:#04x} in ROM region.")
        elif 0xA000 <= address <= 0xBFFF:
            # External RAM (writeable if the cartridge supports it)
            self.write_ram(address, value)
        # else:
        #     raise ValueError(f"Invalid write address {address:#04x} in cartridge.")

    # def __repr__(self):
    #     """Readable representation of the Cartridge."""
    #     return f"<Cartridge title='{self.header.get('title', 'Unknown')}' type='{self.mbc_type}' rom_size={self.rom_size} ram_size={self.ram_size}>"
