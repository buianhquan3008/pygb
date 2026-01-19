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
    cdef _screen
    cdef int[160 * 144 * 3] _pixel_buffer
    cdef int[160 * 144] _bg_pixel_color_indices
    cdef _tiledata_surface
    cdef _joypad
    cdef int _last_draw
    cdef int _last_draw_debug
    cdef list _colors
    cdef int _color_map_index

    cdef int _key_down
    cdef int _key_up
    cdef int _key_left
    cdef int _key_right
    cdef int _key_start
    cdef int _key_select
    cdef int _key_a
    cdef int _key_b

    cpdef int advance_one_scanline(self)
    @cython.locals(current_time=int)
    cdef _redraw_screen(self)
    # TODO optimize _draw_line with more static local vars
    @cython.locals(bg_window_tile_data_select=int, tile_byte_size=int, bg_colors=list, sprite_colors_0=list, sprite_colors_1=list, bg_tilemap_address=int, bg_tile_hor_index=int, bg_tile_ver_index=int, tile_index=int)
    cdef _draw_line(self)
    @cython.locals(byte_offset=int, line_lsb=int, line_msb=int, lsb=int, msb=int, color_index=int, screen_pixel_x=int, buffer_offset=int, x=int, color=tuple, screen_position=int[2])
    cdef _draw_tile_line(self, list colors, int offset_x, int y_inside_tile, int tile_offset, bint sprite, bint x_flip, bint sprite_covered_by_bg)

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
    cdef pixel_fifo
    cdef int line_x
    cdef int pushed_x
    cdef int fetch_x
    cdef int[3] bgw_fetch_data
    cdef int[6] fetch_entry_data
    cdef int map_y
    cdef int map_x
    cdef int tile_y
    cdef int fifo_x






    



    