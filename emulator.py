import pygame
from bus import Bus
from cartridge import Cartridge
import logging
import time
from instruction_decoding import fetch_decode_execute

import threading
import queue


class Emulator:
    def __init__(self):
        # self.bus = Bus()  # Initialize the Bus
        # self.cycles = 0  # Total cycles accumulated by CPU
        # self.ppu_cycles = 0  # PPU cycles
        # self.cpu_cycles_per_frame = 4194304 // 60  # CPU cycles per frame (for 60 FPS)
        # self.ppu_cycles_per_frame = (
        #     70224  # Number of PPU cycles per frame (456 * 144 scanlines)
        # )
        self.pre_time = time.perf_counter()

    def load_rom(self, rom_path):
        """Load the ROM into the emulator."""
        # Initialize the cartridge and bus with the ROM file
        self.cartridge = Cartridge(rom_path)
        self.bus = Bus(self.cartridge)  # Initialize the Bus with the cartridge

    # def display_tile(self, surface, vram, addr, tile_num, x_draw, y_draw, scale):
    #     """
    #     Hiển thị một tile lên màn hình debug.

    #     Args:
    #         surface: Màn hình debug (pygame.Surface).
    #         vram: Bộ nhớ VRAM chứa dữ liệu tile.
    #         addr: Địa chỉ của tile trong VRAM.
    #         tile_num: Số thứ tự của tile (để tính địa chỉ VRAM).
    #         x_draw: Vị trí x trên màn hình debug.
    #         y_draw: Vị trí y trên màn hình debug.
    #         scale: Tỷ lệ phóng to của tile.
    #     """
    #     # Mỗi tile là 16 bytes trong VRAM
    #     tile_base_addr = addr + (tile_num * 16)
    #     for y in range(8):
    #         byte1 = vram[tile_base_addr + (y * 2)]
    #         byte2 = vram[tile_base_addr + (y * 2) + 1]

    #         for x in range(8):
    #             # Lấy giá trị màu của pixel từ 2 bytes
    #             bit1 = (byte1 >> (7 - x)) & 1
    #             bit2 = (byte2 >> (7 - x)) & 1
    #             color = (bit2 << 1) | bit1

    #             # Màu giả định (có thể thay đổi dựa vào palette)
    #             colors = [(255, 255, 255), (192, 192, 192), (96, 96, 96), (0, 0, 0)]
    #             pixel_color = colors[color]

    #             # Vẽ pixel lên màn hình (phóng to nếu cần)
    #             pygame.draw.rect(
    #                 surface,
    #                 pixel_color,
    #                 (x_draw + (x * scale), y_draw + (y * scale), scale, scale),
    #             )

    # def update_dbg_window(self, vram, debug_surface, scale):
    #     """
    #     Hiển thị toàn bộ VRAM trong cửa sổ debug.

    #     Args:
    #         vram: Bộ nhớ VRAM.
    #         debug_surface: Màn hình debug (pygame.Surface).
    #         scale: Tỷ lệ phóng to của các tile.
    #     """
    #     addr = 0x0  # Bắt đầu VRAM cho tile data
    #     x_draw = 0
    #     y_draw = 0
    #     tile_num = 0

    #     # Xóa màn hình debug
    #     debug_surface.fill((17, 17, 17))  # Màu nền debug

    #     # Hiển thị 24 x 16 tiles
    #     for y in range(24):
    #         for x in range(16):
    #             self.display_tile(
    #                 debug_surface,
    #                 vram,
    #                 0,
    #                 tile_num,
    #                 x_draw + (x * 8 * scale),
    #                 y_draw,
    #                 scale,
    #             )
    #             tile_num += 1
    #         y_draw += 8 * scale  # Di chuyển xuống dòng tiếp theo

    # def convert_to_rgb(self, color):
    #     """
    #     Chuyển đổi giá trị màu ARGB hoặc RGBA (0xAARRGGBB) sang tuple (R, G, B).
    #     """
    #     red = (color >> 16) & 0xFF  # Lấy giá trị R
    #     green = (color >> 8) & 0xFF  # Lấy giá trị G
    #     blue = color & 0xFF  # Lấy giá trị B
    #     return (red, green, blue)

    # def ui_update(self, video_buffer, screen):
    #     scale = 4
    #     for line_num in range(144):
    #         for x in range(160):
    #             rect_x = x * scale
    #             rect_y = line_num * scale
    #             # rect_w = rect_h = scale

    #             color = video_buffer[x + (line_num * 160)]
    #             pygame.draw.rect(
    #                 screen,
    #                 color,
    #                 (rect_x, rect_y, scale, scale),
    #             )

    def ui_update(self, video_buffer, screen):
        scale = 4
        width, height = 160, 144
        scaled_width, scaled_height = width * scale, height * scale

        # Tạo surface mới
        surface = pygame.Surface((width, height))

        # Sử dụng PixelArray để cập nhật màu sắc trực tiếp
        pixel_array = pygame.PixelArray(surface)

        for i in range(len(video_buffer)):
            x = i % width
            y = i // width
            pixel_array[x, y] = video_buffer[i]

        # Giải phóng PixelArray để áp dụng thay đổi
        del pixel_array

        # Phóng to surface và vẽ lên màn hình
        scaled_surface = pygame.transform.scale(surface, (scaled_width, scaled_height))
        screen.blit(scaled_surface, (0, 0))

        # Cập nhật màn hình
        pygame.display.flip()

    def step(self):
        """
        Fetch, decode, and execute one instruction.
        If the CPU is halted, skip instruction fetching and wait for an interrupt.
        """
        # if self.clock_cycles % 1_000_000 == 0:
        #     print(f"[cycle {int(self.clock_cycles / 1_000_000)}M]")

        if self.bus.cpu.halted:
            self.bus.cpu.emu_tick(4)
            if self.bus.cpu.int_flags:
                self.bus.cpu.halted = False  # Exit HALT state
            c = 4
        else:
            tick = fetch_decode_execute(self.bus)
            self.bus.cpu.emu_tick(tick)
            c = tick

        if self.bus.cpu.int_master_enabled:  # If IME (Interrupt Master Enable) is set
            self.bus.cpu.cpu_handle_interrupts()
            self.bus.cpu.enabling_ime = False
        if self.bus.cpu.enabling_ime:
            self.bus.cpu.int_master_enabled = True
        return c

    def run_with_rom(self, rom_path):
        # Initialize pygame
        pygame.init()
        screen = pygame.display.set_mode((1024, 768))
        pygame.display.set_caption("VRAM Debug Viewer")

        self.load_rom(rom_path)

        # Timing constants
        GAMEBOY_CLOCK_SPEED = 4_194_304  # 4.19 MHz
        FRAME_RATE = 59.7  # Game Boy refresh rate
        FRAME_TIME = 1.0 / FRAME_RATE  # ~16.74ms per frame
        CYCLES_PER_FRAME = GAMEBOY_CLOCK_SPEED // int(
            FRAME_RATE
        )  # ~70224 cycles per frame

        # Initialize timing variables
        last_time = time.perf_counter()
        cycles_until_next_scanline = 0
        total_cycles = 0

        while True:
            frame_start = time.perf_counter()

            # Execute CPU cycles for one frame
            cycles_this_frame = 0
            while cycles_this_frame < CYCLES_PER_FRAME:
                cycle_delta = self.step()  # Execute one instruction
                cycles_this_frame += cycle_delta
                total_cycles += cycle_delta

                # Handle scanline updates
                if cycles_until_next_scanline > 0:
                    cycles_until_next_scanline -= cycle_delta
                else:
                    interrupt_flag = self.bus.ppu.advance_one_scanline()
                    self.bus.cpu.int_flags |= (
                        interrupt_flag  # Handle LCDC-STAT / V-Blank
                    )
                    cycles_until_next_scanline += 456  # 456 cycles per scanline

            # Frame limiting: Ensure we don’t run faster than real hardware
            frame_end = time.perf_counter()
            elapsed_time = frame_end - frame_start

            if elapsed_time < FRAME_TIME:
                time.sleep(FRAME_TIME - elapsed_time)  # Sleep to sync speed

            # Print debug timing info every second
            if int(total_cycles / GAMEBOY_CLOCK_SPEED) > int(
                (total_cycles - CYCLES_PER_FRAME) / GAMEBOY_CLOCK_SPEED
            ):
                curr_time = time.perf_counter()
                print(
                    f"[cycle {int(total_cycles / 1_000_000)}M] {curr_time - last_time:.6f}s elapsed"
                )
                last_time = curr_time

    # def run_with_rom(self, rom_path):
    #     # Khởi tạo pygame
    #     pygame.init()

    #     screen = pygame.display.set_mode((1024, 768))
    #     pygame.display.set_caption("VRAM Debug Viewer")
    #     self.load_rom(rom_path)

    #     prev_frame = 0
    #     frame_rate = 60
    #     frame_time = 1 / frame_rate
    #     last_render_time = time.time()
    #     cycles_until_next_scanline = 0

    #     j = 0
    #     while True:
    #         # Thực thi bước CPU
    #         cycle_delta = 0
    #         cycle_delta += self.step()
    #         if cycles_until_next_scanline > 0:
    #             cycles_until_next_scanline -= cycle_delta
    #         else:
    #             interrupt_flag = self.bus.ppu.advance_one_scanline()
    #             self.bus.cpu.int_flags |= (
    #                 interrupt_flag  # LCDC-STAT or V-Blank interrupts
    #             )
    #             cycles_until_next_scanline += 456
    #         timef = self.bus.cpu.clock_cycles // 4194304
    #         while j < timef:
    #             curr_time = time.perf_counter()
    #             print(
    #                 f"[cycle {int(self.bus.cpu.clock_cycles / 1_000_000)}M]",
    #                 curr_time - self.pre_time,
    #             )
    #             j += 1
    #             self.pre_time = curr_time
    # current_time = time.time()
    # if current_time - last_render_time >= frame_time:
    #     current_frame = self.bus.ppu.current_frame

    #     if prev_frame != current_frame:
    #         self.ui_update(
    #             self.bus.ppu.screen_buffer, screen
    #         )  # Render lại màn hình nếu có thay đổi
    #         prev_frame = current_frame
    #         last_render_time = current_time
    # time.sleep(0.001)


# Main entry point
# if __name__ == "__main__":
#     # logging.getLogger().setLevel(logging.DEBUG)

#     pygame.init()

#     # Tạo cửa sổ debug
#     # screen_width, screen_height = (
#     #     16 * 8 * 4,
#     #     24 * 8 * 4,
#     # )  # 16x24 tiles, mỗi tile 8x8, scale 4
#     # debug_screen = pygame.display.set_mode((screen_width, screen_height))
#     # pygame.display.set_caption("VRAM Debug Viewer")

#     SCREEN_WIDTH = 1024
#     SCREEN_HEIGHT = 768

#     screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
#     pygame.display.set_caption("VRAM Debug Viewer")
#     emulator = Emulator()
#     # emulator.load_rom("C:\\Users\\DELL\\OneDrive\\Desktop\\nes\\bgb\\01-special.gb")
#     emulator.load_rom("C:\\Users\\DELL\\OneDrive\\Desktop\\nes\\bgb\\10-bit ops.gb")
#     # emulator.load_rom("C:\\Users\\DELL\\OneDrive\\Desktop\\nes\\bgb\\drm.gb")
#     # import cProfile
#     # emulator.run_dbg()
#     scale = 4  # Tỷ lệ phóng to

#     prev_frame = 0
#     while True:
#         emulator.bus.cpu.step()
#         if prev_frame != emulator.bus.ppu.current_frame:
#             # emulator.update_dbg_window(emulator.bus.ppu.vram, debug_screen, scale)
#             emulator.ui_update_2(emulator.bus.ppu.screen_buffer, screen)
#         prev_frame = emulator.bus.ppu.current_frame
#         for event in pygame.event.get():
#             if event.type == pygame.QUIT:
#                 running = False

#         # Hiển thị lên màn hình
#         pygame.display.flip()

#     pygame.quit()
