import cython

cdef list COLORS_DEFAULT

cdef class PPU:
    cdef bus
    cdef public int lcdc
    cdef int lcdstat
    cdef int scroll_x
    cdef int scroll_y
    cdef int ly
    cdef int lyc
    cdef int bg_palette
    cdef int[2] obj_palette
    cdef int win_x
    cdef int win_y
    cdef list bg_color
    cdef list sp1_color
    cdef list sp2_color
    cdef public int[0x2000] vram
    cdef public int[160] oam
    cdef list sprites

    cdef PixelFifoContext pfc 
    cdef public int current_frame
    cdef int line_ticks
    cdef public list screen_buffer

    @cython.locals(x=int)
    cdef void update_palette(self, int palette, int pal)
    cdef int read_vram(self, int address)
    cdef void write_vram(self, int address, int value)
    cdef int lcds_mode(self)
    cpdef public void ppu_tick(self)
    cdef void ppu_mode_oam(self)
    cdef void ppu_mode_xfer(self)
    cdef void ppu_mode_vblank(self)
    cdef void ppu_mode_hblank(self)
    cdef void bit_set(self, int a, int n, int on)
    cpdef cython.bint bit(self, int a, int n)
    cdef int lcds_lyc(self)
    cdef void lcds_lyc_set(self, int b)
    cdef int lcds_stat_int(self, int src)
    cdef void lcds_mode_set(self, int mode)
    cdef void increment_ly(self)
    @cython.locals(next=FifoEntry)
    cdef void pixel_fifo_push(self, tuple value)
    @cython.locals(poped=FifoEntry, val=tuple)
    cdef tuple pixel_fifo_pop(self)
    @cython.locals(x=int, i=int, hi=int, lo=int, bit=int, color=tuple)
    cdef cython.bint pipeline_fifo_add(self)
    cdef int lcdc_bgw_enable(self)
    cdef int lcdc_bg_map_area(self)
    cdef int lcdc_bgw_data_area(self)
    @cython.locals(fetch_state=int, address=int)
    cdef void pipeline_fetch(self)
    @cython.locals(pixel_data=tuple)
    cdef void pipeline_push_pixel(self)
    cdef void pipeline_process(self)
    cdef void pipeline_fifo_reset(self)

cdef class FifoEntry:
    cdef tuple value
    cdef FifoEntry next

cdef class Fifo:
    cdef FifoEntry head
    cdef FifoEntry tail
    cdef int size

cdef class PixelFifoContext:
    cdef int cur_fetch_state
    cdef Fifo pixel_fifo
    cdef int line_x
    cdef int pushed_x
    cdef int fetch_x
    cdef int[3] bgw_fetch_data
    cdef int[6] fetch_entry_data
    cdef int map_y
    cdef int map_x
    cdef int tile_y
    cdef int fifo_x






    



    