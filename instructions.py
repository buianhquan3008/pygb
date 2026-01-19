from bus import Bus
from dataclasses import dataclass
from typing import Any, Optional


@dataclass
class Reg:
    register: str

    def read(self, bus: Bus) -> int:
        return bus.get_register(self.register)

    def write(self, bus: Bus, value: int):
        bus.set_register(self.register, value)


@dataclass
class Addr:
    address: int

    def read(self, bus: Bus) -> int:
        return bus.read(self.address)

    def write(self, bus: Bus, value: int):
        bus.write(self.address, value)

    def write_16(self, bus: Bus, value_16: int):
        bus.write(self.address, value_16 & 0xFF)
        bus.write(self.address + 1, value_16 >> 8)


@dataclass
class AddrReg:
    register: str

    def read(self, bus: Bus) -> int:
        address = bus.get_register(self.register)
        return bus.read(address)

    def write(self, bus: Bus, value: int):
        address = bus.get_register(self.register)
        bus.write(address, value)


@dataclass
class Val:
    value: int

    def read(self, _bus: Bus) -> int:
        return self.value


@dataclass
class HighPageAddrReg:
    register: str

    def write(self, bus: Bus, value: int):
        high_page_address = bus.get_register(self.register)
        bus.write(0xFF00 + high_page_address, value)

    def read(self, bus: Bus) -> int:
        high_page_address = bus.get_register(self.register)
        return bus.read(0xFF00 + high_page_address)


@dataclass
class HighPageAddr:
    relative_address: int

    def read(self, bus: Bus) -> int:
        return bus.read(0xFF00 + self.relative_address)

    def write(self, bus: Bus, value: int):
        bus.write(0xFF00 + self.relative_address, value)


class Instruction:
    cycles = 4

    def execute(self, bus: Bus) -> int:
        raise Exception("Not implemented")


@dataclass
class NOP(Instruction):
    """Noop"""

    def execute(self, bus: Bus):
        return 4


@dataclass
class HALT(Instruction):
    """Halt CPU until interrupt occurs"""

    def execute(self, bus: Bus):
        bus.cpu.halted = True
        return 4


@dataclass
class JP(Instruction):
    """Jump"""

    cc: Optional[str]
    destination: Any

    def execute(self, bus: Bus):
        if self.cc is None or bus.get_flag_condition(self.cc):
            if type(self.destination) == Addr:
                bus.cpu.registers["PC"] = self.destination.address
                return 16
            elif type(self.destination) == AddrReg:
                bus.cpu.registers["PC"] = bus.get_register(self.destination.register)
                return 4
            else:
                raise ValueError(f"Unhandled jump destination: {self.destination}")
        else:
            return 12


@dataclass
class XOR(Instruction):
    """XOR"""

    target: Any
    cycles: int

    def execute(self, bus: Bus):
        bus.set_register("A", self.target.read(bus) ^ bus.get_register("A"))
        if bus.get_register("A") == 0:
            bus.set_register("F", 0b1000 << 4)
        else:
            bus.set_register("F", 0)

        return self.cycles


@dataclass
class LD(Instruction):
    """Load"""

    destination: Any
    source: Any
    cycles: int

    def execute(self, bus: Bus):
        value = self.source.read(bus)
        self.destination.write(bus, value)
        return self.cycles


@dataclass
class LD_16bit(Instruction):
    """Load"""

    destination: Any
    source: Any
    cycles: int

    def execute(self, bus: Bus):
        value = self.source.read(bus)
        self.destination.write_16(bus, value)
        return self.cycles


@dataclass
class SLA(Instruction):
    """Shift n left into carry"""

    n: Any
    cycles: int

    def execute(self, bus: Bus):
        shifted = self.n.read(bus) << 1
        self.n.write(bus, shifted)
        bus.cpu.update_flags(
            z=shifted & 0xFF == 0,
            n=0,
            h=0,
            c=shifted >= 0xFF,
        )
        return self.cycles


@dataclass
class SRA(Instruction):
    """Shift n right into carry. Bit 7 is kept the same."""

    n: Any
    cycles: int

    def execute(self, bus: Bus):
        value = self.n.read(bus)
        old_bit_7 = value & 0b1000_0000
        old_bit_0 = value & 0b1 == 0b1
        shifted = value >> 1
        shifted += old_bit_7
        self.n.write(bus, shifted)
        bus.cpu.update_flags(
            z=shifted == 0,
            n=0,
            h=0,
            c=old_bit_0,
        )

        return self.cycles


@dataclass
class SET(Instruction):
    """Set bit"""

    bit: int
    target: Any
    cycles: int

    def execute(self, bus: Bus):
        value = self.target.read(bus)
        bitmask = 1 << self.bit
        self.target.write(bus, value | bitmask)

        return self.cycles


@dataclass
class RES(Instruction):
    """Reset bit"""

    bit: int
    target: Any
    cycles: int

    def execute(self, bus: Bus):
        value = self.target.read(bus)
        bitmask = ~(1 << self.bit)
        self.target.write(bus, value & bitmask)

        return self.cycles


@dataclass
class LDD(Instruction):
    """Load decrement"""

    destination: Any
    source: Any

    def execute(self, bus: Bus):
        value = self.source.read(bus)
        if type(self.source) == AddrReg:
            bus.decrement(self.source.register)

        self.destination.write(bus, value)
        if type(self.destination) == AddrReg:
            bus.decrement(self.destination.register)

        return 8


@dataclass
class DEC(Instruction):
    """Decrement register"""

    target: Any
    affect_flags: bool
    cycles: int

    def execute(self, bus: Bus):
        value = self.target.read(bus)
        result = value - 1
        self.target.write(bus, result)

        if self.affect_flags:
            bus.set_bit("F", 7, result == 0)
            bus.set_bit("F", 6, True)
            bus.set_bit("F", 5, (value & 0xF) - 1 < 0)

        return self.cycles


@dataclass
class SUB(Instruction):
    """Subtract from A"""

    n: Any
    cycles: int

    def execute(self, bus: Bus):
        other_value = self.n.read(bus)
        target = bus.get_register("A")
        result = target - other_value

        bus.set_register("A", result)

        bus.set_bit("F", 7, result == 0)
        bus.set_bit("F", 6, True)
        bus.set_bit("F", 5, (target & 0xF) - (other_value & 0xF) < 0)
        bus.set_bit("F", 4, target < other_value)

        return self.cycles


@dataclass
class SBC(Instruction):
    """Subtract n + Carry flag from A"""

    n: Any
    cycles: int

    def execute(self, bus: Bus):
        target = bus.get_register("A")
        value = self.n.read(bus)

        result = target - value
        lower_result = (target & 0xF) - (value & 0xF)
        if bus.get_flag_condition("C"):
            result -= 1
            lower_result -= 1
        bus.set_register("A", result)

        bus.set_bit("F", 7, result & 0xFF == 0)
        bus.set_bit("F", 6, True)
        bus.set_bit("F", 5, lower_result < 0)
        bus.set_bit("F", 4, result < 0)

        return self.cycles


@dataclass
class JR(Instruction):
    """Jump relative"""

    cc: Optional[str]
    relative_address: int

    def execute(self, bus: Bus):
        if self.cc is None or bus.get_flag_condition(self.cc):
            bus.cpu.registers["PC"] += self.relative_address
            return 12
        else:
            return 8


@dataclass
class INC(Instruction):
    """Increment register or memory"""

    target: Any
    affect_flags: bool
    cycles: int

    def execute(self, bus: Bus):
        target = self.target.read(bus)
        incremented = target + 1
        self.target.write(bus, incremented)

        if self.affect_flags:
            bus.set_bit("F", 7, incremented & 0xFF == 0)
            bus.set_bit("F", 6, False)
            bus.set_bit("F", 5, (target & 0xF) + 1 > 0xF)
        return self.cycles


@dataclass
class LDH(Instruction):
    """Load from/to page at the end of the memory"""

    destination: Any
    source: Any

    def execute(self, bus: Bus):
        value = self.source.read(bus)
        self.destination.write(bus, value)
        return 12


@dataclass
class DI(Instruction):
    """Disable interrupt"""

    def execute(self, bus: Bus):
        bus.cpu.int_master_enabled = False
        return 4


@dataclass
class EI(Instruction):
    """Enable interrupts"""

    def execute(self, bus: Bus):
        bus.cpu.enabling_ime = True
        return 4


@dataclass
class CP(Instruction):
    """Compare register with other value"""

    register: str
    other: Any
    cycles: int

    def execute(self, bus: Bus):
        target = bus.get_register(self.register)
        other_value = self.other.read(bus)

        bus.set_bit("F", 7, target == other_value)
        bus.set_bit("F", 6, True)
        bus.set_bit("F", 5, (target & 0xF) - (other_value & 0xF) < 0)
        bus.set_bit("F", 4, target < other_value)

        return self.cycles


@dataclass
class LDI(Instruction):
    """Load and increment"""

    destination: Any
    source: Any

    def execute(self, bus: Bus):
        value = self.source.read(bus)
        if type(self.source) == AddrReg:
            bus.increment(self.source.register)

        self.destination.write(bus, value)

        if type(self.destination) == AddrReg:
            bus.increment(self.destination.register)

        return 8


@dataclass
class CALL(Instruction):
    """Call subroutine"""

    cc: Optional[str]
    address: int

    def execute(self, bus: Bus):
        if self.cc is None or bus.get_flag_condition(self.cc):
            bus.push_to_stack(bus.cpu.registers["PC"])
            bus.cpu.registers["PC"] = self.address
            return 24
        return 12


@dataclass
class OR(Instruction):
    """OR"""

    other: Any
    cycles: int

    def execute(self, bus: Bus):
        bus.set_register("A", bus.get_register("A") | self.other.read(bus))

        bus.set_bit("F", 7, bus.get_register("A") == 0)
        bus.set_bit("F", 6, False)
        bus.set_bit("F", 5, False)
        bus.set_bit("F", 4, False)
        return self.cycles


@dataclass
class AND(Instruction):
    """AND"""

    other: Any
    cycles: int

    def execute(self, bus: Bus):
        bus.set_register("A", bus.get_register("A") & self.other.read(bus))

        bus.set_bit("F", 7, bus.get_register("A") == 0)
        bus.set_bit("F", 6, False)
        bus.set_bit("F", 5, True)
        bus.set_bit("F", 4, False)
        return self.cycles


@dataclass
class RET(Instruction):
    """Return from subroutine"""

    cc: Optional[str]

    def execute(self, bus: Bus):

        if self.cc is not None:
            if bus.get_flag_condition(self.cc):
                return_address = bus.pop_from_stack()
                bus.cpu.registers["PC"] = return_address
                return 20
            else:
                return 8
        else:
            return_address = bus.pop_from_stack()
            bus.cpu.registers["PC"] = return_address
            return 16


@dataclass
class RETI(Instruction):
    """Return from interrupt"""

    def execute(self, bus: Bus):
        return_address = bus.pop_from_stack()
        bus.cpu.registers["PC"] = return_address
        bus.cpu.int_master_enabled = True
        return 16


@dataclass
class POP(Instruction):
    """Pop from stack"""

    register_pair: str

    def execute(self, bus: Bus):
        popped = bus.pop_from_stack()
        if popped >= 256**2:
            raise ValueError(f"Popped {popped} from stack. [{self}]")
        bus.set_register(self.register_pair, popped)

        return 12


@dataclass
class PUSH(Instruction):
    """Push to stack"""

    register_pair: str

    def execute(self, bus: Bus):
        value = bus.get_register(self.register_pair)
        if value >= 256**2:
            raise ValueError(f"Tried to push {value} from {self.register_pair}")
        bus.push_to_stack(value)
        return 16


@dataclass
class CPL(Instruction):
    """Complement A register (flip bits)"""

    def execute(self, bus: Bus):
        bus.set_register("A", ~bus.get_register("A"))

        bus.set_bit("F", 6, True)
        bus.set_bit("F", 5, True)

        return 4


@dataclass
class RLC(Instruction):
    """Rotate n left. Old bit 7 to carry flag"""

    operand: Any
    cycles: int

    def execute(self, bus: Bus):
        value = self.operand.read(bus)
        rotated = value << 1
        old_bit_7 = rotated > 0xFF
        if old_bit_7:
            rotated += 1
        self.operand.write(bus, rotated)

        bus.set_bit("F", 7, rotated & 0xFF == 0)
        bus.set_bit("F", 6, False)
        bus.set_bit("F", 5, False)
        bus.set_bit("F", 4, old_bit_7)

        return self.cycles


@dataclass
class RRC(Instruction):
    """Rotate n right. Old bit 0 to Carry Flag"""

    operand: Any
    cycles: int

    def execute(self, bus: Bus):
        value = self.operand.read(bus)
        rotated = value >> 1
        old_bit_0 = value & 0b1 == 0b1
        if old_bit_0:
            rotated += 0b1000_0000
        self.operand.write(bus, rotated)

        bus.set_bit("F", 7, rotated == 0)
        bus.set_bit("F", 6, False)
        bus.set_bit("F", 5, False)
        bus.set_bit("F", 4, old_bit_0)

        return self.cycles


@dataclass
class RL(Instruction):
    """Rotate n left through carry"""

    operand: Any
    cycles: int

    def execute(self, bus: Bus):
        value = self.operand.read(bus)

        rotated = value << 1
        if bus.get_flag_condition("C"):
            rotated += 1

        self.operand.write(bus, rotated)

        bus.set_bit("F", 7, rotated & 0xFF == 0)
        bus.set_bit("F", 6, False)
        bus.set_bit("F", 5, False)
        bus.set_bit("F", 4, rotated > 0xFF)
        return self.cycles


@dataclass
class RLA(Instruction):
    """Rotate A left through carry"""

    def execute(self, bus: Bus):
        rotated = bus.get_register("A") << 1
        if bus.get_flag_condition("C"):
            rotated = rotated + 1

        bus.set("A", rotated)

        bus.set_bit("F", 7, False)
        bus.set_bit("F", 6, False)
        bus.set_bit("F", 5, False)
        bus.set_bit("F", 4, rotated > 0xFF)
        return 4


@dataclass
class ADC(Instruction):
    """Add n + carry flag into A"""

    n: Any
    cycles: int

    def execute(self, bus: Bus):
        value = self.n.read(bus)
        target = bus.get_register("A")
        carry_flag = bus.get_flag_condition("C")
        result = target + value
        lower_result = (target & 0xF) + (value & 0xF)
        if carry_flag:
            result += 1
            lower_result += 1

        bus.set_register("A", result)

        bus.set_bit("F", 7, result & 0xFF == 0)
        bus.set_bit("F", 6, False)
        bus.set_bit("F", 5, lower_result > 0xF)
        bus.set_bit("F", 4, result > 0xFF)

        return self.cycles


@dataclass
class SWAP(Instruction):
    """Swap upper & lower nibbles"""

    operand: Any
    cycles: int

    def execute(self, bus: Bus):
        value = self.operand.read(bus)

        swapped = ((value & 0b0000_1111) << 4) | ((value & 0b1111_0000) >> 4)

        self.operand.write(bus, swapped)

        bus.set_bit("F", 7, swapped == 0)
        bus.set_bit("F", 6, False)
        bus.set_bit("F", 5, False)
        bus.set_bit("F", 4, False)

        return self.cycles


@dataclass
class RST(Instruction):
    """Restart"""

    address: int

    def execute(self, bus: Bus):
        bus.push_to_stack(bus.cpu.registers["PC"])
        bus.cpu.registers["PC"] = self.address
        return 16


@dataclass
class ADD(Instruction):
    """Add n to destination"""

    destination: Any
    n: Any
    cycles: int

    def execute(self, bus: Bus):
        target = self.destination.read(bus)
        value = self.n.read(bus)
        result = target + value
        self.destination.write(bus, result)

        bus.set_bit("F", 7, result & 0xFF == 0)
        bus.set_bit("F", 6, False)
        bus.set_bit("F", 5, ((target & 0xF) + (value & 0xF)) >= 16)
        bus.set_bit("F", 4, result > 0xFF)

        return self.cycles


@dataclass
class ADD_HL(Instruction):
    """Add n (16b) to HL"""

    n: Any

    def execute(self, bus: Bus):
        target = bus.get_register("HL")
        value = self.n.read(bus)
        result = target + value
        bus.set_register("HL", result)

        bus.set_bit("F", 6, False)
        bus.set_bit("F", 5, (target & 0xFFF) + (value & 0xFFF) > 0xFFF)
        bus.set_bit("F", 4, result > 0xFFFF)

        return 8


@dataclass
class ADD_SP(Instruction):
    """Add n (8b signed) to SP"""

    n: int

    def execute(self, bus: Bus):
        sp = bus.cpu.registers["SP"]
        value = self.n
        result = sp + value
        bus.stack_pointer = result

        bus.set_bit("F", 7, False)
        bus.set_bit("F", 6, False)
        # bus.set_bit("F", 5, (sp & 0xFFF) + (value & 0xFFF) > 0xFFF)
        # bus.set_bit("F", 4, result > 0xFFFF)

        if self.n >= 0:
            bus.set_bit("F", 5, (sp & 0xF) + (self.n & 0xF) > 0xF)
            bus.set_bit("F", 4, (sp & 0xFF) + self.n > 0xFF)
        else:
            bus.set_bit("F", 5, (result & 0xF) <= (sp & 0xF))
            bus.set_bit("F", 4, (result & 0xFF) <= (sp & 0xFF))

        return 16


@dataclass
class BIT(Instruction):
    """Test bit in register"""

    bit: int
    target: Any
    cycles: int

    def execute(self, bus: Bus):
        is_set = get_bit(self.target.read(bus), self.bit)
        bus.set_bit("F", 7, not is_set)
        bus.set_bit("F", 6, False)
        bus.set_bit("F", 5, True)

        return self.cycles


@dataclass
class SRL(Instruction):
    """Shift n right into carry"""

    n: Any
    cycles: int

    def execute(self, bus: Bus):
        before = self.n.read(bus)
        result = before >> 1
        self.n.write(bus, result)

        bus.set_bit("F", 7, result == 0)
        bus.set_bit("F", 6, False)
        bus.set_bit("F", 5, False)
        bus.set_bit("F", 4, before % 2 == 1)

        return self.cycles


@dataclass
class RR(Instruction):
    """Rotate n right through carry"""

    n: Any
    cycles: int

    def execute(self, bus: Bus):
        _rotate_right_through_carry(bus, self.n)
        return self.cycles


@dataclass
class RRA(Instruction):
    """Rotate A right through carry"""

    def execute(self, bus: Bus):
        before = bus.get_register("A")
        result = before >> 1
        if bus.get_bit("F", 4):
            result += 0b1000_0000
        bus.set_register("A", result)

        bus.set_bit("F", 7, False)
        bus.set_bit("F", 6, False)
        bus.set_bit("F", 5, False)
        bus.set_bit("F", 4, before & 1)

        return 4


@dataclass
class RLCA(Instruction):
    """Rotate A left. Old bit 7 to carry flag"""

    def execute(self, bus: Bus):
        result = bus.get_register("A") << 1
        if result > 0xFF:
            result += 1
        bus.set_register("A", result)
        bus.set_bit("F", 7, False)
        bus.set_bit("F", 6, False)
        bus.set_bit("F", 5, False)
        bus.set_bit("F", 4, result > 0xFF)

        return 4


@dataclass
class LD_HL(Instruction):
    """Put SP + n into HL"""

    n: int

    def execute(self, bus: Bus):
        sp = bus.stack_pointer
        value = self.n
        result = sp + value
        bus.set_register("HL", result)

        bus.set_bit("F", 7, False)
        bus.set_bit("F", 6, False)

        if self.n >= 0:
            bus.set_bit("F", 5, (sp & 0xF) + (value & 0xF) > 0xF)
            bus.set_bit("F", 4, (sp & 0xFF) + self.n > 0xFF)
        else:
            bus.set_bit("F", 5, (result & 0xF) <= (sp & 0xF))
            bus.set_bit("F", 4, (result & 0xFF) <= (sp & 0xFF))

        return 12


@dataclass
class STOP(Instruction):
    """Stop CPU and LCD until button is pressed"""

    def execute(self, bus: Bus):
        # bus.cpu.stopped = True
        bus.write(0xFF04, 0)  # Write to DIV
        # TODO Timer should stop running here (https://gbdev.io/pandocs/#ff04-div-divider-register-r-w)
        return 4


@dataclass
class SCF(Instruction):
    """Set Carry flag"""

    def execute(self, bus: Bus):
        bus.set_bit("F", 6, False)
        bus.set_bit("F", 5, False)
        bus.set_bit("F", 4, True)
        return 4


@dataclass
class CCF(Instruction):
    """Complement Carry flag"""

    def execute(self, bus: Bus):
        bus.set_bit("F", 6, False)
        bus.set_bit("F", 5, False)
        carry = bus.get_bit("F", 4)
        bus.set_bit("F", 4, not carry)
        return 4


@dataclass
class RRCA(Instruction):
    """Rotate A right. Old bit 0 to Carry flag"""

    def execute(self, bus: Bus):
        before = bus.get_register("A")
        rotated = before >> 1
        if before & 1:
            rotated = rotated | 0b1000_0000
        bus.set_register("A", rotated)

        bus.set_bit("F", 7, False)
        bus.set_bit("F", 6, False)
        bus.set_bit("F", 5, False)
        bus.set_bit("F", 4, before & 1)
        return 4


@dataclass
class DAA(Instruction):
    """Decimal adjust register A"""

    def execute(self, bus: Bus):

        # Algorithm copied from https://forums.nesdev.com/viewtopic.php?t=15944

        a = bus.get_register("A")
        n = bus.get_flag_condition("N")
        c = bus.get_flag_condition("C")
        h = bus.get_flag_condition("H")

        if not n:
            # after an addition, adjust if (half-)carry occurred or if result is out of bounds
            if c or a > 0x99:
                a += 0x60
                bus.set_bit("F", 4, True)
            if h or (a & 0x0F) > 0x09:
                a += 0x6
        else:
            # after a subtraction, only adjust if (half-)carry occurred
            if c:
                a -= 0x60
            if h:
                a -= 0x6

        bus.set_register("A", a)

        bus.set_bit("F", 7, bus.get_register("A") == 0)
        bus.set_bit("F", 5, False)
        return 4


def _rotate_right_through_carry(bus: Bus, n: Any):
    before = n.read(bus)
    result = before >> 1
    if bus.get_bit("F", 4):
        result += 0b1000_0000
    n.write(bus, result)
    bus.set_bit("F", 7, result == 0)
    bus.set_bit("F", 6, False)
    bus.set_bit("F", 5, False)
    bus.set_bit("F", 4, before % 2 == 1)


def get_bit(value: int, bit: int) -> bool:
    bitmask = 1 << bit
    return bool(value & bitmask)
