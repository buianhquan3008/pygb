# cython: profile=True
import cython
from bus cimport Bus


cdef dict OPCODE_TABLE
cdef dict EXTENDED_OPCODE_TABLE

cpdef int fetch_decode_execute(Bus motherboard)

@cython.locals(opcode=int, opcode_2=int, value=int, address=int, relative_address=int)
cpdef _fetch_and_decode_instruction(Bus motherboard)
