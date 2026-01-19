import pygame
from collections import deque

# COLORS_DEFAULT = [0xFFFFFFFF, 0xFFAAAAAA, 0xFF555555, 0xFF000000]
# [(255, 255, 255), (192, 192, 192), (96, 96, 96), (0, 0, 0)]
COLORS_DEFAULT = [(255, 255, 255), (170, 170, 170), (85, 85, 85), (0, 0, 0)]
MODE_HBLANK = 0
MODE_VBLANK = 1
MODE_OAM = 2
MODE_XFER = 3
SS_HBLANK = 1 << 3
SS_VBLANK = 1 << 4
SS_OAM = 1 << 5
SS_LYC = 1 << 6

IT_VBLANK = 1 << 0  # Bit 0
IT_LCD_STAT = 1 << 1  # Bit 1
IT_TIMER = 1 << 2  # Bit 2
IT_SERIAL = 1 << 3  # Bit 3
IT_JOYPAD = 1 << 4  # Bit 4

# fetch_state
FS_TILE = 0
FS_DATA0 = 1
FS_DATA1 = 2
FS_IDLE = 3
FS_PUSH = 4

# target_frame_time = 1000 / 60

from pygame.surface import Surface


class PPU:
    def __init__(self, bus):
        self.bus = bus
        # registers
        self.lcdc = 0x91  # LCD control register
        self.lcdstat = 0x02  # LCD status register
        self.scroll_x = 0  # Horizontal scrolling position
        self.scroll_y = 0  # Vertical scrolling position
        self.ly = 0  # LY register (current scanline)
        self.lyc = 0  # LYC register (LYC=LY interrupt)
        self.bg_palette = 0xFC
        self.obj_palette = [0xFF, 0xFF]
        self.win_x = 0
        self.win_y = 0
        self.bg_color = COLORS_DEFAULT.copy()
        self.sp1_color = COLORS_DEFAULT.copy()
        self.sp2_color = COLORS_DEFAULT.copy()
        ####
        self.vram = [0] * 0x2000  # VRAM - 8KB for tiles and background maps
        self.oam = [0] * 160  # OAM (sprite data) - 40 sprites, 4 bytes each
        self.sprites = [0] * 40  # List of sprite attributes

        self.pfc = PixelFifoContext()
        self.current_frame = 0
        self.line_ticks = 0
        # self.screen_buffer = np.zeros(
        #     (144, 160, 3), dtype=np.uint8
        # )  # Screen buffer for rendering (144x160 RGB)
        # self.screen_buffer = np.zeros(160 * 140, dtype=np.uint32)  # Buffer 1D như C
        self.screen_buffer = [(0, 0, 0)] * 160 * 144
        # self.prev_frame_time = 0
        # self.start_timer = 0
        # self.frame_count = 0

        screen_resolution = (160, 144)
        self._screen = pygame.display.set_mode(
            (screen_resolution[0] * 2, screen_resolution[1] * 2)
        )
        self._pixel_buffer = [0] * 160 * 144 * 3
        self._bg_pixel_color_indices = [0] * 160 * 144
        self._tiledata_surface = Surface((256, 256))
        self._screen.fill((0, 0, 0))
        pygame.init()
        pygame.display.update()
        self._last_draw = pygame.time.get_ticks()

    def update_palette(self, palette_data, pal):
        if pal == 0:
            for x in range(4):
                self.bg_color[x] = COLORS_DEFAULT[(palette_data >> (x * 2)) & 0b11]
        if pal == 1:
            for x in range(4):
                self.sp1_color[x] = COLORS_DEFAULT[(palette_data >> (x * 2)) & 0b11]
        if pal == 2:
            for x in range(4):
                self.sp2_color[x] = COLORS_DEFAULT[(palette_data >> (x * 2)) & 0b11]

    def read_vram(self, address):
        """Read from VRAM"""
        return self.vram[address - 0x8000]

    def write_vram(self, address, value):
        """Write to VRAM"""
        self.vram[address - 0x8000] = value

    def lcds_mode(self):
        return self.lcdstat & 0b11

    def ppu_tick(self):
        self.line_ticks += 1
        # print(f"Ticks: {self.line_ticks}, Mode: {self.lcds_mode()}")
        if self.lcds_mode() == MODE_OAM:
            self.ppu_mode_oam()
        elif self.lcds_mode() == MODE_XFER:
            self.ppu_mode_xfer()
        elif self.lcds_mode() == MODE_VBLANK:
            self.ppu_mode_vblank()
        elif self.lcds_mode() == MODE_HBLANK:
            self.ppu_mode_hblank()

    def ppu_mode_oam(self):
        if self.line_ticks >= 80:
            self.lcds_mode_set(MODE_XFER)
            self.pfc.cur_fetch_state = FS_TILE
            self.pfc.line_x = 0
            self.pfc.fetch_x = 0
            self.pfc.pushed_x = 0
            self.pfc.fifo_x = 0

    def ppu_mode_xfer(self):
        self.pipeline_process()
        if self.pfc.pushed_x >= 160:
            self.pipeline_fifo_reset()
            self.lcds_mode_set(MODE_HBLANK)

            if self.lcds_stat_int(SS_HBLANK):
                self.bus.cpu.cpu_request_interrupt(IT_LCD_STAT)

    def ppu_mode_vblank(self):
        if self.line_ticks >= 456:
            self.increment_ly()
            if self.ly >= 154:
                self.lcds_mode_set(MODE_OAM)
                self.ly = 0
            self.line_ticks = 0

    def ppu_mode_hblank(self):
        if self.line_ticks >= 456:
            self.increment_ly()
            if self.ly >= 144:
                self.lcds_mode_set(MODE_VBLANK)

                self.bus.cpu.cpu_request_interrupt(IT_VBLANK)

                if self.lcds_stat_int(SS_VBLANK):
                    self.bus.cpu.cpu_request_interrupt(IT_LCD_STAT)

                self.current_frame += 1
                ### calc FPS...
            else:
                self.lcds_mode_set(MODE_OAM)
            self.line_ticks = 0

    def bit_set(self, a, n, on):
        if on:
            a |= 1 << n
        else:
            a &= ~(1 << n)

    def bit(self, a, n):
        return 1 if (a & (1 << n)) else 0

    def lcds_lyc(self):
        return self.bit(self.lcdstat, 2)

    def lcds_lyc_set(self, b):
        self.bit_set(self.lcdstat, 2, b)

    def lcds_stat_int(self, src):
        return self.lcdstat & src

    def lcds_mode_set(self, mode):
        self.lcdstat &= ~0b11
        self.lcdstat |= mode
        # self.lcd_mode = mode

    def increment_ly(self):
        self.ly += 1
        if self.ly == self.lyc:
            self.lcds_lyc_set(1)
            if self.lcds_stat_int(SS_LYC):
                self.bus.cpu.cpu_request_interrupt(IT_LCD_STAT)
        else:
            self.lcds_lyc_set(0)

    def pixel_fifo_push(self, value):
        self.pfc.pixel_fifo.append(value)

    def pixel_fifo_pop(self):
        if len(self.pfc.pixel_fifo) == 0:
            raise ValueError("ERR IN PIXEL FIFO!")

        return self.pfc.pixel_fifo.popleft()

    def pipeline_fifo_add(self):
        if len(self.pfc.pixel_fifo) > 8:
            return False
        x = self.pfc.fetch_x - (8 - (self.scroll_x % 8))
        for i in range(8):
            bit = 7 - i
            hi = 1 if self.pfc.bgw_fetch_data[1] & (1 << bit) else 0
            lo = (1 if self.pfc.bgw_fetch_data[2] & (1 << bit) else 0) << 1

            color = self.bg_color[hi | lo]

            if x >= 0:
                self.pixel_fifo_push(color)
                self.pfc.fifo_x += 1

        return True

    def lcdc_bgw_enable(self):
        return self.bit(self.lcdc, 0)

    # def lcdc_lcd_enable(self):
    #     return self.bit(self.lcdc, 7)

    def lcdc_bg_map_area(self):
        return 0x9C00 if self.bit(self.lcdc, 3) else 0x9800

    def lcdc_bgw_data_area(self):
        return 0x8000 if self.bit(self.lcdc, 4) else 0x8800

    def pipeline_fetch(self):
        fetch_state = self.pfc.cur_fetch_state
        if fetch_state == FS_TILE:
            if self.lcdc_bgw_enable():
                address = (
                    self.lcdc_bg_map_area()
                    + (self.pfc.map_x // 8)
                    + (((self.pfc.map_y // 8)) * 32)
                )
                self.pfc.bgw_fetch_data[0] = self.bus.read(address)
                if self.lcdc_bgw_data_area() == 0x8800:
                    self.pfc.bgw_fetch_data[0] = (
                        self.pfc.bgw_fetch_data[0] + 128
                    ) % 256

            self.pfc.cur_fetch_state = FS_DATA0
            self.pfc.fetch_x += 8
        elif fetch_state == FS_DATA0:
            address = (
                self.lcdc_bgw_data_area()
                + self.pfc.bgw_fetch_data[0] * 16
                + self.pfc.tile_y
            )
            self.pfc.bgw_fetch_data[1] = self.bus.read(address)
            self.pfc.cur_fetch_state = FS_DATA1
        elif fetch_state == FS_DATA1:
            address = (
                self.lcdc_bgw_data_area()
                + self.pfc.bgw_fetch_data[0] * 16
                + self.pfc.tile_y
                + 1
            )
            self.pfc.bgw_fetch_data[2] = self.bus.read(address)
            self.pfc.cur_fetch_state = FS_IDLE
        elif fetch_state == FS_IDLE:
            self.pfc.cur_fetch_state = FS_PUSH
        elif fetch_state == FS_PUSH:
            if self.pipeline_fifo_add():
                self.pfc.cur_fetch_state = FS_TILE

    def pipeline_push_pixel(self):
        if len(self.pfc.pixel_fifo) > 8:
            pixel_data = self.pixel_fifo_pop()
            if self.pfc.line_x >= (self.scroll_x % 8):
                self.screen_buffer[self.pfc.pushed_x + self.ly * 160] = pixel_data
                self.pfc.pushed_x += 1
            self.pfc.line_x = self.pfc.fetch_x + 1

    def pipeline_process(self):
        self.pfc.map_y = self.ly + self.scroll_y
        self.pfc.map_x = self.pfc.fetch_x + self.scroll_x
        self.pfc.tile_y = ((self.ly + self.scroll_y) % 8) * 2
        if not (self.line_ticks & 1):
            self.pipeline_fetch()

        self.pipeline_push_pixel()

    def pipeline_fifo_reset(self):
        self.pfc.pixel_fifo.clear()

    #######################################

    def advance_one_scanline(self):

        self.ly = (self.ly + 1) % 154

        interrupt_flag = 0

        if self.ly == self.lyc:
            self.lcdstat |= 0b0000_0100
            if self.lcdstat & 0b0100_0000:
                interrupt_flag |= 0b0000_0010  # LCDC STAT interrupt
        else:
            self.lcdstat &= 0b1111_1011

        if self.ly < 144:
            self._redraw_screen()
            # PPU mode = 0 (H-Blank)
            self.lcdstat &= 0b1111_1100

            # STAT.3 (Mode 0 STAT Interrupt Enable)
            if self.lcdstat & 0b0000_1000:
                interrupt_flag |= 0b0000_0010  # LCDC STAT interrupt

        else:
            # PPU mode = 1 (V-Blank)
            self.lcdstat = self.lcdstat & 0b1111_1101 | 0b0000_0001

            if self.ly == 144:
                interrupt_flag |= 0b0000_0001  # V-Blank interrupt

                # STAT.4 (Mode 1 STAT Interrupt Enable)
                if self.lcdstat & 0b0001_0000:
                    interrupt_flag |= 0b0000_0010  # LCDC STAT interrupt

        return interrupt_flag

    def _redraw_screen(self):
        # try:
        current_time = pygame.time.get_ticks()

        # Is LCD enabled
        if self.lcdc & 0b1000_0000:
            self._draw_line()
        else:
            return

        # Here we limit FPS to get better performance
        if current_time > self._last_draw + 50:
            self._last_draw = current_time
            main_surface = pygame.image.frombuffer(
                bytearray(self._pixel_buffer), (160, 144), "RGB"
            )
            main_surface = pygame.transform.scale2x(main_surface)
            self._screen.blit(main_surface, (0, 0))
            pygame.display.update()

        # except BaseException as e:
        #     raise Exception(f"Pygame frame error: {repr(e)}")

    def _draw_line(self):

        if self.lcdc & 0b0000_0100:  # sprite size mode
            raise ValueError("TODO: Support tall sprite mode")

        bg_window_tile_data_select = self.lcdc & 0b0001_0000
        tile_byte_size = 16

        if self.lcdc & 0b0000_0001:  # BG / window enabled

            # bg_colors = [
            #     self._colors[(self.BGP & 0b0000_0011)],
            #     self._colors[(self.BGP & 0b0000_1100) >> 2],
            #     self._colors[(self.BGP & 0b0011_0000) >> 4],
            #     self._colors[(self.BGP & 0b1100_0000) >> 6],
            # ]

            if self.lcdc & 0b0000_1000:
                bg_tilemap_address = 0x9C00 - 0x8000  # offset within VRAM
            else:
                bg_tilemap_address = 0x9800 - 0x8000  # offset within VRAM

            bg_tile_ver_index = ((self.scroll_y + self.ly) // 8) % 32
            y_inside_tile = (self.scroll_y + self.ly) % 8
            for bg_tile_hor_index in range(32):
                bg_tile_index = bg_tile_ver_index * 32 + bg_tile_hor_index
                tile_index = self.vram[bg_tilemap_address + bg_tile_index]
                if bg_window_tile_data_select == 0:
                    tile_offset = _tile_offset_8800_method(tile_byte_size, tile_index)
                else:
                    tile_offset = _tile_offset_8000_method(tile_byte_size, tile_index)

                offset_x = bg_tile_hor_index * 8 - self.scroll_x

                # Background tile wraps around
                if offset_x < -8:
                    offset_x += 256

                if offset_x < 160:
                    self._draw_tile_line(
                        self.bg_color,
                        offset_x,
                        y_inside_tile,
                        tile_offset,
                        False,
                        False,
                        False,
                    )

            if self.lcdc & 0b0010_0000:  # Window enabled

                if self.lcdc & 0b0100_0000:
                    window_tilemap_address = 0x9C00 - 0x8000  # offset within VRAM
                else:
                    window_tilemap_address = 0x9800 - 0x8000  # offset within VRAM

                window_tile_ver_index = (self.ly - self.win_y) // 8
                y_inside_tile = (self.ly - self.win_y) % 8
                if 0 <= window_tile_ver_index < 32:
                    for window_tile_hor_index in range(32):
                        window_tile_index = (
                            window_tile_ver_index * 32 + window_tile_hor_index
                        )
                        tile_index = self.vram[
                            window_tilemap_address + window_tile_index
                        ]
                        if bg_window_tile_data_select == 0:
                            tile_offset = _tile_offset_8800_method(
                                tile_byte_size, tile_index
                            )
                        else:
                            tile_offset = _tile_offset_8000_method(
                                tile_byte_size, tile_index
                            )

                        offset_x = window_tile_hor_index * 8 + self.win_x - 7

                        if -8 <= offset_x <= 160:
                            self._draw_tile_line(
                                self.bg_color,
                                offset_x,
                                y_inside_tile,
                                tile_offset,
                                False,
                                False,
                                False,
                            )

        if self.lcdc & 0b0000_0010:  # Sprites enabled

            # sprite_colors_0 = [
            #     self._colors[(self.OBP0 & 0b0000_0011)],
            #     self._colors[(self.OBP0 & 0b0000_1100) >> 2],
            #     self._colors[(self.OBP0 & 0b0011_0000) >> 4],
            #     self._colors[(self.OBP0 & 0b1100_0000) >> 6],
            # ]

            # sprite_colors_1 = [
            #     self._colors[(self.OBP1 & 0b0000_0011)],
            #     self._colors[(self.OBP1 & 0b0000_1100) >> 2],
            #     self._colors[(self.OBP1 & 0b0011_0000) >> 4],
            #     self._colors[(self.OBP1 & 0b1100_0000) >> 6],
            # ]

            sprites_drawn = 0

            for spr_index in range(40):

                if sprites_drawn == 10:
                    break

                spr_offset = spr_index * 4
                spr_screen_y = self.oam[spr_offset] - 16

                # Check if the sprite has any pixels on the line we're drawing at the moment
                # (Support for tall sprites should be added here)
                if self.ly - 7 <= spr_screen_y <= self.ly:
                    spr_screen_x = self.oam[spr_offset + 1] - 8

                    if -8 < spr_screen_x < 160:

                        sprites_drawn += 1

                        tile_index = self.oam[spr_offset + 2]
                        sprite_flags = self.oam[spr_offset + 3]

                        sprite_covered_by_bg = bool(sprite_flags & 0b1000_0000)
                        x_flip = bool(sprite_flags & 0b0010_0000)
                        colors = (
                            self.sp1_color
                            if sprite_flags & 0b0001_0000
                            else self.sp2_color
                        )

                        tile_offset = _tile_offset_8000_method(
                            tile_byte_size, tile_index
                        )

                        y_inside_tile = self.ly - spr_screen_y
                        if sprite_flags & 0b0100_0000:  # Y-flip
                            y_inside_tile = 7 - y_inside_tile

                        self._draw_tile_line(
                            colors,
                            spr_screen_x,
                            y_inside_tile,
                            tile_offset,
                            True,
                            x_flip,
                            sprite_covered_by_bg,
                        )

    def _draw_tile_line(
        self,
        colors,
        offset_x,
        y_inside_tile,
        tile_offset,
        sprite: bool,
        x_flip: bool,
        sprite_covered_by_bg: bool,
    ):

        byte_offset = tile_offset + y_inside_tile * 2
        line_lsb = self.vram[byte_offset]
        line_msb = self.vram[byte_offset + 1]
        for x in range(8):
            lsb = (line_lsb & (1 << (7 - x))) >> (7 - x)
            msb = (line_msb & (1 << (7 - x))) >> (7 - x)
            color_index = (msb << 1) + lsb
            if sprite and color_index == 0:
                # transparent pixel
                continue

            if x_flip:
                screen_pixel_x = offset_x + 7 - x
            else:
                screen_pixel_x = offset_x + x

            if 0 <= screen_pixel_x < 160:
                pixel_index = self.ly * 160 + screen_pixel_x
                buffer_offset = pixel_index * 3
                if not sprite:
                    self._bg_pixel_color_indices[pixel_index] = color_index
                elif sprite_covered_by_bg:
                    if self._bg_pixel_color_indices[pixel_index] != 0:
                        continue
                color = colors[color_index]
                self._pixel_buffer[buffer_offset] = color[0]
                self._pixel_buffer[buffer_offset + 1] = color[1]
                self._pixel_buffer[buffer_offset + 2] = color[2]


class FifoEntry:
    def __init__(self, value, next_entry=None):
        self.value = value  # 32-bit color value
        self.next = next_entry


# Class for fifo
class Fifo:
    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0


class PixelFifoContext:
    def __init__(self):
        self.cur_fetch_state = FS_TILE
        self.pixel_fifo = deque()
        self.line_x = 0
        self.pushed_x = 0
        self.fetch_x = 0
        self.bgw_fetch_data = [0] * 3
        self.fetch_entry_data = [0] * 6
        self.map_y = 0
        self.map_x = 0
        self.tile_y = 0
        self.fifo_x = 0


def _tile_offset_8800_method(tile_byte_size, tile_number):
    # The "8800 method" uses $9000 as its base pointer and uses a signed addressing,
    # meaning that tiles 0-127 are in block 2, and tiles -128 to -1 are in block 1,
    # or to put it differently, "8800 addressing" takes tiles 0-127 from block 2
    # and tiles 128-255 from block 1.
    signed_offset = tile_number if tile_number < 128 else tile_number - 256
    tile_offset = 0x9000 + signed_offset * tile_byte_size - 0x8000  # offset within VRAM
    return tile_offset


def _tile_offset_8000_method(tile_byte_size, tile_number):
    # The "8000 method" uses $8000 as its base pointer and uses an unsigned addressing,
    # meaning that tiles 0-127 are in block 0, and tiles 128-255 are in block 1.
    tile_offset = 0x8000 + tile_number * tile_byte_size - 0x8000  # offset within VRAM
    return tile_offset
