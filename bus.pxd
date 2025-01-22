import cython
from cpu cimport CPU
from ppu cimport PPU
from cartridge cimport Cartridge

cdef class Bus:
    cdef int[0x2000] work_ram
    cdef int[0x7F] high_ram
    cdef public CPU cpu
    cdef public PPU ppu
    cdef public Cartridge cartridge
    cdef int[2] serial_data

    cpdef int read(self, int address)

    cpdef void write(self, int address, int value)

    @cython.locals(dst=int, offset=int, n=int)
    cdef void transfer_DMA(self, int src)