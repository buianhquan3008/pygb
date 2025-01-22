import cProfile
import emulator
import logging

print(emulator.__file__)
# logging.getLogger().setLevel(logging.DEBUG)
emulatorr = emulator.Emulator()
# emulatorr.run_with_rom("C:\\Users\\DELL\\OneDrive\\Desktop\\nes\\bgb\\10-bit ops.gb")
emulatorr.run_with_rom("C:\\Users\\DELL\\OneDrive\\Desktop\\nes\\bgb\\drm.gb")
# emulatorr.run_with_rom("C:\\Users\\DELL\\OneDrive\\Desktop\\nes\\bgb\\dmg-acid2.gb")
# path = "C:\\Users\\DELL\\OneDrive\\Desktop\\nes\\bgb\\drm.gb"
# cProfile.run("emulatorr.run_with_rom(path)")
