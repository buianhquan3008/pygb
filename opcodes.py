def get_opcodes(cpu):
    return {
        # 0x00 - 0x0F: Basic and 16-bit Load/Arithmetic
        0x00: {"mnemonic": "NOP", "handler": cpu.nop, "cycles": 4},
        0x01: {
            "mnemonic": "LD BC, d16",
            "handler": lambda: cpu.ld_r16_d16("BC"),
            "cycles": 12,
        },
        0x02: {
            "mnemonic": "LD (BC), A",
            "handler": lambda: cpu.ld_mr_r("BC", "A"),
            "cycles": 8,
        },
        0x03: {
            "mnemonic": "INC BC",
            "handler": lambda: cpu.inc_r16("BC"),
            "cycles": 8,
        },
        0x04: {
            "mnemonic": "INC B",
            "handler": lambda: cpu.inc_r8("B"),
            "cycles": 4,
        },
        0x05: {
            "mnemonic": "DEC B",
            "handler": lambda: cpu.dec_r8("B"),
            "cycles": 4,
        },
        0x06: {
            "mnemonic": "LD B, d8",
            "handler": lambda: cpu.ld_r8_d8("B"),
            "cycles": 8,
        },
        0x07: {"mnemonic": "RLCA", "handler": cpu.rlca, "cycles": 4},
        0x08: {"mnemonic": "LD (a16), SP", "handler": cpu.ld_a16_sp, "cycles": 20},
        0x09: {
            "mnemonic": "ADD HL, BC",
            "handler": lambda: cpu.add_hl_r16("BC"),
            "cycles": 8,
        },
        0x0A: {
            "mnemonic": "LD A, (BC)",
            "handler": lambda: cpu.ld_r_mr("A", "BC"),
            "cycles": 8,
        },
        0x0B: {
            "mnemonic": "DEC BC",
            "handler": lambda: cpu.dec_r16("BC"),
            "cycles": 8,
        },
        0x0C: {
            "mnemonic": "INC C",
            "handler": lambda: cpu.inc_r8("C"),
            "cycles": 4,
        },
        0x0D: {
            "mnemonic": "DEC C",
            "handler": lambda: cpu.dec_r8("C"),
            "cycles": 4,
        },
        0x0E: {
            "mnemonic": "LD C, d8",
            "handler": lambda: cpu.ld_r8_d8("C"),
            "cycles": 8,
        },
        0x0F: {"mnemonic": "RRCA", "handler": cpu.rrca, "cycles": 4},
        # 0x10 - 0x1F: Miscellaneous and DE Instructions
        0x10: {"mnemonic": "STOP", "handler": cpu.stop, "cycles": 4},
        0x11: {
            "mnemonic": "LD DE, d16",
            "handler": lambda: cpu.ld_r16_d16("DE"),
            "cycles": 12,
        },
        0x12: {
            "mnemonic": "LD (DE), A",
            "handler": lambda: cpu.ld_mr_r("DE", "A"),
            "cycles": 8,
        },
        0x13: {
            "mnemonic": "INC DE",
            "handler": lambda: cpu.inc_r16("DE"),
            "cycles": 8,
        },
        0x14: {
            "mnemonic": "INC D",
            "handler": lambda: cpu.inc_r8("D"),
            "cycles": 4,
        },
        0x15: {
            "mnemonic": "DEC D",
            "handler": lambda: cpu.dec_r8("D"),
            "cycles": 4,
        },
        0x16: {
            "mnemonic": "LD D, d8",
            "handler": lambda: cpu.ld_r8_d8("D"),
            "cycles": 8,
        },
        0x17: {"mnemonic": "RLA", "handler": cpu.rla, "cycles": 4},
        0x18: {"mnemonic": "JR r8", "handler": cpu.jr_r8, "cycles": 12},
        0x19: {
            "mnemonic": "ADD HL, DE",
            "handler": lambda: cpu.add_hl_r16("DE"),
            "cycles": 8,
        },
        0x1A: {
            "mnemonic": "LD A, (DE)",
            "handler": lambda: cpu.ld_r_mr("A", "DE"),
            "cycles": 8,
        },
        0x1B: {
            "mnemonic": "DEC DE",
            "handler": lambda: cpu.dec_r16("DE"),
            "cycles": 8,
        },
        0x1C: {
            "mnemonic": "INC E",
            "handler": lambda: cpu.inc_r8("E"),
            "cycles": 4,
        },
        0x1D: {
            "mnemonic": "DEC E",
            "handler": lambda: cpu.dec_r8("E"),
            "cycles": 4,
        },
        0x1E: {
            "mnemonic": "LD E, d8",
            "handler": lambda: cpu.ld_r8_d8("E"),
            "cycles": 8,
        },
        0x1F: {"mnemonic": "RRA", "handler": cpu.rra, "cycles": 4},
        # 0x20 - 0x2F: Conditional Jumps and HL Instructions
        0x20: {
            "mnemonic": "JR NZ, r8",
            "handler": lambda: cpu.jr_cond(not cpu.get_flag("Z")),
            "cycles": 8,
        },
        0x21: {
            "mnemonic": "LD HL, d16",
            "handler": lambda: cpu.ld_r16_d16("HL"),
            "cycles": 12,
        },
        0x22: {"mnemonic": "LDI (HL), A", "handler": cpu.ldi_hl_a, "cycles": 8},
        0x23: {
            "mnemonic": "INC HL",
            "handler": lambda: cpu.inc_r16("HL"),
            "cycles": 8,
        },
        0x24: {
            "mnemonic": "INC H",
            "handler": lambda: cpu.inc_r8("H"),
            "cycles": 4,
        },
        0x25: {
            "mnemonic": "DEC H",
            "handler": lambda: cpu.dec_r8("H"),
            "cycles": 4,
        },
        0x26: {
            "mnemonic": "LD H, d8",
            "handler": lambda: cpu.ld_r8_d8("H"),
            "cycles": 8,
        },
        0x27: {"mnemonic": "DAA", "handler": cpu.daa, "cycles": 4},
        0x28: {
            "mnemonic": "JR Z, r8",
            "handler": lambda: cpu.jr_cond(cpu.get_flag("Z")),
            "cycles": 8,
        },
        0x29: {
            "mnemonic": "ADD HL, HL",
            "handler": lambda: cpu.add_hl_r16("HL"),
            "cycles": 8,
        },
        0x2A: {"mnemonic": "LDI A, (HL)", "handler": cpu.ldi_a_hl, "cycles": 8},
        0x2B: {
            "mnemonic": "DEC HL",
            "handler": lambda: cpu.dec_r16("HL"),
            "cycles": 8,
        },
        0x2C: {
            "mnemonic": "INC L",
            "handler": lambda: cpu.inc_r8("L"),
            "cycles": 4,
        },
        0x2D: {
            "mnemonic": "DEC L",
            "handler": lambda: cpu.dec_r8("L"),
            "cycles": 4,
        },
        0x2E: {
            "mnemonic": "LD L, d8",
            "handler": lambda: cpu.ld_r8_d8("L"),
            "cycles": 8,
        },
        0x2F: {"mnemonic": "CPL", "handler": cpu.cpl, "cycles": 4},
        0x30: {
            "mnemonic": "JR NC, r8",
            "handler": lambda: cpu.jr_cond(not cpu.get_flag("C")),
            "cycles": 8,
        },  # Conditional relative jump
        0x31: {
            "mnemonic": "LD SP, d16",
            "handler": lambda: cpu.ld_r16_d16("SP"),
            "cycles": 12,
        },  # Load 16-bit immediate into SP
        0x32: {
            "mnemonic": "LDD (HL), A",
            "handler": cpu.ldd_hl_a,
            "cycles": 8,
        },  # Load A into (HL), then decrement HL
        0x33: {
            "mnemonic": "INC SP",
            "handler": lambda: cpu.inc_r16("SP"),
            "cycles": 8,
        },  # Increment Stack Pointer
        0x34: {
            "mnemonic": "INC (HL)",
            "handler": cpu.inc_mr_hl,
            "cycles": 12,
        },  # Increment value at memory location (HL)
        0x35: {
            "mnemonic": "DEC (HL)",
            "handler": cpu.dec_mr_hl,
            "cycles": 12,
        },  # Decrement value at memory location (HL)
        0x36: {
            "mnemonic": "LD (HL), d8",
            "handler": cpu.ld_hl_d8,
            "cycles": 12,
        },  # Load immediate 8-bit value into (HL)
        0x37: {
            "mnemonic": "SCF",
            "handler": cpu.scf,
            "cycles": 4,
        },  # Set Carry Flag
        0x38: {
            "mnemonic": "JR C, r8",
            "handler": lambda: cpu.jr_cond(cpu.get_flag("C")),
            "cycles": 8,
        },  # Conditional relative jump
        0x39: {
            "mnemonic": "ADD HL, SP",
            "handler": lambda: cpu.add_hl_r16("SP"),
            "cycles": 8,
        },  # Add SP to HL
        0x3A: {
            "mnemonic": "LDD A, (HL)",
            "handler": cpu.ldd_a_hl,
            "cycles": 8,
        },  # Load value from (HL) into A, then decrement HL
        0x3B: {
            "mnemonic": "DEC SP",
            "handler": lambda: cpu.dec_r16("SP"),
            "cycles": 8,
        },  # Decrement Stack Pointer
        0x3C: {
            "mnemonic": "INC A",
            "handler": lambda: cpu.inc_r8("A"),
            "cycles": 4,
        },  # Increment Register A
        0x3D: {
            "mnemonic": "DEC A",
            "handler": lambda: cpu.dec_r8("A"),
            "cycles": 4,
        },  # Decrement Register A
        0x3E: {
            "mnemonic": "LD A, d8",
            "handler": lambda: cpu.ld_r8_d8("A"),
            "cycles": 8,
        },  # Load immediate 8-bit value into A
        0x3F: {
            "mnemonic": "CCF",
            "handler": cpu.ccf,
            "cycles": 4,
        },  # Complement Carry Flag
        # 0x40 - 0x4F: 8-bit Load Operations
        0x40: {
            "mnemonic": "LD B, B",
            "handler": lambda: cpu.ld_r8_r8("B", "B"),
            "cycles": 4,
        },
        0x41: {
            "mnemonic": "LD B, C",
            "handler": lambda: cpu.ld_r8_r8("B", "C"),
            "cycles": 4,
        },
        0x42: {
            "mnemonic": "LD B, D",
            "handler": lambda: cpu.ld_r8_r8("B", "D"),
            "cycles": 4,
        },
        0x43: {
            "mnemonic": "LD B, E",
            "handler": lambda: cpu.ld_r8_r8("B", "E"),
            "cycles": 4,
        },
        0x44: {
            "mnemonic": "LD B, H",
            "handler": lambda: cpu.ld_r8_r8("B", "H"),
            "cycles": 4,
        },
        0x45: {
            "mnemonic": "LD B, L",
            "handler": lambda: cpu.ld_r8_r8("B", "L"),
            "cycles": 4,
        },
        0x46: {
            "mnemonic": "LD B, (HL)",
            "handler": lambda: cpu.ld_r8_mr("B", "HL"),
            "cycles": 8,
        },
        0x47: {
            "mnemonic": "LD B, A",
            "handler": lambda: cpu.ld_r8_r8("B", "A"),
            "cycles": 4,
        },
        0x48: {
            "mnemonic": "LD C, B",
            "handler": lambda: cpu.ld_r8_r8("C", "B"),
            "cycles": 4,
        },
        0x49: {
            "mnemonic": "LD C, C",
            "handler": lambda: cpu.ld_r8_r8("C", "C"),
            "cycles": 4,
        },
        0x4A: {
            "mnemonic": "LD C, D",
            "handler": lambda: cpu.ld_r8_r8("C", "D"),
            "cycles": 4,
        },
        0x4B: {
            "mnemonic": "LD C, E",
            "handler": lambda: cpu.ld_r8_r8("C", "E"),
            "cycles": 4,
        },
        0x4C: {
            "mnemonic": "LD C, H",
            "handler": lambda: cpu.ld_r8_r8("C", "H"),
            "cycles": 4,
        },
        0x4D: {
            "mnemonic": "LD C, L",
            "handler": lambda: cpu.ld_r8_r8("C", "L"),
            "cycles": 4,
        },
        0x4E: {
            "mnemonic": "LD C, (HL)",
            "handler": lambda: cpu.ld_r8_mr("C", "HL"),
            "cycles": 8,
        },
        0x4F: {
            "mnemonic": "LD C, A",
            "handler": lambda: cpu.ld_r8_r8("C", "A"),
            "cycles": 4,
        },
        # 0x50 - 0x5F: 8-bit Load Operations
        0x50: {
            "mnemonic": "LD D, B",
            "handler": lambda: cpu.ld_r8_r8("D", "B"),
            "cycles": 4,
        },
        0x51: {
            "mnemonic": "LD D, C",
            "handler": lambda: cpu.ld_r8_r8("D", "C"),
            "cycles": 4,
        },
        0x52: {
            "mnemonic": "LD D, D",
            "handler": lambda: cpu.ld_r8_r8("D", "D"),
            "cycles": 4,
        },
        0x53: {
            "mnemonic": "LD D, E",
            "handler": lambda: cpu.ld_r8_r8("D", "E"),
            "cycles": 4,
        },
        0x54: {
            "mnemonic": "LD D, H",
            "handler": lambda: cpu.ld_r8_r8("D", "H"),
            "cycles": 4,
        },
        0x55: {
            "mnemonic": "LD D, L",
            "handler": lambda: cpu.ld_r8_r8("D", "L"),
            "cycles": 4,
        },
        0x56: {
            "mnemonic": "LD D, (HL)",
            "handler": lambda: cpu.ld_r8_mr("D", "HL"),
            "cycles": 8,
        },
        0x57: {
            "mnemonic": "LD D, A",
            "handler": lambda: cpu.ld_r8_r8("D", "A"),
            "cycles": 4,
        },
        0x58: {
            "mnemonic": "LD E, B",
            "handler": lambda: cpu.ld_r8_r8("E", "B"),
            "cycles": 4,
        },
        0x59: {
            "mnemonic": "LD E, C",
            "handler": lambda: cpu.ld_r8_r8("E", "C"),
            "cycles": 4,
        },
        0x5A: {
            "mnemonic": "LD E, D",
            "handler": lambda: cpu.ld_r8_r8("E", "D"),
            "cycles": 4,
        },
        0x5B: {
            "mnemonic": "LD E, E",
            "handler": lambda: cpu.ld_r8_r8("E", "E"),
            "cycles": 4,
        },
        0x5C: {
            "mnemonic": "LD E, H",
            "handler": lambda: cpu.ld_r8_r8("E", "H"),
            "cycles": 4,
        },
        0x5D: {
            "mnemonic": "LD E, L",
            "handler": lambda: cpu.ld_r8_r8("E", "L"),
            "cycles": 4,
        },
        0x5E: {
            "mnemonic": "LD E, (HL)",
            "handler": lambda: cpu.ld_r8_mr("E", "HL"),
            "cycles": 8,
        },
        0x5F: {
            "mnemonic": "LD E, A",
            "handler": lambda: cpu.ld_r8_r8("E", "A"),
            "cycles": 4,
        },
        # 0x60 - 0x6F: 8-bit Load Operations
        0x60: {
            "mnemonic": "LD H, B",
            "handler": lambda: cpu.ld_r8_r8("H", "B"),
            "cycles": 4,
        },
        0x61: {
            "mnemonic": "LD H, C",
            "handler": lambda: cpu.ld_r8_r8("H", "C"),
            "cycles": 4,
        },
        0x62: {
            "mnemonic": "LD H, D",
            "handler": lambda: cpu.ld_r8_r8("H", "D"),
            "cycles": 4,
        },
        0x63: {
            "mnemonic": "LD H, E",
            "handler": lambda: cpu.ld_r8_r8("H", "E"),
            "cycles": 4,
        },
        0x64: {
            "mnemonic": "LD H, H",
            "handler": lambda: cpu.ld_r8_r8("H", "H"),
            "cycles": 4,
        },
        0x65: {
            "mnemonic": "LD H, L",
            "handler": lambda: cpu.ld_r8_r8("H", "L"),
            "cycles": 4,
        },
        0x66: {
            "mnemonic": "LD H, (HL)",
            "handler": lambda: cpu.ld_r8_mr("H", "HL"),
            "cycles": 8,
        },
        0x67: {
            "mnemonic": "LD H, A",
            "handler": lambda: cpu.ld_r8_r8("H", "A"),
            "cycles": 4,
        },
        0x68: {
            "mnemonic": "LD L, B",
            "handler": lambda: cpu.ld_r8_r8("L", "B"),
            "cycles": 4,
        },
        0x69: {
            "mnemonic": "LD L, C",
            "handler": lambda: cpu.ld_r8_r8("L", "C"),
            "cycles": 4,
        },
        0x6A: {
            "mnemonic": "LD L, D",
            "handler": lambda: cpu.ld_r8_r8("L", "D"),
            "cycles": 4,
        },
        0x6B: {
            "mnemonic": "LD L, E",
            "handler": lambda: cpu.ld_r8_r8("L", "E"),
            "cycles": 4,
        },
        0x6C: {
            "mnemonic": "LD L, H",
            "handler": lambda: cpu.ld_r8_r8("L", "H"),
            "cycles": 4,
        },
        0x6D: {
            "mnemonic": "LD L, L",
            "handler": lambda: cpu.ld_r8_r8("L", "L"),
            "cycles": 4,
        },
        0x6E: {
            "mnemonic": "LD L, (HL)",
            "handler": lambda: cpu.ld_r8_mr("L", "HL"),
            "cycles": 8,
        },
        0x6F: {
            "mnemonic": "LD L, A",
            "handler": lambda: cpu.ld_r8_r8("L", "A"),
            "cycles": 4,
        },
        # 0x70 - 0x7F: 8-bit Load Operations
        0x70: {
            "mnemonic": "LD (HL), B",
            "handler": lambda: cpu.ld_mr_r("HL", "B"),
            "cycles": 8,
        },
        0x71: {
            "mnemonic": "LD (HL), C",
            "handler": lambda: cpu.ld_mr_r("HL", "C"),
            "cycles": 8,
        },
        0x72: {
            "mnemonic": "LD (HL), D",
            "handler": lambda: cpu.ld_mr_r("HL", "D"),
            "cycles": 8,
        },
        0x73: {
            "mnemonic": "LD (HL), E",
            "handler": lambda: cpu.ld_mr_r("HL", "E"),
            "cycles": 8,
        },
        0x74: {
            "mnemonic": "LD (HL), H",
            "handler": lambda: cpu.ld_mr_r("HL", "H"),
            "cycles": 8,
        },
        0x75: {
            "mnemonic": "LD (HL), L",
            "handler": lambda: cpu.ld_mr_r("HL", "L"),
            "cycles": 8,
        },
        0x76: {
            "mnemonic": "HALT",
            "handler": cpu.halt,
            "cycles": 4,
        },
        0x77: {
            "mnemonic": "LD (HL), A",
            "handler": lambda: cpu.ld_mr_r("HL", "A"),
            "cycles": 8,
        },
        0x78: {
            "mnemonic": "LD A, B",
            "handler": lambda: cpu.ld_r8_r8("A", "B"),
            "cycles": 4,
        },
        0x79: {
            "mnemonic": "LD A, C",
            "handler": lambda: cpu.ld_r8_r8("A", "C"),
            "cycles": 4,
        },
        0x7A: {
            "mnemonic": "LD A, D",
            "handler": lambda: cpu.ld_r8_r8("A", "D"),
            "cycles": 4,
        },
        0x7B: {
            "mnemonic": "LD A, E",
            "handler": lambda: cpu.ld_r8_r8("A", "E"),
            "cycles": 4,
        },
        0x7C: {
            "mnemonic": "LD A, H",
            "handler": lambda: cpu.ld_r8_r8("A", "H"),
            "cycles": 4,
        },
        0x7D: {
            "mnemonic": "LD A, L",
            "handler": lambda: cpu.ld_r8_r8("A", "L"),
            "cycles": 4,
        },
        0x7E: {
            "mnemonic": "LD A, (HL)",
            "handler": lambda: cpu.ld_r8_mr("A", "HL"),
            "cycles": 8,
        },
        0x7F: {
            "mnemonic": "LD A, A",
            "handler": lambda: cpu.ld_r8_r8("A", "A"),
            "cycles": 4,
        },
        # 0x80 - 0x8F: 8-bit Arithmetic and Logical Operations (ADD A, r and ADC A, r)
        0x80: {
            "mnemonic": "ADD A, B",
            "handler": lambda: cpu.add_a_r8("B"),
            "cycles": 4,
        },
        0x81: {
            "mnemonic": "ADD A, C",
            "handler": lambda: cpu.add_a_r8("C"),
            "cycles": 4,
        },
        0x82: {
            "mnemonic": "ADD A, D",
            "handler": lambda: cpu.add_a_r8("D"),
            "cycles": 4,
        },
        0x83: {
            "mnemonic": "ADD A, E",
            "handler": lambda: cpu.add_a_r8("E"),
            "cycles": 4,
        },
        0x84: {
            "mnemonic": "ADD A, H",
            "handler": lambda: cpu.add_a_r8("H"),
            "cycles": 4,
        },
        0x85: {
            "mnemonic": "ADD A, L",
            "handler": lambda: cpu.add_a_r8("L"),
            "cycles": 4,
        },
        0x86: {
            "mnemonic": "ADD A, (HL)",
            "handler": lambda: cpu.add_a_mr("HL"),
            "cycles": 8,
        },
        0x87: {
            "mnemonic": "ADD A, A",
            "handler": lambda: cpu.add_a_r8("A"),
            "cycles": 4,
        },
        0x88: {
            "mnemonic": "ADC A, B",
            "handler": lambda: cpu.adc_a_r8("B"),
            "cycles": 4,
        },
        0x89: {
            "mnemonic": "ADC A, C",
            "handler": lambda: cpu.adc_a_r8("C"),
            "cycles": 4,
        },
        0x8A: {
            "mnemonic": "ADC A, D",
            "handler": lambda: cpu.adc_a_r8("D"),
            "cycles": 4,
        },
        0x8B: {
            "mnemonic": "ADC A, E",
            "handler": lambda: cpu.adc_a_r8("E"),
            "cycles": 4,
        },
        0x8C: {
            "mnemonic": "ADC A, H",
            "handler": lambda: cpu.adc_a_r8("H"),
            "cycles": 4,
        },
        0x8D: {
            "mnemonic": "ADC A, L",
            "handler": lambda: cpu.adc_a_r8("L"),
            "cycles": 4,
        },
        0x8E: {
            "mnemonic": "ADC A, (HL)",
            "handler": lambda: cpu.adc_a_mr("HL"),
            "cycles": 8,
        },
        0x8F: {
            "mnemonic": "ADC A, A",
            "handler": lambda: cpu.adc_a_r8("A"),
            "cycles": 4,
        },
        # 0x90 - 0x97: SUB A, r (Subtract register from A)
        0x90: {
            "mnemonic": "SUB A, B",
            "handler": lambda: cpu.sub_a_r8("B"),
            "cycles": 4,
        },
        0x91: {
            "mnemonic": "SUB A, C",
            "handler": lambda: cpu.sub_a_r8("C"),
            "cycles": 4,
        },
        0x92: {
            "mnemonic": "SUB A, D",
            "handler": lambda: cpu.sub_a_r8("D"),
            "cycles": 4,
        },
        0x93: {
            "mnemonic": "SUB A, E",
            "handler": lambda: cpu.sub_a_r8("E"),
            "cycles": 4,
        },
        0x94: {
            "mnemonic": "SUB A, H",
            "handler": lambda: cpu.sub_a_r8("H"),
            "cycles": 4,
        },
        0x95: {
            "mnemonic": "SUB A, L",
            "handler": lambda: cpu.sub_a_r8("L"),
            "cycles": 4,
        },
        0x96: {
            "mnemonic": "SUB A, (HL)",
            "handler": lambda: cpu.sub_a_mr("HL"),
            "cycles": 8,
        },
        0x97: {
            "mnemonic": "SUB A, A",
            "handler": lambda: cpu.sub_a_r8("A"),
            "cycles": 4,
        },
        # 0x98 - 0x9F: SBC A, r (Subtract register and Carry Flag from A)
        0x98: {
            "mnemonic": "SBC A, B",
            "handler": lambda: cpu.sbc_a_r8("B"),
            "cycles": 4,
        },
        0x99: {
            "mnemonic": "SBC A, C",
            "handler": lambda: cpu.sbc_a_r8("C"),
            "cycles": 4,
        },
        0x9A: {
            "mnemonic": "SBC A, D",
            "handler": lambda: cpu.sbc_a_r8("D"),
            "cycles": 4,
        },
        0x9B: {
            "mnemonic": "SBC A, E",
            "handler": lambda: cpu.sbc_a_r8("E"),
            "cycles": 4,
        },
        0x9C: {
            "mnemonic": "SBC A, H",
            "handler": lambda: cpu.sbc_a_r8("H"),
            "cycles": 4,
        },
        0x9D: {
            "mnemonic": "SBC A, L",
            "handler": lambda: cpu.sbc_a_r8("L"),
            "cycles": 4,
        },
        0x9E: {
            "mnemonic": "SBC A, (HL)",
            "handler": lambda: cpu.sbc_a_mr("HL"),
            "cycles": 8,
        },
        0x9F: {
            "mnemonic": "SBC A, A",
            "handler": lambda: cpu.sbc_a_r8("A"),
            "cycles": 4,
        },
        # 0xA0 - 0xA7: AND A, r (Logical AND)
        0xA0: {
            "mnemonic": "AND A, B",
            "handler": lambda: cpu.and_a_r8("B"),
            "cycles": 4,
        },
        0xA1: {
            "mnemonic": "AND A, C",
            "handler": lambda: cpu.and_a_r8("C"),
            "cycles": 4,
        },
        0xA2: {
            "mnemonic": "AND A, D",
            "handler": lambda: cpu.and_a_r8("D"),
            "cycles": 4,
        },
        0xA3: {
            "mnemonic": "AND A, E",
            "handler": lambda: cpu.and_a_r8("E"),
            "cycles": 4,
        },
        0xA4: {
            "mnemonic": "AND A, H",
            "handler": lambda: cpu.and_a_r8("H"),
            "cycles": 4,
        },
        0xA5: {
            "mnemonic": "AND A, L",
            "handler": lambda: cpu.and_a_r8("L"),
            "cycles": 4,
        },
        0xA6: {
            "mnemonic": "AND A, (HL)",
            "handler": lambda: cpu.and_a_mr("HL"),
            "cycles": 8,
        },
        0xA7: {
            "mnemonic": "AND A, A",
            "handler": lambda: cpu.and_a_r8("A"),
            "cycles": 4,
        },
        # 0xA8 - 0xAF: XOR A, r (Logical XOR)
        0xA8: {
            "mnemonic": "XOR A, B",
            "handler": lambda: cpu.xor_a_r8("B"),
            "cycles": 4,
        },
        0xA9: {
            "mnemonic": "XOR A, C",
            "handler": lambda: cpu.xor_a_r8("C"),
            "cycles": 4,
        },
        0xAA: {
            "mnemonic": "XOR A, D",
            "handler": lambda: cpu.xor_a_r8("D"),
            "cycles": 4,
        },
        0xAB: {
            "mnemonic": "XOR A, E",
            "handler": lambda: cpu.xor_a_r8("E"),
            "cycles": 4,
        },
        0xAC: {
            "mnemonic": "XOR A, H",
            "handler": lambda: cpu.xor_a_r8("H"),
            "cycles": 4,
        },
        0xAD: {
            "mnemonic": "XOR A, L",
            "handler": lambda: cpu.xor_a_r8("L"),
            "cycles": 4,
        },
        0xAE: {
            "mnemonic": "XOR A, (HL)",
            "handler": lambda: cpu.xor_a_mr("HL"),
            "cycles": 8,
        },
        0xAF: {
            "mnemonic": "XOR A, A",
            "handler": lambda: cpu.xor_a_r8("A"),
            "cycles": 4,
        },
        # 0xB0 - 0xB7: OR A, r (Logical OR)
        0xB0: {
            "mnemonic": "OR A, B",
            "handler": lambda: cpu.or_a_r8("B"),
            "cycles": 4,
        },
        0xB1: {
            "mnemonic": "OR A, C",
            "handler": lambda: cpu.or_a_r8("C"),
            "cycles": 4,
        },
        0xB2: {
            "mnemonic": "OR A, D",
            "handler": lambda: cpu.or_a_r8("D"),
            "cycles": 4,
        },
        0xB3: {
            "mnemonic": "OR A, E",
            "handler": lambda: cpu.or_a_r8("E"),
            "cycles": 4,
        },
        0xB4: {
            "mnemonic": "OR A, H",
            "handler": lambda: cpu.or_a_r8("H"),
            "cycles": 4,
        },
        0xB5: {
            "mnemonic": "OR A, L",
            "handler": lambda: cpu.or_a_r8("L"),
            "cycles": 4,
        },
        0xB6: {
            "mnemonic": "OR A, (HL)",
            "handler": lambda: cpu.or_a_mr("HL"),
            "cycles": 8,
        },
        0xB7: {
            "mnemonic": "OR A, A",
            "handler": lambda: cpu.or_a_r8("A"),
            "cycles": 4,
        },
        # 0xB8 - 0xBF: CP A, r (Compare A with r)
        0xB8: {
            "mnemonic": "CP A, B",
            "handler": lambda: cpu.cp_a_r8("B"),
            "cycles": 4,
        },
        0xB9: {
            "mnemonic": "CP A, C",
            "handler": lambda: cpu.cp_a_r8("C"),
            "cycles": 4,
        },
        0xBA: {
            "mnemonic": "CP A, D",
            "handler": lambda: cpu.cp_a_r8("D"),
            "cycles": 4,
        },
        0xBB: {
            "mnemonic": "CP A, E",
            "handler": lambda: cpu.cp_a_r8("E"),
            "cycles": 4,
        },
        0xBC: {
            "mnemonic": "CP A, H",
            "handler": lambda: cpu.cp_a_r8("H"),
            "cycles": 4,
        },
        0xBD: {
            "mnemonic": "CP A, L",
            "handler": lambda: cpu.cp_a_r8("L"),
            "cycles": 4,
        },
        0xBE: {
            "mnemonic": "CP A, (HL)",
            "handler": lambda: cpu.cp_a_mr("HL"),
            "cycles": 8,
        },
        0xBF: {
            "mnemonic": "CP A, A",
            "handler": lambda: cpu.cp_a_r8("A"),
            "cycles": 4,
        },
        # 0xC0 - 0xCF: Conditional Return, Pop, Jump, Call, and Restart Instructions
        0xC0: {
            "mnemonic": "RET NZ",
            "handler": lambda: cpu.ret_cond(not cpu.get_flag("Z")),
            "cycles": 8,  # If returning 20; otherwise 8
        },
        0xC1: {
            "mnemonic": "POP BC",
            "handler": lambda: cpu.pop_r16("BC"),
            "cycles": 12,
        },
        0xC2: {
            "mnemonic": "JP NZ, a16",
            "handler": lambda: cpu.jp_cond(not cpu.get_flag("Z")),
            "cycles": 12,  # If jumping 16; otherwise 12
        },
        0xC3: {
            "mnemonic": "JP a16",
            "handler": cpu.jp_a16,
            "cycles": 16,
        },
        0xC4: {
            "mnemonic": "CALL NZ, a16",
            "handler": lambda: cpu.call_cond(not cpu.get_flag("Z")),
            "cycles": 12,  # If calling 24; otherwise 12
        },
        0xC5: {
            "mnemonic": "PUSH BC",
            "handler": lambda: cpu.push_r16("BC"),
            "cycles": 16,
        },
        0xC6: {
            "mnemonic": "ADD A, d8",
            "handler": lambda: cpu.add_a_d8(),
            "cycles": 8,
        },
        0xC7: {
            "mnemonic": "RST 00H",
            "handler": lambda: cpu.rst(0x00),
            "cycles": 16,
        },
        0xC8: {
            "mnemonic": "RET Z",
            "handler": lambda: cpu.ret_cond(cpu.get_flag("Z")),
            "cycles": 8,  # If returning 20; otherwise 8
        },
        0xC9: {
            "mnemonic": "RET",
            "handler": cpu.ret,
            "cycles": 16,
        },
        0xCA: {
            "mnemonic": "JP Z, a16",
            "handler": lambda: cpu.jp_cond(cpu.get_flag("Z")),
            "cycles": 12,  # If jumping 16; otherwise 12
        },
        0xCB: {
            "mnemonic": "PREFIX CB",
            "handler": cpu.prefix_cb,
            "cycles": 4,
        },
        0xCC: {
            "mnemonic": "CALL Z, a16",
            "handler": lambda: cpu.call_cond(cpu.get_flag("Z")),
            "cycles": 12,  # If calling 24; otherwise 12
        },
        0xCD: {
            "mnemonic": "CALL a16",
            "handler": cpu.call_a16,
            "cycles": 24,
        },
        0xCE: {
            "mnemonic": "ADC A, d8",
            "handler": lambda: cpu.adc_a_d8(),
            "cycles": 8,
        },
        0xCF: {
            "mnemonic": "RST 08H",
            "handler": lambda: cpu.rst(0x08),
            "cycles": 16,
        },
        # 0xD0 - 0xDF: Conditional Return, Pop, Jump, Call, and Restart Instructions
        0xD0: {
            "mnemonic": "RET NC",
            "handler": lambda: cpu.ret_cond(not cpu.get_flag("C")),
            "cycles": 8,  # If returning 20; otherwise 8
        },
        0xD1: {
            "mnemonic": "POP DE",
            "handler": lambda: cpu.pop_r16("DE"),
            "cycles": 12,
        },
        0xD2: {
            "mnemonic": "JP NC, a16",
            "handler": lambda: cpu.jp_cond(not cpu.get_flag("C")),
            "cycles": 12,  # If jumping 16; otherwise 12
        },
        0xD3: {
            "mnemonic": "INVALID",
            "handler": None,
            "cycles": 0,  # Invalid opcode
        },
        0xD4: {
            "mnemonic": "CALL NC, a16",
            "handler": lambda: cpu.call_cond(not cpu.get_flag("C")),
            "cycles": 12,  # If calling 24; otherwise 12
        },
        0xD5: {
            "mnemonic": "PUSH DE",
            "handler": lambda: cpu.push_r16("DE"),
            "cycles": 16,
        },
        0xD6: {
            "mnemonic": "SUB A, d8",
            "handler": lambda: cpu.sub_a_d8(),
            "cycles": 8,
        },
        0xD7: {
            "mnemonic": "RST 10H",
            "handler": lambda: cpu.rst(0x10),
            "cycles": 16,
        },
        0xD8: {
            "mnemonic": "RET C",
            "handler": lambda: cpu.ret_cond(cpu.get_flag("C")),
            "cycles": 8,  # If returning 20; otherwise 8
        },
        0xD9: {
            "mnemonic": "RETI",
            "handler": cpu.reti,
            "cycles": 16,
        },
        0xDA: {
            "mnemonic": "JP C, a16",
            "handler": lambda: cpu.jp_cond(cpu.get_flag("C")),
            "cycles": 12,  # If jumping 16; otherwise 12
        },
        0xDB: {
            "mnemonic": "INVALID",
            "handler": None,
            "cycles": 0,  # Invalid opcode
        },
        0xDC: {
            "mnemonic": "CALL C, a16",
            "handler": lambda: cpu.call_cond(cpu.get_flag("C")),
            "cycles": 12,  # If calling 24; otherwise 12
        },
        0xDD: {
            "mnemonic": "INVALID",
            "handler": None,
            "cycles": 0,  # Invalid opcode
        },
        0xDE: {
            "mnemonic": "SBC A, d8",
            "handler": lambda: cpu.sbc_a_d8(),
            "cycles": 8,
        },
        0xDF: {
            "mnemonic": "RST 18H",
            "handler": lambda: cpu.rst(0x18),
            "cycles": 16,
        },
        # 0xE0 - 0xEF: LD, POP, PUSH, and Restart Instructions
        0xE0: {
            "mnemonic": "LDH (a8), A",
            "handler": lambda: cpu.ldh_a8_a(),
            "cycles": 12,
        },
        0xE1: {
            "mnemonic": "POP HL",
            "handler": lambda: cpu.pop_r16("HL"),
            "cycles": 12,
        },
        0xE2: {
            "mnemonic": "LD (C), A",
            "handler": lambda: cpu.ld_c_a(),
            "cycles": 8,
        },
        0xE3: {
            "mnemonic": "INVALID",
            "handler": None,
            "cycles": 0,  # Invalid opcode
        },
        0xE4: {
            "mnemonic": "INVALID",
            "handler": None,
            "cycles": 0,  # Invalid opcode
        },
        0xE5: {
            "mnemonic": "PUSH HL",
            "handler": lambda: cpu.push_r16("HL"),
            "cycles": 16,
        },
        0xE6: {
            "mnemonic": "AND A, d8",
            "handler": lambda: cpu.and_a_d8(),
            "cycles": 8,
        },
        0xE7: {
            "mnemonic": "RST 20H",
            "handler": lambda: cpu.rst(0x20),
            "cycles": 16,
        },
        0xE8: {
            "mnemonic": "ADD SP, r8",
            "handler": lambda: cpu.add_sp_r8(),
            "cycles": 16,
        },
        0xE9: {
            "mnemonic": "JP (HL)",
            "handler": cpu.jp_hl,
            "cycles": 4,
        },
        0xEA: {
            "mnemonic": "LD (a16), A",
            "handler": lambda: cpu.ld_a16_a(),
            "cycles": 16,
        },
        0xEB: {
            "mnemonic": "INVALID",
            "handler": None,
            "cycles": 0,  # Invalid opcode
        },
        0xEC: {
            "mnemonic": "INVALID",
            "handler": None,
            "cycles": 0,  # Invalid opcode
        },
        0xED: {
            "mnemonic": "INVALID",
            "handler": None,
            "cycles": 0,  # Invalid opcode
        },
        0xEE: {
            "mnemonic": "XOR A, d8",
            "handler": lambda: cpu.xor_a_d8(),
            "cycles": 8,
        },
        0xEF: {
            "mnemonic": "RST 28H",
            "handler": lambda: cpu.rst(0x28),
            "cycles": 16,
        },
        # 0xF0 - 0xFF: LD, POP, PUSH, DI/EI, and Restart Instructions
        0xF0: {
            "mnemonic": "LDH A, (a8)",
            "handler": lambda: cpu.ldh_a_a8(),
            "cycles": 12,
        },
        0xF1: {
            "mnemonic": "POP AF",
            "handler": lambda: cpu.pop_r16("AF"),
            "cycles": 12,
        },
        0xF2: {
            "mnemonic": "LD A, (C)",
            "handler": lambda: cpu.ld_a_c(),
            "cycles": 8,
        },
        0xF3: {
            "mnemonic": "DI",
            "handler": cpu.di,
            "cycles": 4,
        },
        0xF4: {
            "mnemonic": "INVALID",
            "handler": None,
            "cycles": 0,  # Invalid opcode
        },
        0xF5: {
            "mnemonic": "PUSH AF",
            "handler": lambda: cpu.push_r16("AF"),
            "cycles": 16,
        },
        0xF6: {
            "mnemonic": "OR A, d8",
            "handler": lambda: cpu.or_a_d8(),
            "cycles": 8,
        },
        0xF7: {
            "mnemonic": "RST 30H",
            "handler": lambda: cpu.rst(0x30),
            "cycles": 16,
        },
        0xF8: {
            "mnemonic": "LD HL, SP + r8",
            "handler": lambda: cpu.ld_hl_sp_r8(),
            "cycles": 12,
        },
        0xF9: {
            "mnemonic": "LD SP, HL",
            "handler": cpu.ld_sp_hl,
            "cycles": 8,
        },
        0xFA: {
            "mnemonic": "LD A, (a16)",
            "handler": lambda: cpu.ld_a_a16(),
            "cycles": 16,
        },
        0xFB: {
            "mnemonic": "EI",
            "handler": cpu.ei,
            "cycles": 4,
        },
        0xFC: {
            "mnemonic": "INVALID",
            "handler": None,
            "cycles": 0,  # Invalid opcode
        },
        0xFD: {
            "mnemonic": "INVALID",
            "handler": None,
            "cycles": 0,  # Invalid opcode
        },
        0xFE: {
            "mnemonic": "CP A, d8",
            "handler": lambda: cpu.cp_a_d8(),
            "cycles": 8,
        },
        0xFF: {
            "mnemonic": "RST 38H",
            "handler": lambda: cpu.rst(0x38),
            "cycles": 16,
        },
    }
