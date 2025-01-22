import cython

cdef class Emulator:
    cdef cartridge
    cdef bus
    cdef _last_draw

    cdef void load_rom(self, str rom_path)

    @cython.locals(scale=int, width=int, height=int, scaled_width=int, scaled_height=int, surface=object, pixel_array=object, i=int, scaled_surface=object, x=int, y=int)
    cdef void ui_update(self, list video_buffer, object screen)

    #cpdef void render_thread(self)

    @cython.locals(frame_rate=int, screen=object, prev_frame=int, frame_time=double, last_render_time=object)
    cpdef void run_with_rom(self, str rom_path)

