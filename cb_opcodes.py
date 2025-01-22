def get_cb_opcodes(cpu):
    return {
        0x00: {
            "mnemonic": "RLC B",
            "handler": lambda: cpu.rlc_r8("B"),
            "cycles": 8,
        },
        0x01: {
            "mnemonic": "RLC C",
            "handler": lambda: cpu.rlc_r8("C"),
            "cycles": 8,
        },
        0x02: {
            "mnemonic": "RLC D",
            "handler": lambda: cpu.rlc_r8("D"),
            "cycles": 8,
        },
        0x03: {
            "mnemonic": "RLC E",
            "handler": lambda: cpu.rlc_r8("E"),
            "cycles": 8,
        },
        0x04: {
            "mnemonic": "RLC H",
            "handler": lambda: cpu.rlc_r8("H"),
            "cycles": 8,
        },
        0x05: {
            "mnemonic": "RLC L",
            "handler": lambda: cpu.rlc_r8("L"),
            "cycles": 8,
        },
        0x06: {
            "mnemonic": "RLC (HL)",
            "handler": lambda: cpu.rlc_hl(),
            "cycles": 16,
        },
        0x07: {
            "mnemonic": "RLC A",
            "handler": lambda: cpu.rlc_r8("A"),
            "cycles": 8,
        },
        0x08: {
            "mnemonic": "RRC B",
            "handler": lambda: cpu.rrc_r8("B"),
            "cycles": 8,
        },
        0x09: {
            "mnemonic": "RRC C",
            "handler": lambda: cpu.rrc_r8("C"),
            "cycles": 8,
        },
        0x0A: {
            "mnemonic": "RRC D",
            "handler": lambda: cpu.rrc_r8("D"),
            "cycles": 8,
        },
        0x0B: {
            "mnemonic": "RRC E",
            "handler": lambda: cpu.rrc_r8("E"),
            "cycles": 8,
        },
        0x0C: {
            "mnemonic": "RRC H",
            "handler": lambda: cpu.rrc_r8("H"),
            "cycles": 8,
        },
        0x0D: {
            "mnemonic": "RRC L",
            "handler": lambda: cpu.rrc_r8("L"),
            "cycles": 8,
        },
        0x0E: {
            "mnemonic": "RRC (HL)",
            "handler": lambda: cpu.rrc_hl(),
            "cycles": 16,
        },
        0x0F: {
            "mnemonic": "RRC A",
            "handler": lambda: cpu.rrc_r8("A"),
            "cycles": 8,
        },
        0x10: {
            "mnemonic": "RL B",
            "handler": lambda: cpu.rl_r8("B"),
            "cycles": 8,
        },
        0x11: {
            "mnemonic": "RL C",
            "handler": lambda: cpu.rl_r8("C"),
            "cycles": 8,
        },
        0x12: {
            "mnemonic": "RL D",
            "handler": lambda: cpu.rl_r8("D"),
            "cycles": 8,
        },
        0x13: {
            "mnemonic": "RL E",
            "handler": lambda: cpu.rl_r8("E"),
            "cycles": 8,
        },
        0x14: {
            "mnemonic": "RL H",
            "handler": lambda: cpu.rl_r8("H"),
            "cycles": 8,
        },
        0x15: {
            "mnemonic": "RL L",
            "handler": lambda: cpu.rl_r8("L"),
            "cycles": 8,
        },
        0x16: {
            "mnemonic": "RL (HL)",
            "handler": lambda: cpu.rl_hl(),
            "cycles": 16,
        },
        0x17: {
            "mnemonic": "RL A",
            "handler": lambda: cpu.rl_r8("A"),
            "cycles": 8,
        },
        0x18: {
            "mnemonic": "RR B",
            "handler": lambda: cpu.rr_r8("B"),
            "cycles": 8,
        },
        0x19: {
            "mnemonic": "RR C",
            "handler": lambda: cpu.rr_r8("C"),
            "cycles": 8,
        },
        0x1A: {
            "mnemonic": "RR D",
            "handler": lambda: cpu.rr_r8("D"),
            "cycles": 8,
        },
        0x1B: {
            "mnemonic": "RR E",
            "handler": lambda: cpu.rr_r8("E"),
            "cycles": 8,
        },
        0x1C: {
            "mnemonic": "RR H",
            "handler": lambda: cpu.rr_r8("H"),
            "cycles": 8,
        },
        0x1D: {
            "mnemonic": "RR L",
            "handler": lambda: cpu.rr_r8("L"),
            "cycles": 8,
        },
        0x1E: {
            "mnemonic": "RR (HL)",
            "handler": lambda: cpu.rr_hl(),
            "cycles": 16,
        },
        0x1F: {
            "mnemonic": "RR A",
            "handler": lambda: cpu.rr_r8("A"),
            "cycles": 8,
        },
        0x20: {
            "mnemonic": "SLA B",
            "handler": lambda: cpu.sla_r8("B"),
            "cycles": 8,
        },
        0x21: {
            "mnemonic": "SLA C",
            "handler": lambda: cpu.sla_r8("C"),
            "cycles": 8,
        },
        0x22: {
            "mnemonic": "SLA D",
            "handler": lambda: cpu.sla_r8("D"),
            "cycles": 8,
        },
        0x23: {
            "mnemonic": "SLA E",
            "handler": lambda: cpu.sla_r8("E"),
            "cycles": 8,
        },
        0x24: {
            "mnemonic": "SLA H",
            "handler": lambda: cpu.sla_r8("H"),
            "cycles": 8,
        },
        0x25: {
            "mnemonic": "SLA L",
            "handler": lambda: cpu.sla_r8("L"),
            "cycles": 8,
        },
        0x26: {
            "mnemonic": "SLA (HL)",
            "handler": lambda: cpu.sla_hl(),
            "cycles": 16,
        },
        0x27: {
            "mnemonic": "SLA A",
            "handler": lambda: cpu.sla_r8("A"),
            "cycles": 8,
        },
        0x28: {
            "mnemonic": "SRA B",
            "handler": lambda: cpu.sra_r8("B"),
            "cycles": 8,
        },
        0x29: {
            "mnemonic": "SRA C",
            "handler": lambda: cpu.sra_r8("C"),
            "cycles": 8,
        },
        0x2A: {
            "mnemonic": "SRA D",
            "handler": lambda: cpu.sra_r8("D"),
            "cycles": 8,
        },
        0x2B: {
            "mnemonic": "SRA E",
            "handler": lambda: cpu.sra_r8("E"),
            "cycles": 8,
        },
        0x2C: {
            "mnemonic": "SRA H",
            "handler": lambda: cpu.sra_r8("H"),
            "cycles": 8,
        },
        0x2D: {
            "mnemonic": "SRA L",
            "handler": lambda: cpu.sra_r8("L"),
            "cycles": 8,
        },
        0x2E: {
            "mnemonic": "SRA (HL)",
            "handler": lambda: cpu.sra_hl(),
            "cycles": 16,
        },
        0x2F: {
            "mnemonic": "SRA A",
            "handler": lambda: cpu.sra_r8("A"),
            "cycles": 8,
        },
        0x30: {
            "mnemonic": "SWAP B",
            "handler": lambda: cpu.swap_r8("B"),
            "cycles": 8,
        },
        0x31: {
            "mnemonic": "SWAP C",
            "handler": lambda: cpu.swap_r8("C"),
            "cycles": 8,
        },
        0x32: {
            "mnemonic": "SWAP D",
            "handler": lambda: cpu.swap_r8("D"),
            "cycles": 8,
        },
        0x33: {
            "mnemonic": "SWAP E",
            "handler": lambda: cpu.swap_r8("E"),
            "cycles": 8,
        },
        0x34: {
            "mnemonic": "SWAP H",
            "handler": lambda: cpu.swap_r8("H"),
            "cycles": 8,
        },
        0x35: {
            "mnemonic": "SWAP L",
            "handler": lambda: cpu.swap_r8("L"),
            "cycles": 8,
        },
        0x36: {
            "mnemonic": "SWAP (HL)",
            "handler": lambda: cpu.swap_hl(),
            "cycles": 16,
        },
        0x37: {
            "mnemonic": "SWAP A",
            "handler": lambda: cpu.swap_r8("A"),
            "cycles": 8,
        },
        0x38: {
            "mnemonic": "SRL B",
            "handler": lambda: cpu.srl_r8("B"),
            "cycles": 8,
        },
        0x39: {
            "mnemonic": "SRL C",
            "handler": lambda: cpu.srl_r8("C"),
            "cycles": 8,
        },
        0x3A: {
            "mnemonic": "SRL D",
            "handler": lambda: cpu.srl_r8("D"),
            "cycles": 8,
        },
        0x3B: {
            "mnemonic": "SRL E",
            "handler": lambda: cpu.srl_r8("E"),
            "cycles": 8,
        },
        0x3C: {
            "mnemonic": "SRL H",
            "handler": lambda: cpu.srl_r8("H"),
            "cycles": 8,
        },
        0x3D: {
            "mnemonic": "SRL L",
            "handler": lambda: cpu.srl_r8("L"),
            "cycles": 8,
        },
        0x3E: {
            "mnemonic": "SRL (HL)",
            "handler": lambda: cpu.srl_hl(),
            "cycles": 16,
        },
        0x3F: {
            "mnemonic": "SRL A",
            "handler": lambda: cpu.srl_r8("A"),
            "cycles": 8,
        },
        0x40: {
            "mnemonic": "BIT 0, B",
            "handler": lambda: cpu.bit_r8(0, "B"),
            "cycles": 8,
        },
        0x41: {
            "mnemonic": "BIT 0, C",
            "handler": lambda: cpu.bit_r8(0, "C"),
            "cycles": 8,
        },
        0x42: {
            "mnemonic": "BIT 0, D",
            "handler": lambda: cpu.bit_r8(0, "D"),
            "cycles": 8,
        },
        0x43: {
            "mnemonic": "BIT 0, E",
            "handler": lambda: cpu.bit_r8(0, "E"),
            "cycles": 8,
        },
        0x44: {
            "mnemonic": "BIT 0, H",
            "handler": lambda: cpu.bit_r8(0, "H"),
            "cycles": 8,
        },
        0x45: {
            "mnemonic": "BIT 0, L",
            "handler": lambda: cpu.bit_r8(0, "L"),
            "cycles": 8,
        },
        0x46: {
            "mnemonic": "BIT 0, (HL)",
            "handler": lambda: cpu.bit_hl(0),
            "cycles": 12,
        },
        0x47: {
            "mnemonic": "BIT 0, A",
            "handler": lambda: cpu.bit_r8(0, "A"),
            "cycles": 8,
        },
        0x48: {
            "mnemonic": "BIT 1, B",
            "handler": lambda: cpu.bit_r8(1, "B"),
            "cycles": 8,
        },
        0x49: {
            "mnemonic": "BIT 1, C",
            "handler": lambda: cpu.bit_r8(1, "C"),
            "cycles": 8,
        },
        0x4A: {
            "mnemonic": "BIT 1, D",
            "handler": lambda: cpu.bit_r8(1, "D"),
            "cycles": 8,
        },
        0x4B: {
            "mnemonic": "BIT 1, E",
            "handler": lambda: cpu.bit_r8(1, "E"),
            "cycles": 8,
        },
        0x4C: {
            "mnemonic": "BIT 1, H",
            "handler": lambda: cpu.bit_r8(1, "H"),
            "cycles": 8,
        },
        0x4D: {
            "mnemonic": "BIT 1, L",
            "handler": lambda: cpu.bit_r8(1, "L"),
            "cycles": 8,
        },
        0x4E: {
            "mnemonic": "BIT 1, (HL)",
            "handler": lambda: cpu.bit_hl(1),
            "cycles": 12,
        },
        0x4F: {
            "mnemonic": "BIT 1, A",
            "handler": lambda: cpu.bit_r8(1, "A"),
            "cycles": 8,
        },
        0x50: {
            "mnemonic": "BIT 2, B",
            "handler": lambda: cpu.bit_r8(2, "B"),
            "cycles": 8,
        },
        0x51: {
            "mnemonic": "BIT 2, C",
            "handler": lambda: cpu.bit_r8(2, "C"),
            "cycles": 8,
        },
        0x52: {
            "mnemonic": "BIT 2, D",
            "handler": lambda: cpu.bit_r8(2, "D"),
            "cycles": 8,
        },
        0x53: {
            "mnemonic": "BIT 2, E",
            "handler": lambda: cpu.bit_r8(2, "E"),
            "cycles": 8,
        },
        0x54: {
            "mnemonic": "BIT 2, H",
            "handler": lambda: cpu.bit_r8(2, "H"),
            "cycles": 8,
        },
        0x55: {
            "mnemonic": "BIT 2, L",
            "handler": lambda: cpu.bit_r8(2, "L"),
            "cycles": 8,
        },
        0x56: {
            "mnemonic": "BIT 2, (HL)",
            "handler": lambda: cpu.bit_hl(2),
            "cycles": 12,
        },
        0x57: {
            "mnemonic": "BIT 2, A",
            "handler": lambda: cpu.bit_r8(2, "A"),
            "cycles": 8,
        },
        0x58: {
            "mnemonic": "BIT 3, B",
            "handler": lambda: cpu.bit_r8(3, "B"),
            "cycles": 8,
        },
        0x59: {
            "mnemonic": "BIT 3, C",
            "handler": lambda: cpu.bit_r8(3, "C"),
            "cycles": 8,
        },
        0x5A: {
            "mnemonic": "BIT 3, D",
            "handler": lambda: cpu.bit_r8(3, "D"),
            "cycles": 8,
        },
        0x5B: {
            "mnemonic": "BIT 3, E",
            "handler": lambda: cpu.bit_r8(3, "E"),
            "cycles": 8,
        },
        0x5C: {
            "mnemonic": "BIT 3, H",
            "handler": lambda: cpu.bit_r8(3, "H"),
            "cycles": 8,
        },
        0x5D: {
            "mnemonic": "BIT 3, L",
            "handler": lambda: cpu.bit_r8(3, "L"),
            "cycles": 8,
        },
        0x5E: {
            "mnemonic": "BIT 3, (HL)",
            "handler": lambda: cpu.bit_hl(3),
            "cycles": 12,
        },
        0x5F: {
            "mnemonic": "BIT 3, A",
            "handler": lambda: cpu.bit_r8(3, "A"),
            "cycles": 8,
        },
        0x60: {
            "mnemonic": "BIT 4, B",
            "handler": lambda: cpu.bit_r8(4, "B"),
            "cycles": 8,
        },
        0x61: {
            "mnemonic": "BIT 4, C",
            "handler": lambda: cpu.bit_r8(4, "C"),
            "cycles": 8,
        },
        0x62: {
            "mnemonic": "BIT 4, D",
            "handler": lambda: cpu.bit_r8(4, "D"),
            "cycles": 8,
        },
        0x63: {
            "mnemonic": "BIT 4, E",
            "handler": lambda: cpu.bit_r8(4, "E"),
            "cycles": 8,
        },
        0x64: {
            "mnemonic": "BIT 4, H",
            "handler": lambda: cpu.bit_r8(4, "H"),
            "cycles": 8,
        },
        0x65: {
            "mnemonic": "BIT 4, L",
            "handler": lambda: cpu.bit_r8(4, "L"),
            "cycles": 8,
        },
        0x66: {
            "mnemonic": "BIT 4, (HL)",
            "handler": lambda: cpu.bit_hl(4),
            "cycles": 12,
        },
        0x67: {
            "mnemonic": "BIT 4, A",
            "handler": lambda: cpu.bit_r8(4, "A"),
            "cycles": 8,
        },
        0x68: {
            "mnemonic": "BIT 5, B",
            "handler": lambda: cpu.bit_r8(5, "B"),
            "cycles": 8,
        },
        0x69: {
            "mnemonic": "BIT 5, C",
            "handler": lambda: cpu.bit_r8(5, "C"),
            "cycles": 8,
        },
        0x6A: {
            "mnemonic": "BIT 5, D",
            "handler": lambda: cpu.bit_r8(5, "D"),
            "cycles": 8,
        },
        0x6B: {
            "mnemonic": "BIT 5, E",
            "handler": lambda: cpu.bit_r8(5, "E"),
            "cycles": 8,
        },
        0x6C: {
            "mnemonic": "BIT 5, H",
            "handler": lambda: cpu.bit_r8(5, "H"),
            "cycles": 8,
        },
        0x6D: {
            "mnemonic": "BIT 5, L",
            "handler": lambda: cpu.bit_r8(5, "L"),
            "cycles": 8,
        },
        0x6E: {
            "mnemonic": "BIT 5, (HL)",
            "handler": lambda: cpu.bit_hl(5),
            "cycles": 12,
        },
        0x6F: {
            "mnemonic": "BIT 5, A",
            "handler": lambda: cpu.bit_r8(5, "A"),
            "cycles": 8,
        },
        0x70: {
            "mnemonic": "BIT 6, B",
            "handler": lambda: cpu.bit_r8(6, "B"),
            "cycles": 8,
        },
        0x71: {
            "mnemonic": "BIT 6, C",
            "handler": lambda: cpu.bit_r8(6, "C"),
            "cycles": 8,
        },
        0x72: {
            "mnemonic": "BIT 6, D",
            "handler": lambda: cpu.bit_r8(6, "D"),
            "cycles": 8,
        },
        0x73: {
            "mnemonic": "BIT 6, E",
            "handler": lambda: cpu.bit_r8(6, "E"),
            "cycles": 8,
        },
        0x74: {
            "mnemonic": "BIT 6, H",
            "handler": lambda: cpu.bit_r8(6, "H"),
            "cycles": 8,
        },
        0x75: {
            "mnemonic": "BIT 6, L",
            "handler": lambda: cpu.bit_r8(6, "L"),
            "cycles": 8,
        },
        0x76: {
            "mnemonic": "BIT 6, (HL)",
            "handler": lambda: cpu.bit_hl(6),
            "cycles": 12,
        },
        0x77: {
            "mnemonic": "BIT 6, A",
            "handler": lambda: cpu.bit_r8(6, "A"),
            "cycles": 8,
        },
        0x78: {
            "mnemonic": "BIT 7, B",
            "handler": lambda: cpu.bit_r8(7, "B"),
            "cycles": 8,
        },
        0x79: {
            "mnemonic": "BIT 7, C",
            "handler": lambda: cpu.bit_r8(7, "C"),
            "cycles": 8,
        },
        0x7A: {
            "mnemonic": "BIT 7, D",
            "handler": lambda: cpu.bit_r8(7, "D"),
            "cycles": 8,
        },
        0x7B: {
            "mnemonic": "BIT 7, E",
            "handler": lambda: cpu.bit_r8(7, "E"),
            "cycles": 8,
        },
        0x7C: {
            "mnemonic": "BIT 7, H",
            "handler": lambda: cpu.bit_r8(7, "H"),
            "cycles": 8,
        },
        0x7D: {
            "mnemonic": "BIT 7, L",
            "handler": lambda: cpu.bit_r8(7, "L"),
            "cycles": 8,
        },
        0x7E: {
            "mnemonic": "BIT 7, (HL)",
            "handler": lambda: cpu.bit_hl(7),
            "cycles": 12,
        },
        0x7F: {
            "mnemonic": "BIT 7, A",
            "handler": lambda: cpu.bit_r8(7, "A"),
            "cycles": 8,
        },
        0x80: {
            "mnemonic": "RES 0, B",
            "handler": lambda: cpu.res_r8(0, "B"),
            "cycles": 8,
        },
        0x81: {
            "mnemonic": "RES 0, C",
            "handler": lambda: cpu.res_r8(0, "C"),
            "cycles": 8,
        },
        0x82: {
            "mnemonic": "RES 0, D",
            "handler": lambda: cpu.res_r8(0, "D"),
            "cycles": 8,
        },
        0x83: {
            "mnemonic": "RES 0, E",
            "handler": lambda: cpu.res_r8(0, "E"),
            "cycles": 8,
        },
        0x84: {
            "mnemonic": "RES 0, H",
            "handler": lambda: cpu.res_r8(0, "H"),
            "cycles": 8,
        },
        0x85: {
            "mnemonic": "RES 0, L",
            "handler": lambda: cpu.res_r8(0, "L"),
            "cycles": 8,
        },
        0x86: {
            "mnemonic": "RES 0, (HL)",
            "handler": lambda: cpu.res_hl(0),
            "cycles": 16,
        },
        0x87: {
            "mnemonic": "RES 0, A",
            "handler": lambda: cpu.res_r8(0, "A"),
            "cycles": 8,
        },
        0x88: {
            "mnemonic": "RES 1, B",
            "handler": lambda: cpu.res_r8(1, "B"),
            "cycles": 8,
        },
        0x89: {
            "mnemonic": "RES 1, C",
            "handler": lambda: cpu.res_r8(1, "C"),
            "cycles": 8,
        },
        0x8A: {
            "mnemonic": "RES 1, D",
            "handler": lambda: cpu.res_r8(1, "D"),
            "cycles": 8,
        },
        0x8B: {
            "mnemonic": "RES 1, E",
            "handler": lambda: cpu.res_r8(1, "E"),
            "cycles": 8,
        },
        0x8C: {
            "mnemonic": "RES 1, H",
            "handler": lambda: cpu.res_r8(1, "H"),
            "cycles": 8,
        },
        0x8D: {
            "mnemonic": "RES 1, L",
            "handler": lambda: cpu.res_r8(1, "L"),
            "cycles": 8,
        },
        0x8E: {
            "mnemonic": "RES 1, (HL)",
            "handler": lambda: cpu.res_hl(1),
            "cycles": 16,
        },
        0x8F: {
            "mnemonic": "RES 1, A",
            "handler": lambda: cpu.res_r8(1, "A"),
            "cycles": 8,
        },
        0x90: {
            "mnemonic": "RES 2, B",
            "handler": lambda: cpu.res_r8(2, "B"),
            "cycles": 8,
        },
        0x91: {
            "mnemonic": "RES 2, C",
            "handler": lambda: cpu.res_r8(2, "C"),
            "cycles": 8,
        },
        0x92: {
            "mnemonic": "RES 2, D",
            "handler": lambda: cpu.res_r8(2, "D"),
            "cycles": 8,
        },
        0x93: {
            "mnemonic": "RES 2, E",
            "handler": lambda: cpu.res_r8(2, "E"),
            "cycles": 8,
        },
        0x94: {
            "mnemonic": "RES 2, H",
            "handler": lambda: cpu.res_r8(2, "H"),
            "cycles": 8,
        },
        0x95: {
            "mnemonic": "RES 2, L",
            "handler": lambda: cpu.res_r8(2, "L"),
            "cycles": 8,
        },
        0x96: {
            "mnemonic": "RES 2, (HL)",
            "handler": lambda: cpu.res_hl(2),
            "cycles": 16,
        },
        0x97: {
            "mnemonic": "RES 2, A",
            "handler": lambda: cpu.res_r8(2, "A"),
            "cycles": 8,
        },
        0x98: {
            "mnemonic": "RES 3, B",
            "handler": lambda: cpu.res_r8(3, "B"),
            "cycles": 8,
        },
        0x99: {
            "mnemonic": "RES 3, C",
            "handler": lambda: cpu.res_r8(3, "C"),
            "cycles": 8,
        },
        0x9A: {
            "mnemonic": "RES 3, D",
            "handler": lambda: cpu.res_r8(3, "D"),
            "cycles": 8,
        },
        0x9B: {
            "mnemonic": "RES 3, E",
            "handler": lambda: cpu.res_r8(3, "E"),
            "cycles": 8,
        },
        0x9C: {
            "mnemonic": "RES 3, H",
            "handler": lambda: cpu.res_r8(3, "H"),
            "cycles": 8,
        },
        0x9D: {
            "mnemonic": "RES 3, L",
            "handler": lambda: cpu.res_r8(3, "L"),
            "cycles": 8,
        },
        0x9E: {
            "mnemonic": "RES 3, (HL)",
            "handler": lambda: cpu.res_hl(3),
            "cycles": 16,
        },
        0x9F: {
            "mnemonic": "RES 3, A",
            "handler": lambda: cpu.res_r8(3, "A"),
            "cycles": 8,
        },
        0xA0: {
            "mnemonic": "RES 4, B",
            "handler": lambda: cpu.res_r8(4, "B"),
            "cycles": 8,
        },
        0xA1: {
            "mnemonic": "RES 4, C",
            "handler": lambda: cpu.res_r8(4, "C"),
            "cycles": 8,
        },
        0xA2: {
            "mnemonic": "RES 4, D",
            "handler": lambda: cpu.res_r8(4, "D"),
            "cycles": 8,
        },
        0xA3: {
            "mnemonic": "RES 4, E",
            "handler": lambda: cpu.res_r8(4, "E"),
            "cycles": 8,
        },
        0xA4: {
            "mnemonic": "RES 4, H",
            "handler": lambda: cpu.res_r8(4, "H"),
            "cycles": 8,
        },
        0xA5: {
            "mnemonic": "RES 4, L",
            "handler": lambda: cpu.res_r8(4, "L"),
            "cycles": 8,
        },
        0xA6: {
            "mnemonic": "RES 4, (HL)",
            "handler": lambda: cpu.res_hl(4),
            "cycles": 16,
        },
        0xA7: {
            "mnemonic": "RES 4, A",
            "handler": lambda: cpu.res_r8(4, "A"),
            "cycles": 8,
        },
        0xA8: {
            "mnemonic": "RES 5, B",
            "handler": lambda: cpu.res_r8(5, "B"),
            "cycles": 8,
        },
        0xA9: {
            "mnemonic": "RES 5, C",
            "handler": lambda: cpu.res_r8(5, "C"),
            "cycles": 8,
        },
        0xAA: {
            "mnemonic": "RES 5, D",
            "handler": lambda: cpu.res_r8(5, "D"),
            "cycles": 8,
        },
        0xAB: {
            "mnemonic": "RES 5, E",
            "handler": lambda: cpu.res_r8(5, "E"),
            "cycles": 8,
        },
        0xAC: {
            "mnemonic": "RES 5, H",
            "handler": lambda: cpu.res_r8(5, "H"),
            "cycles": 8,
        },
        0xAD: {
            "mnemonic": "RES 5, L",
            "handler": lambda: cpu.res_r8(5, "L"),
            "cycles": 8,
        },
        0xAE: {
            "mnemonic": "RES 5, (HL)",
            "handler": lambda: cpu.res_hl(5),
            "cycles": 16,
        },
        0xAF: {
            "mnemonic": "RES 5, A",
            "handler": lambda: cpu.res_r8(5, "A"),
            "cycles": 8,
        },
        0xB0: {
            "mnemonic": "RES 6, B",
            "handler": lambda: cpu.res_r8(6, "B"),
            "cycles": 8,
        },
        0xB1: {
            "mnemonic": "RES 6, C",
            "handler": lambda: cpu.res_r8(6, "C"),
            "cycles": 8,
        },
        0xB2: {
            "mnemonic": "RES 6, D",
            "handler": lambda: cpu.res_r8(6, "D"),
            "cycles": 8,
        },
        0xB3: {
            "mnemonic": "RES 6, E",
            "handler": lambda: cpu.res_r8(6, "E"),
            "cycles": 8,
        },
        0xB4: {
            "mnemonic": "RES 6, H",
            "handler": lambda: cpu.res_r8(6, "H"),
            "cycles": 8,
        },
        0xB5: {
            "mnemonic": "RES 6, L",
            "handler": lambda: cpu.res_r8(6, "L"),
            "cycles": 8,
        },
        0xB6: {
            "mnemonic": "RES 6, (HL)",
            "handler": lambda: cpu.res_hl(6),
            "cycles": 16,
        },
        0xB7: {
            "mnemonic": "RES 6, A",
            "handler": lambda: cpu.res_r8(6, "A"),
            "cycles": 8,
        },
        0xB8: {
            "mnemonic": "RES 7, B",
            "handler": lambda: cpu.res_r8(7, "B"),
            "cycles": 8,
        },
        0xB9: {
            "mnemonic": "RES 7, C",
            "handler": lambda: cpu.res_r8(7, "C"),
            "cycles": 8,
        },
        0xBA: {
            "mnemonic": "RES 7, D",
            "handler": lambda: cpu.res_r8(7, "D"),
            "cycles": 8,
        },
        0xBB: {
            "mnemonic": "RES 7, E",
            "handler": lambda: cpu.res_r8(7, "E"),
            "cycles": 8,
        },
        0xBC: {
            "mnemonic": "RES 7, H",
            "handler": lambda: cpu.res_r8(7, "H"),
            "cycles": 8,
        },
        0xBD: {
            "mnemonic": "RES 7, L",
            "handler": lambda: cpu.res_r8(7, "L"),
            "cycles": 8,
        },
        0xBE: {
            "mnemonic": "RES 7, (HL)",
            "handler": lambda: cpu.res_hl(7),
            "cycles": 16,
        },
        0xBF: {
            "mnemonic": "RES 7, A",
            "handler": lambda: cpu.res_r8(7, "A"),
            "cycles": 8,
        },
        0xC0: {
            "mnemonic": "SET 0, B",
            "handler": lambda: cpu.set_r8(0, "B"),
            "cycles": 8,
        },
        0xC1: {
            "mnemonic": "SET 0, C",
            "handler": lambda: cpu.set_r8(0, "C"),
            "cycles": 8,
        },
        0xC2: {
            "mnemonic": "SET 0, D",
            "handler": lambda: cpu.set_r8(0, "D"),
            "cycles": 8,
        },
        0xC3: {
            "mnemonic": "SET 0, E",
            "handler": lambda: cpu.set_r8(0, "E"),
            "cycles": 8,
        },
        0xC4: {
            "mnemonic": "SET 0, H",
            "handler": lambda: cpu.set_r8(0, "H"),
            "cycles": 8,
        },
        0xC5: {
            "mnemonic": "SET 0, L",
            "handler": lambda: cpu.set_r8(0, "L"),
            "cycles": 8,
        },
        0xC6: {
            "mnemonic": "SET 0, (HL)",
            "handler": lambda: cpu.set_hl(0),
            "cycles": 16,
        },
        0xC7: {
            "mnemonic": "SET 0, A",
            "handler": lambda: cpu.set_r8(0, "A"),
            "cycles": 8,
        },
        0xC8: {
            "mnemonic": "SET 1, B",
            "handler": lambda: cpu.set_r8(1, "B"),
            "cycles": 8,
        },
        0xC9: {
            "mnemonic": "SET 1, C",
            "handler": lambda: cpu.set_r8(1, "C"),
            "cycles": 8,
        },
        0xCA: {
            "mnemonic": "SET 1, D",
            "handler": lambda: cpu.set_r8(1, "D"),
            "cycles": 8,
        },
        0xCB: {
            "mnemonic": "SET 1, E",
            "handler": lambda: cpu.set_r8(1, "E"),
            "cycles": 8,
        },
        0xCC: {
            "mnemonic": "SET 1, H",
            "handler": lambda: cpu.set_r8(1, "H"),
            "cycles": 8,
        },
        0xCD: {
            "mnemonic": "SET 1, L",
            "handler": lambda: cpu.set_r8(1, "L"),
            "cycles": 8,
        },
        0xCE: {
            "mnemonic": "SET 1, (HL)",
            "handler": lambda: cpu.set_hl(1),
            "cycles": 16,
        },
        0xCF: {
            "mnemonic": "SET 1, A",
            "handler": lambda: cpu.set_r8(1, "A"),
            "cycles": 8,
        },
        0xD0: {
            "mnemonic": "SET 2, B",
            "handler": lambda: cpu.set_r8(2, "B"),
            "cycles": 8,
        },
        0xD1: {
            "mnemonic": "SET 2, C",
            "handler": lambda: cpu.set_r8(2, "C"),
            "cycles": 8,
        },
        0xD2: {
            "mnemonic": "SET 2, D",
            "handler": lambda: cpu.set_r8(2, "D"),
            "cycles": 8,
        },
        0xD3: {
            "mnemonic": "SET 2, E",
            "handler": lambda: cpu.set_r8(2, "E"),
            "cycles": 8,
        },
        0xD4: {
            "mnemonic": "SET 2, H",
            "handler": lambda: cpu.set_r8(2, "H"),
            "cycles": 8,
        },
        0xD5: {
            "mnemonic": "SET 2, L",
            "handler": lambda: cpu.set_r8(2, "L"),
            "cycles": 8,
        },
        0xD6: {
            "mnemonic": "SET 2, (HL)",
            "handler": lambda: cpu.set_hl(2),
            "cycles": 16,
        },
        0xD7: {
            "mnemonic": "SET 2, A",
            "handler": lambda: cpu.set_r8(2, "A"),
            "cycles": 8,
        },
        0xD8: {
            "mnemonic": "SET 3, B",
            "handler": lambda: cpu.set_r8(3, "B"),
            "cycles": 8,
        },
        0xD9: {
            "mnemonic": "SET 3, C",
            "handler": lambda: cpu.set_r8(3, "C"),
            "cycles": 8,
        },
        0xDA: {
            "mnemonic": "SET 3, D",
            "handler": lambda: cpu.set_r8(3, "D"),
            "cycles": 8,
        },
        0xDB: {
            "mnemonic": "SET 3, E",
            "handler": lambda: cpu.set_r8(3, "E"),
            "cycles": 8,
        },
        0xDC: {
            "mnemonic": "SET 3, H",
            "handler": lambda: cpu.set_r8(3, "H"),
            "cycles": 8,
        },
        0xDD: {
            "mnemonic": "SET 3, L",
            "handler": lambda: cpu.set_r8(3, "L"),
            "cycles": 8,
        },
        0xDE: {
            "mnemonic": "SET 3, (HL)",
            "handler": lambda: cpu.set_hl(3),
            "cycles": 16,
        },
        0xDF: {
            "mnemonic": "SET 3, A",
            "handler": lambda: cpu.set_r8(3, "A"),
            "cycles": 8,
        },
        0xE0: {
            "mnemonic": "SET 4, B",
            "handler": lambda: cpu.set_r8(4, "B"),
            "cycles": 8,
        },
        0xE1: {
            "mnemonic": "SET 4, C",
            "handler": lambda: cpu.set_r8(4, "C"),
            "cycles": 8,
        },
        0xE2: {
            "mnemonic": "SET 4, D",
            "handler": lambda: cpu.set_r8(4, "D"),
            "cycles": 8,
        },
        0xE3: {
            "mnemonic": "SET 4, E",
            "handler": lambda: cpu.set_r8(4, "E"),
            "cycles": 8,
        },
        0xE4: {
            "mnemonic": "SET 4, H",
            "handler": lambda: cpu.set_r8(4, "H"),
            "cycles": 8,
        },
        0xE5: {
            "mnemonic": "SET 4, L",
            "handler": lambda: cpu.set_r8(4, "L"),
            "cycles": 8,
        },
        0xE6: {
            "mnemonic": "SET 4, (HL)",
            "handler": lambda: cpu.set_hl(4),
            "cycles": 16,
        },
        0xE7: {
            "mnemonic": "SET 4, A",
            "handler": lambda: cpu.set_r8(4, "A"),
            "cycles": 8,
        },
        0xE8: {
            "mnemonic": "SET 5, B",
            "handler": lambda: cpu.set_r8(5, "B"),
            "cycles": 8,
        },
        0xE9: {
            "mnemonic": "SET 5, C",
            "handler": lambda: cpu.set_r8(5, "C"),
            "cycles": 8,
        },
        0xEA: {
            "mnemonic": "SET 5, D",
            "handler": lambda: cpu.set_r8(5, "D"),
            "cycles": 8,
        },
        0xEB: {
            "mnemonic": "SET 5, E",
            "handler": lambda: cpu.set_r8(5, "E"),
            "cycles": 8,
        },
        0xEC: {
            "mnemonic": "SET 5, H",
            "handler": lambda: cpu.set_r8(5, "H"),
            "cycles": 8,
        },
        0xED: {
            "mnemonic": "SET 5, L",
            "handler": lambda: cpu.set_r8(5, "L"),
            "cycles": 8,
        },
        0xEE: {
            "mnemonic": "SET 5, (HL)",
            "handler": lambda: cpu.set_hl(5),
            "cycles": 16,
        },
        0xEF: {
            "mnemonic": "SET 5, A",
            "handler": lambda: cpu.set_r8(5, "A"),
            "cycles": 8,
        },
        0xF0: {
            "mnemonic": "SET 6, B",
            "handler": lambda: cpu.set_r8(6, "B"),
            "cycles": 8,
        },
        0xF1: {
            "mnemonic": "SET 6, C",
            "handler": lambda: cpu.set_r8(6, "C"),
            "cycles": 8,
        },
        0xF2: {
            "mnemonic": "SET 6, D",
            "handler": lambda: cpu.set_r8(6, "D"),
            "cycles": 8,
        },
        0xF3: {
            "mnemonic": "SET 6, E",
            "handler": lambda: cpu.set_r8(6, "E"),
            "cycles": 8,
        },
        0xF4: {
            "mnemonic": "SET 6, H",
            "handler": lambda: cpu.set_r8(6, "H"),
            "cycles": 8,
        },
        0xF5: {
            "mnemonic": "SET 6, L",
            "handler": lambda: cpu.set_r8(6, "L"),
            "cycles": 8,
        },
        0xF6: {
            "mnemonic": "SET 6, (HL)",
            "handler": lambda: cpu.set_hl(6),
            "cycles": 16,
        },
        0xF7: {
            "mnemonic": "SET 6, A",
            "handler": lambda: cpu.set_r8(6, "A"),
            "cycles": 8,
        },
        0xF8: {
            "mnemonic": "SET 7, B",
            "handler": lambda: cpu.set_r8(7, "B"),
            "cycles": 8,
        },
        0xF9: {
            "mnemonic": "SET 7, C",
            "handler": lambda: cpu.set_r8(7, "C"),
            "cycles": 8,
        },
        0xFA: {
            "mnemonic": "SET 7, D",
            "handler": lambda: cpu.set_r8(7, "D"),
            "cycles": 8,
        },
        0xFB: {
            "mnemonic": "SET 7, E",
            "handler": lambda: cpu.set_r8(7, "E"),
            "cycles": 8,
        },
        0xFC: {
            "mnemonic": "SET 7, H",
            "handler": lambda: cpu.set_r8(7, "H"),
            "cycles": 8,
        },
        0xFD: {
            "mnemonic": "SET 7, L",
            "handler": lambda: cpu.set_r8(7, "L"),
            "cycles": 8,
        },
        0xFE: {
            "mnemonic": "SET 7, (HL)",
            "handler": lambda: cpu.set_hl(7),
            "cycles": 16,
        },
        0xFF: {
            "mnemonic": "SET 7, A",
            "handler": lambda: cpu.set_r8(7, "A"),
            "cycles": 8,
        },
    }
