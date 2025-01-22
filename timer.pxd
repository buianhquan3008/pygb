import cython

cdef class Timer:
    # Declare class variables with 'cdef' and type annotations
    cdef int div
    cdef int tima
    cdef int tma
    cdef int tac
    cdef cpu  # Assuming 'cpu' is another class type passed to the constructor

    # Declare method signatures with Cython typing
    @cython.locals(prev_div=int, timer_update=cython.bint, condition=int)
    cdef void tick(self)

    cdef void timer_write(self, int address, int value)

    cdef int timer_read(self, int address)