from distutils.core import setup

from Cython.Build import cythonize

setup(
    ext_modules=cythonize(
        [
            "emulator.py",
            "cartridge.py",
            "timer.py",
            "cpu.py",
            "ppu.py",
            "bus.py",
            "instruction_decoding.py",
            # "opcodes.py",
            # "cb_opcodes.py",
        ],
        language_level="3",
        build_dir="build",
        annotate=True,
    )
)
