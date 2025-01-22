import cython

cdef class Cartridge:
    cdef str rom_path  # The path to the ROM file
    cdef object rom  # To store the entire ROM data (type object since it can be a byte array or similar)
    cdef dict header  # To store parsed header information
    cdef object mbc_type  # Type of Memory Bank Controller (object type for flexibility)
    cdef double rom_size  # Size of the ROM
    cdef double ram_size  # Size of the RAM
    cdef int current_rom_bank  # Current ROM bank
    cdef int current_ram_bank  # Current RAM bank
    cdef list ram  # To emulate cartridge RAM (if present)

    @cython.locals(f=object)
    cdef void load_rom(self)

    cdef void parse_header(self)

    cdef cython.double decode_rom_size(self, int rom_size_code)

    @cython.locals(ram_sizes=dict)
    cdef double decode_ram_size(self, int ram_size_code)

    @cython.locals(mbc_types=dict)
    cdef str get_mbc_type(self, int cartridge_type)

    @cython.locals(bank_offset=int)
    cdef int read_rom(self, int address)

    cdef void write_ram(self, int address, int value)

    cdef int read_ram(self, int address)

    cdef void switch_rom_bank(self, int bank)

    cdef void switch_ram_bank(self, int bank)

    cdef int read(self, int address)

    cdef void write(self, int address, int value)




