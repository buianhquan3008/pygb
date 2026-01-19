from timer import Timer
import time

# from opcodes import get_opcodes
# from cb_opcodes import get_cb_opcodes
import logging

logging.basicConfig(level=logging.INFO)


class CPU:
    def __init__(self, bus):
        self.bus = bus  # Reference to the bus that handles memory and I/O
        self.timer = Timer(self)
        self.registers = {
            "A": 0xB0,  # Upper 8 bits of AF
            "F": 0x01,  # Lower 8 bits of AF (flags)
            "B": 0x13,  # Upper 8 bits of BC
            "C": 0x00,  # Lower 8 bits of BC
            "D": 0xD8,  # Upper 8 bits of DE
            "E": 0x00,  # Lower 8 bits of DE
            "H": 0x4D,  # Upper 8 bits of HL
            "L": 0x01,  # Lower 8 bits of HL
            "SP": 0xFFFE,  # Stack Pointer
            "PC": 0x0100,  # Program Counter
        }
        self.pre_time = time.perf_counter()
        self.clock_cycles = 0

        # self.memory = [0] * 0x10000

        self.running = True

        # Interrupt and halt-related flags
        self.int_master_enabled = False  # Interrupts disabled at startup
        self.enabling_ime = False
        self.halted = False  # CPU is not in a halted state at startup

        # Initialize interrupt and flag registers
        self.int_flags = 0  # Interrupt flags
        self.ie_register = 0  # Interrupt enable flags

        # self.opcodes = self.get_opcodes()

        # self.cb_opcodes = self.get_cb_opcodes()

    def update_flags(self, z, n, h, c):
        """
        Update the CPU flags.
        Args:
            z: Zero flag (1 or 0, or None to leave unchanged).
            n: Subtract flag (1 or 0, or None to leave unchanged).
            h: Half-carry flag (1 or 0, or None to leave unchanged).
            c: Carry flag (1 or 0, or None to leave unchanged).
        """
        if z != -1:
            self.registers["F"] = (self.registers["F"] & ~(1 << 7)) | (z << 7)
        if n != -1:
            self.registers["F"] = (self.registers["F"] & ~(1 << 6)) | (n << 6)
        if h != -1:
            self.registers["F"] = (self.registers["F"] & ~(1 << 5)) | (h << 5)
        if c != -1:
            self.registers["F"] = (self.registers["F"] & ~(1 << 4)) | (c << 4)

    def get_flag(self, flag):
        """
        Retrieve the value of a specific flag from the F register.

        Args:
            flag (str): The flag to check ("Z", "N", "H", "C").

        Returns:
            int: The value of the flag (0 or 1).
        """
        flag_map = {"Z": 7, "N": 6, "H": 5, "C": 4}  # Flag positions in F register
        return (self.registers["F"] >> flag_map[flag]) & 1

    def get_HL(self):
        return (self.registers["H"] << 8) | self.registers["L"]

    def cpu_request_interrupt(self, interrupt_type):
        """
        Set the corresponding bit in the interrupt flags (IF register) to request an interrupt.

        Args:
            interrupt_type (int): The interrupt type (e.g., IT_TIMER, IT_VBLANK, etc.).
        """
        # IT_VBLANK = 1 << 0  # Bit 0
        # IT_LCD_STAT = 1 << 1  # Bit 1
        # IT_TIMER = 1 << 2  # Bit 2
        # IT_SERIAL = 1 << 3  # Bit 3
        # IT_JOYPAD = 1 << 4  # Bit 4
        self.int_flags |= interrupt_type

    def int_handle(self, address):
        self.push_stack(self.registers["PC"])
        self.registers["PC"] = address

    def int_check(self, address, interrupt_type):
        if (self.int_flags & interrupt_type) and (self.ie_register & interrupt_type):
            self.int_handle(address)
            self.int_flags &= ~interrupt_type
            self.halted = False
            self.int_master_enabled = False
            return True
        return False

    def cpu_handle_interrupts(self):
        IT_VBLANK = 1 << 0  # Bit 0
        IT_LCD_STAT = 1 << 1  # Bit 1
        IT_TIMER = 1 << 2  # Bit 2
        IT_SERIAL = 1 << 3  # Bit 3
        IT_JOYPAD = 1 << 4  # Bit 4
        if self.int_check(0x40, IT_VBLANK):
            pass
        elif self.int_check(0x48, IT_LCD_STAT):
            pass
        elif self.int_check(0x50, IT_TIMER):
            pass
        elif self.int_check(0x58, IT_SERIAL):
            pass
        elif self.int_check(0x60, IT_JOYPAD):
            pass

    def emu_tick(self, cycles):
        for _ in range(cycles):  # Simulate each cycle
            self.clock_cycles += 1
            self.timer.tick()
            # self.bus.ppu.ppu_tick()

    def step(self):
        """
        Fetch, decode, and execute one instruction.
        If the CPU is halted, skip instruction fetching and wait for an interrupt.
        """
        # if self.clock_cycles % 1_000_000 == 0:
        #     print(f"[cycle {int(self.clock_cycles / 1_000_000)}M]")
        if self.clock_cycles % 4194304 == 0:
            curr_time = time.perf_counter()
            print(
                f"[cycle {int(self.clock_cycles / 1_000_000)}M]",
                curr_time - self.pre_time,
            )
            self.pre_time = curr_time
        if self.halted:
            self.emu_tick(4)
            if self.int_flags:
                self.halted = False  # Exit HALT state
        else:
            # Fetch opcode and decode instruction
            pc = hex(self.registers["PC"])
            # if self.registers["A"] == 0x9E and self.get_HL() == 0x9000:
            #     print("Fetching")
            opcode = self.fetch_byte()
            instr = self.opcodes.get(opcode)
            logging.debug(
                f"PC: {pc}, SP: {hex(self.registers['SP'])}, "
                f"A: {hex(self.registers['A'])}, HL: {hex(self.get_HL())}, "
                f"F: {('Z' if (self.registers['F'] >> 7) & 1 else '-')}"
                f"{('N' if (self.registers['F'] >> 6) & 1 else '-')}"
                f"{('H' if (self.registers['F'] >> 5) & 1 else '-')}"
                f"{('C' if (self.registers['F'] >> 4) & 1 else '-')}"
                f", {instr['mnemonic']}"
            )
            # Debug output for each instruction
            if instr:
                # print(f"Executing {instr['mnemonic']} (Opcode: {hex(opcode)})")
                # print(
                #     f"PC: {hex(self.registers['PC'])}, SP: {hex(self.registers['SP'])}, A: {hex(self.registers['A'])}, HL: {self.get_HL()}"
                # )

                instr["handler"]()  # Execute the instruction
                # self.clock_cycles += instr["cycles"]
                self.emu_tick(instr["cycles"])
            else:
                # print(f"Unknown opcode: {hex(opcode)}")
                self.running = False  # Stop if unknown opcode

        if self.int_master_enabled:  # If IME (Interrupt Master Enable) is set
            self.cpu_handle_interrupts()
            self.enabling_ime = False
        if self.enabling_ime:
            self.int_master_enabled = True

        # Debug after execution
        # print(
        #     f"Post Execution - PC: {hex(self.registers['PC'])}, SP: {hex(self.registers['SP'])}, A: {hex(self.registers['A'])}"
        # )

    # def run(self):
    #     """Run the CPU until stopped."""
    #     while self.running:
    #         self.step()

    def fetch_byte(self):
        """Fetch the next byte from memory at PC."""
        # byte = self.memmory[self.registers["PC"]]
        byte = self.bus.read(self.registers["PC"])
        self.registers["PC"] += 1
        return byte

    def fetch_word(self):
        """Fetch the next 2 bytes (little-endian) as a 16-bit word."""
        low = self.fetch_byte()
        high = self.fetch_byte()
        return (high << 8) | low

    def pop_stack(self):
        """
        Pop a 16-bit value from the stack.
        """
        # Read the low and high bytes from memory
        low = self.bus.read(self.registers["SP"])
        high = self.bus.read(self.registers["SP"] + 1)

        # Increment the stack pointer
        self.registers["SP"] += 2

        # Combine high and low bytes into a 16-bit value
        value = (high << 8) | low

        # Debug output
        # print(f"POP Stack -> Value: {hex(value)}, SP: {hex(self.registers['SP'])}")

        return value

    def push_stack(self, value):
        """
        Push a 16-bit value onto the stack.
        """
        # Decrement the stack pointer
        self.registers["SP"] -= 2

        # Split the 16-bit value into high and low bytes
        high = (value >> 8) & 0xFF
        low = value & 0xFF

        # Write the high and low bytes to memory
        self.bus.write(self.registers["SP"], low)
        self.bus.write(self.registers["SP"] + 1, high)

        # Debug output
        # print(f"PUSH Stack -> Value: {hex(value)}, SP: {hex(self.registers['SP'])}")

    # Instruction Handlers
    def nop(self):
        """No Operation."""
        a = 3
        pass

    def ld_r16_d16(self, register_pair):
        low = self.fetch_byte()
        high = self.fetch_byte()
        value = (high << 8) | low
        # Check if the register pair is SP (stack pointer)
        if register_pair == "SP":
            # For SP, directly set the stack pointer (SP)
            self.registers["SP"] = value
        else:
            # Store the value in the specified register pair (e.g., BC, DE, HL)
            self.registers[register_pair[0]] = (value >> 8) & 0xFF  # Set the high byte
            self.registers[register_pair[1]] = value & 0xFF  # Set the low byte
        # print(f"LD {register_pair}, {hex(value)}")

    def ld_mr_r(self, addr_pair, src_reg):
        """
        Store the value of src_reg into the memory location pointed to by addr_pair.
        """
        high = addr_pair[0]  # High byte register (e.g., "B" in "BC")
        low = addr_pair[1]  # Low byte register (e.g., "C" in "BC")
        address = (self.registers[high] << 8) | self.registers[low]
        value = self.registers[src_reg]
        # if 0x8000 < address < 0x9FFF:
        # print("Address")
        # self.memmory[address] = value
        self.bus.write(address, value)
        # print(f"LD ({addr_pair}), {src_reg} -> Memory[{hex(address)}] = {hex(value)}")

    def inc_r16(self, reg_pair):
        """
        Increment the 16-bit value of a register pair by 1.
        """
        if reg_pair == "SP":
            # Increment the stack pointer (SP)
            self.registers["SP"] = (
                self.registers["SP"] + 1
            ) & 0xFFFF  # Ensure wrap-around at 16 bits

            # Debug output for transparency
            # print(f"INC SP -> {hex(self.registers['SP'])}")
        else:
            high = reg_pair[0]  # High byte register (e.g., "B" in "BC")
            low = reg_pair[1]  # Low byte register (e.g., "C" in "BC")

            # Compute the full 16-bit value
            value = (self.registers[high] << 8) | self.registers[low]

            # Increment the value
            value = (value + 1) & 0xFFFF  # Ensure wrap-around at 16 bits

            # Update high and low registers
            self.registers[high] = (value >> 8) & 0xFF  # High byte
            self.registers[low] = value & 0xFF  # Low byte

            # Debug output for transparency
            # print(f"INC {reg_pair} -> {hex(value)}")

    def inc_r8(self, reg):
        """
        Increment the value of an 8-bit register and update CPU flags.
        """
        # Get the current value of the register
        value = self.registers[reg]

        # Perform the increment
        result = (value + 1) & 0xFF  # Ensure 8-bit wrap-around

        # Update the register with the new value
        self.registers[reg] = result

        # Update flags
        zero = 1 if result == 0 else 0  # Set Z if the result is 0
        half_carry = (
            1 if (value & 0xF) + 1 > 0xF else 0
        )  # Check half-carry from bit 3 to 4
        self.update_flags(zero, 0, half_carry, -1)  # N is 0, C is unaffected

        # Debug output for transparency
        # print(f"INC {reg} -> {hex(result)}, Flags: Z={zero}, H={half_carry}")

    def dec_r8(self, reg):
        """
        Decrement the value of an 8-bit register and update CPU flags.
        """
        # Get the current value of the register
        value = self.registers[reg]

        # Perform the decrement
        result = (value - 1) & 0xFF  # Ensure 8-bit wrap-around

        # Update the register with the new value
        self.registers[reg] = result

        # Update flags
        zero = 1 if result == 0 else 0  # Set Z if the result is 0
        half_carry = 1 if (value & 0x0F) == 0 else 0  # Borrow from bit 4 to 3
        self.update_flags(zero, 1, half_carry, -1)  # N is 1, C is unaffected

        # Debug output for transparency
        # print(f"DEC {reg} -> {hex(result)}, Flags: Z={zero}, H={half_carry}")

    def ld_r8_d8(self, reg):
        """
        Load an 8-bit immediate value into the specified 8-bit register.
        """
        # Fetch the immediate value from memory
        value = self.fetch_byte()

        # Load the value into the specified register
        self.registers[reg] = value

        # Debug output for transparency
        # print(f"LD {reg}, {hex(value)}")

    def rlca(self):
        """
        Rotate the A register left through the Carry Flag.
        """
        # Get the value of A
        value = self.registers["A"]

        # Extract bit 7 (carry flag)
        carry = (value >> 7) & 1

        # Perform the rotation
        result = ((value << 1) | carry) & 0xFF  # Ensure 8-bit wrap-around

        # Store the result back into A
        self.registers["A"] = result

        # Update flags: Z = 0, N = 0, H = 0, C = bit 7
        self.update_flags(0, 0, 0, carry)

        # Debug output for transparency
        # print(f"RLCA -> A: {hex(result)}, C: {carry}")

    def ld_a16_sp(self):
        """
        Store the value of the Stack Pointer (SP) into memory at address a16.
        """
        # Fetch the 16-bit address from memory
        address = self.fetch_word()

        # Extract the lower and upper bytes of SP
        sp = self.registers["SP"]
        low_byte = sp & 0xFF
        high_byte = (sp >> 8) & 0xFF

        # Store the bytes into memory at the given address
        # self.memmory[address] = low_byte
        self.bus.write(address, low_byte)
        # self.memmory[address + 1] = high_byte
        self.bus.write(address + 1, high_byte)

        # Debug output for transparency
        # print(
        #     f"LD ({hex(address)}), SP -> Memory[{hex(address)}] = {hex(low_byte)}, Memory[{hex(address+1)}] = {hex(high_byte)}"
        # )

    def add_hl_r16(self, reg_pair):
        """
        Add the value of a 16-bit register pair to the HL register.
        """
        # Compute the value of the register pair
        if reg_pair == "SP":
            # Get the current SP value
            reg_value = self.registers["SP"]
        else:
            # Compute the value of the register pair
            high = reg_pair[0]  # High byte register (e.g., "B" in "BC")
            low = reg_pair[1]  # Low byte register (e.g., "C" in "BC")
            reg_value = (self.registers[high] << 8) | self.registers[low]

        # Compute the value of HL
        hl_value = (self.registers["H"] << 8) | self.registers["L"]

        # Perform the addition
        result = (hl_value + reg_value) & 0xFFFF  # Ensure 16-bit wrap-around

        # Update HL with the result
        self.registers["H"] = (result >> 8) & 0xFF  # High byte
        self.registers["L"] = result & 0xFF  # Low byte

        # Update flags
        half_carry = (
            1 if ((hl_value & 0xFFF) + (reg_value & 0xFFF)) > 0xFFF else 0
        )  # Half-carry from bit 11 to bit 12
        carry = 1 if (hl_value + reg_value) > 0xFFFF else 0  # Carry from bit 15
        self.update_flags(-1, 0, half_carry, carry)  # Z is unaffected, N is reset to 0

        # Debug output for transparency
        # print(
        #     f"ADD HL, {reg_pair} -> HL: {hex(result)}, H: {hex(self.registers['H'])}, L: {hex(self.registers['L'])}, Flags: H={half_carry}, C={carry}"
        # )

    def ld_r_mr(self, reg, addr_pair):
        """
        Load the value from memory at the address specified by a 16-bit register pair into an 8-bit register.
        """
        # Compute the memory address from the register pair
        high = addr_pair[0]  # High byte register (e.g., "B" in "BC")
        low = addr_pair[1]  # Low byte register (e.g., "C" in "BC")
        address = (self.registers[high] << 8) | self.registers[low]

        # Fetch the value from memory
        # value = self.memmory[address]
        value = self.bus.read(address)

        # Store the value into the destination register
        self.registers[reg] = value

        # Debug output for transparency
        # print(
        #     f"LD {reg}, ({addr_pair}) -> {reg} = {hex(value)} from Memory[{hex(address)}]"
        # )

    def dec_r16(self, reg_pair):
        """
        Decrement the value of a 16-bit register pair by 1.
        """
        if reg_pair == "SP":
            # Decrement SP directly
            self.registers["SP"] = (
                self.registers["SP"] - 1
            ) & 0xFFFF  # Ensure 16-bit wrap-around
            # print(f"DEC SP -> SP: {hex(self.registers['SP'])}")
        else:
            # Compute the full 16-bit value of the register pair
            high = reg_pair[0]  # High byte register (e.g., "B" in "BC")
            low = reg_pair[1]  # Low byte register (e.g., "C" in "BC")
            value = (self.registers[high] << 8) | self.registers[low]

            # Perform the decrement
            value = (value - 1) & 0xFFFF  # Ensure 16-bit wrap-around

            # Update the high and low registers
            self.registers[high] = (value >> 8) & 0xFF  # High byte
            self.registers[low] = value & 0xFF  # Low byte

            # Debug output for transparency
            # print(
            #     f"DEC {reg_pair} -> {hex(value)}, High: {hex(self.registers[high])}, Low: {hex(self.registers[low])}"
            # )

    def rrca(self):
        """
        Rotate the A register right through the Carry Flag.
        """
        # Get the value of A
        value = self.registers["A"]

        # Extract bit 0 (carry flag)
        carry = value & 1

        # Perform the rotation
        result = ((carry << 7) | (value >> 1)) & 0xFF  # Ensure 8-bit wrap-around

        # Store the result back into A
        self.registers["A"] = result

        # Update flags: Z = 0, N = 0, H = 0, C = bit 0
        self.update_flags(0, 0, 0, carry)

        # Debug output for transparency
        # print(f"RRCA -> A: {hex(result)}, C: {carry}")

    def stop(self):
        """
        Halt the CPU execution (STOP instruction).
        """
        self.running = False  # Stop the execution of the CPU
        # print("STOP instruction executed. CPU halted.")

    def rla(self):
        """
        Rotate the A register left through the Carry Flag.
        """
        # Get the value of A
        value = self.registers["A"]

        # Extract the carry flag
        carry_in = (self.registers["F"] >> 4) & 1  # Carry flag (bit 4 of F)

        # Extract bit 7 (to set as the new carry flag)
        carry_out = (value >> 7) & 1

        # Perform the rotation
        result = ((value << 1) | carry_in) & 0xFF  # Ensure 8-bit wrap-around

        # Store the result back into A
        self.registers["A"] = result

        # Update flags: Z = 0, N = 0, H = 0, C = bit 7
        self.update_flags(0, 0, 0, carry_out)

        # Debug output for transparency
        # print(f"RLA -> A: {hex(result)}, C: {carry_out}")

    def jr_r8(self):
        """
        Perform a relative jump by modifying the PC based on a signed 8-bit offset.
        """
        # Fetch the signed 8-bit offset
        offset = self.fetch_byte()
        signed_offset = offset if offset < 0x80 else offset - 0x100  # Convert to signed

        # Calculate the new PC
        current_pc = self.registers["PC"]
        new_pc = (current_pc + signed_offset) & 0xFFFF  # Ensure 16-bit wrap-around

        # Update the program counter
        self.registers["PC"] = new_pc

        # Debug output for transparency
        # print(f"JR {signed_offset} -> PC: {hex(new_pc)}")

    def rra(self):
        """
        Rotate the A register right through the Carry Flag.
        """
        # Get the value of A
        value = self.registers["A"]

        # Extract the carry flag
        carry_in = (self.registers["F"] >> 4) & 1  # Carry flag (bit 4 of F)

        # Extract bit 0 (to set as the new carry flag)
        carry_out = value & 1

        # Perform the rotation
        result = ((carry_in << 7) | (value >> 1)) & 0xFF  # Ensure 8-bit wrap-around

        # Store the result back into A
        self.registers["A"] = result

        # Update flags: Z = 0, N = 0, H = 0, C = bit 0
        self.update_flags(0, 0, 0, carry_out)

        # Debug output for transparency
        # print(f"RRA -> A: {hex(result)}, C: {carry_out}")

    def jr_cond(self, condition):
        """
        Perform a conditional relative jump if the condition is true.
        """
        # Fetch the signed 8-bit offset
        offset = self.fetch_byte()
        signed_offset = offset if offset < 0x80 else offset - 0x100  # Convert to signed

        if condition:  # Check if the condition is met
            current_pc = self.registers["PC"]
            new_pc = (current_pc + signed_offset) & 0xFFFF  # Ensure 16-bit wrap-around
            self.registers["PC"] = new_pc
            # self.clock_cycles += 4
            self.emu_tick(4)
            # print(f"JR {signed_offset} -> PC: {hex(new_pc)} (Condition True)")
        # else:
        # print(f"JR {signed_offset} -> PC unchanged (Condition False)")

    def ldi_hl_a(self):
        """
        Store the value of the A register at the memory address pointed to by HL,
        then increment HL.
        """
        # Calculate the memory address from HL
        address = (self.registers["H"] << 8) | self.registers["L"]

        # Store the value of A at the memory address
        # self.memmory[address] = self.registers["A"]
        self.bus.write(address, self.registers["A"])

        # Increment HL
        hl_value = (address + 1) & 0xFFFF  # Ensure 16-bit wrap-around
        self.registers["H"] = (hl_value >> 8) & 0xFF  # High byte
        self.registers["L"] = hl_value & 0xFF  # Low byte

        # Debug output for transparency
        # print(
        #     f"LDI (HL), A -> Memory[{hex(address)}] = {hex(self.registers['A'])}, HL = {hex(hl_value)}"
        # )

    def daa(self):
        """
        Decimal Adjust Accumulator (DAA).
        Adjusts the A register to ensure the result is a valid BCD value.
        """
        a = self.registers["A"]
        carry = 0

        if not self.get_flag("N"):  # If the last operation was addition
            if self.get_flag("H") or (a & 0x0F) > 9:
                a += 0x06
            if self.get_flag("C") or a > 0x9F:
                a += 0x60
                carry = 1
        else:  # If the last operation was subtraction
            if self.get_flag("H"):
                a = (a - 0x06) & 0xFF
            if self.get_flag("C"):
                a = (a - 0x60) & 0xFF
                carry = 1

        # Ensure the result is 8 bits
        a &= 0xFF

        # Update the A register
        self.registers["A"] = a

        # Update flags
        self.update_flags(a == 0, self.get_flag("N"), 0, carry)

        # Debug output
        # print(f"DAA -> A: {hex(a)}, Flags: Z={a == 0}, C={carry}")

    def ldi_a_hl(self):
        """
        Load the value from the memory address pointed to by HL into A,
        then increment HL.
        """
        # Calculate the memory address from HL
        address = (self.registers["H"] << 8) | self.registers["L"]

        # Load the value into A
        # self.registers["A"] = self.memmory[address]
        self.registers["A"] = self.bus.read(address)

        # Increment HL
        hl_value = (address + 1) & 0xFFFF  # Ensure 16-bit wrap-around
        self.registers["H"] = (hl_value >> 8) & 0xFF  # High byte
        self.registers["L"] = hl_value & 0xFF  # Low byte

        # Debug output for transparency
        # print(f"LDI A, (HL) -> A = {hex(self.registers['A'])}, HL = {hex(hl_value)}")

    def ldd_a_hl(self):
        """
        Load the value from the memory address pointed to by HL into A,
        then decrement HL.
        """
        # Calculate the memory address from HL
        address = (self.registers["H"] << 8) | self.registers["L"]

        # Load the value into A
        # self.registers["A"] = self.memmory[address]
        self.registers["A"] = self.bus.read(address)

        # Decrement HL
        hl_value = (address - 1) & 0xFFFF  # Ensure 16-bit wrap-around
        self.registers["H"] = (hl_value >> 8) & 0xFF  # High byte
        self.registers["L"] = hl_value & 0xFF  # Low byte

        # Debug output for transparency
        # print(f"LDD A, (HL) -> A = {hex(self.registers['A'])}, HL = {hex(hl_value)}")

    def cpl(self):
        """
        Complement the bits in the A register.
        """
        # Perform the complement operation
        self.registers["A"] = (
            ~self.registers["A"] & 0xFF
        )  # Flip all bits and ensure 8-bit result

        # Update flags: Z is unchanged, N = 1, H = 1, C is unchanged
        self.update_flags(-1, 1, 1, -1)

        # Debug output for transparency
        # print(f"CPL -> A: {hex(self.registers['A'])}, Flags: N=1, H=1")

    def ldd_hl_a(self):
        """
        Store the value of the A register at the memory address pointed to by HL,
        then decrement HL.
        """
        # Calculate the memory address from HL
        address = (self.registers["H"] << 8) | self.registers["L"]

        # Store the value of A at the memory address
        # self.memmory[address] = self.registers["A"]
        self.bus.write(address, self.registers["A"])

        # Decrement HL
        hl_value = (address - 1) & 0xFFFF  # Ensure 16-bit wrap-around
        self.registers["H"] = (hl_value >> 8) & 0xFF  # High byte
        self.registers["L"] = hl_value & 0xFF  # Low byte

        # Debug output for transparency
        # print(
        #     f"LDD (HL), A -> Memory[{hex(address)}] = {hex(self.registers['A'])}, HL = {hex(hl_value)}"
        # )

    def inc_mr_hl(self):
        """
        Increment the value at the memory address pointed to by HL.
        """
        # Calculate the memory address from HL
        address = (self.registers["H"] << 8) | self.registers["L"]

        # Fetch the value from memory
        # value = self.memmory[address]
        value = self.bus.read(address)

        # Increment the value
        result = (value + 1) & 0xFF  # Ensure 8-bit wrap-around

        # Update the value in memory
        # self.memmory[address] = result
        self.bus.write(address, result)

        # Update flags
        half_carry = (value & 0xF) + 1 > 0xF  # Half-carry from bit 3 to bit 4
        self.update_flags(result == 0, 0, half_carry, -1)  # Z, N, H, C

        # Debug output for transparency
        # print(
        #     f"INC (HL) -> Memory[{hex(address)}] = {hex(result)}, Flags: Z={result == 0}, H={half_carry}"
        # )

    def dec_mr_hl(self):
        """
        Decrement the value at the memory address pointed to by HL.
        """
        # Calculate the memory address from HL
        address = (self.registers["H"] << 8) | self.registers["L"]

        # Fetch the value from memory
        value = self.bus.read(address)

        # Decrement the value
        result = (value - 1) & 0xFF  # Ensure 8-bit wrap-around

        # Update the value in memory
        self.bus.write(address, result)

        # Update flags
        half_carry = (value & 0xF) == 0  # Borrow from bit 4
        self.update_flags(result == 0, 1, half_carry, -1)  # Z, N, H, C

        # Debug output for transparency
        # print(
        #     f"DEC (HL) -> Memory[{hex(address)}] = {hex(result)}, Flags: Z={result == 0}, H={half_carry}"
        # )

    def ld_hl_d8(self):
        """
        Store an 8-bit immediate value into the memory address pointed to by HL.
        """
        # Fetch the immediate value
        value = self.fetch_byte()

        # Calculate the memory address from HL
        address = (self.registers["H"] << 8) | self.registers["L"]

        # Store the value in memory
        self.bus.write(address, value)

        # Debug output for transparency
        # print(f"LD (HL), d8 -> Memory[{hex(address)}] = {hex(value)}")

    def scf(self):
        """
        Set the Carry Flag (C) to 1.
        """
        # Set the Carry Flag
        carry = 1

        # Reset N and H flags, leave Z unchanged
        self.update_flags(-1, 0, 0, carry)

        # Debug output for transparency
        # print(f"SCF -> Flags: Z={self.get_flag('Z')}, N=0, H=0, C=1")

    def ccf(self):
        """
        Complement the Carry Flag (C).
        """
        # Get the current Carry Flag and toggle it
        current_carry = self.get_flag("C")
        new_carry = 0 if current_carry else 1

        # Reset N and H flags, leave Z unchanged
        self.update_flags(-1, 0, 0, new_carry)

        # Debug output for transparency
        # print(f"CCF -> Flags: Z={self.get_flag('Z')}, N=0, H=0, C={new_carry}")

    def ld_r8_r8(self, dest, src):
        """
        Load the value from the source 8-bit register into the destination 8-bit register.
        """
        # Copy the value from the source register to the destination register
        self.registers[dest] = self.registers[src]

        # Debug output for transparency
        # print(f"LD {dest}, {src} -> {dest} = {hex(self.registers[dest])}")

    def ld_r8_mr(self, dest, address_reg):
        """
        Load the value from the memory address pointed to by HL
        into the specified 8-bit destination register.
        """
        # Calculate the memory address from HL
        address = (self.registers["H"] << 8) | self.registers["L"]

        # Fetch the value from memory
        value = self.bus.read(address)

        # Store the value in the destination register
        self.registers[dest] = value

        # Debug output for transparency
        # print(
        #     f"LD {dest}, ({address_reg}) -> {dest} = {hex(value)}, Memory[{hex(address)}] = {hex(value)}"
        # )

    def halt(self):
        """
        Execute the HALT instruction, pausing CPU execution until an interrupt occurs.
        """
        if not self.int_master_enabled:  # If interrupts are disabled
            # Enter pseudo-halted state; resume on any interrupt
            # print("HALT (IME=0): CPU in pseudo-halted state, resumes on any interrupt.")
            self.halted = True
        else:  # If interrupts are enabled
            # Fully halt the CPU until an interrupt is serviced
            # print("HALT (IME=1): CPU halted until interrupt is serviced.")
            self.halted = True

    def add_a_r8(self, src):
        """
        Add the value of the specified 8-bit register to the accumulator (A).
        """
        # Get the value from the source register
        value = self.registers[src]

        # Perform the addition
        result = self.registers["A"] + value

        # Update flags
        self.update_flags(
            z=(result & 0xFF) == 0,  # Zero flag: result is zero
            n=0,  # Subtract flag: always reset for addition
            h=((self.registers["A"] & 0xF) + (value & 0xF)) > 0xF,  # Half-carry
            c=result > 0xFF,  # Carry flag: result exceeds 8 bits
        )

        # Store the result in A, masked to 8 bits
        self.registers["A"] = result & 0xFF

        # Debug output
        # print(f"ADD A, {src} -> A = {hex(self.registers['A'])}")

    def add_a_mr(self, address_reg):
        """
        Add the value from the memory location pointed to by HL to the accumulator (A).
        """
        # Calculate the memory address from HL
        address = (self.registers["H"] << 8) | self.registers["L"]

        # Fetch the value from memory
        value = self.bus.read(address)

        # Perform the addition
        result = self.registers["A"] + value

        # Update flags
        self.update_flags(
            z=(result & 0xFF) == 0,  # Zero flag: result is zero
            n=0,  # Subtract flag: always reset for addition
            h=((self.registers["A"] & 0xF) + (value & 0xF)) > 0xF,  # Half-carry
            c=result > 0xFF,  # Carry flag: result exceeds 8 bits
        )

        # Store the result in A, masked to 8 bits
        self.registers["A"] = result & 0xFF

        # Debug output
        # print(
        #     f"ADD A, ({address_reg}) -> A = {hex(self.registers['A'])}, Memory[{hex(address)}] = {hex(value)}"
        # )

    def adc_a_r8(self, src):
        """
        Add the value from the specified 8-bit register and the Carry Flag (C)
        to the accumulator (A).
        """
        # Get the value from the source register
        value = self.registers[src]

        # Get the current Carry Flag
        carry = self.get_flag("C")

        # Perform the addition
        result = self.registers["A"] + value + carry

        # Update flags
        self.update_flags(
            z=(result & 0xFF) == 0,  # Zero flag: result is zero
            n=0,  # Subtract flag: always reset for addition
            h=((self.registers["A"] & 0xF) + (value & 0xF) + carry) > 0xF,  # Half-carry
            c=result > 0xFF,  # Carry flag: result exceeds 8 bits
        )

        # Store the result in A, masked to 8 bits
        self.registers["A"] = result & 0xFF

        # Debug output
        # print(f"ADC A, {src} -> A = {hex(self.registers['A'])}")

    def adc_a_mr(self, address_reg):
        """
        Add the value from the memory location pointed to by HL and the Carry Flag (C)
        to the accumulator (A).
        """
        # Calculate the memory address from HL
        address = (self.registers["H"] << 8) | self.registers["L"]

        # Fetch the value from memory
        value = self.bus.read(address)

        # Get the current Carry Flag
        carry = self.get_flag("C")

        # Perform the addition
        result = self.registers["A"] + value + carry

        # Update flags
        self.update_flags(
            z=(result & 0xFF) == 0,  # Zero flag: result is zero
            n=0,  # Subtract flag: always reset for addition
            h=((self.registers["A"] & 0xF) + (value & 0xF) + carry) > 0xF,  # Half-carry
            c=result > 0xFF,  # Carry flag: result exceeds 8 bits
        )

        # Store the result in A, masked to 8 bits
        self.registers["A"] = result & 0xFF

        # Debug output
        # print(
        #     f"ADC A, ({address_reg}) -> A = {hex(self.registers['A'])}, Memory[{hex(address)}] = {hex(value)}"
        # )

    def sub_a_r8(self, src):
        """
        Subtract the value of the specified register from A.
        """
        value = self.registers[src]
        result = self.registers["A"] - value

        # Update flags
        self.update_flags(
            z=(result & 0xFF) == 0,  # Zero flag: result is zero
            n=1,  # Subtract flag: always set for subtraction
            h=(self.registers["A"] & 0xF) < (value & 0xF),  # Half-borrow
            c=result < 0,  # Carry flag: borrow occurred
        )

        # Store the result in A, masked to 8 bits
        self.registers["A"] = result & 0xFF

        # Debug output
        # print(f"SUB A, {src} -> A = {hex(self.registers['A'])}")

    def sbc_a_r8(self, src):
        """
        Subtract the value of the specified register and the Carry Flag (C) from A.
        """
        value = self.registers[src]
        carry = self.get_flag("C")
        result = self.registers["A"] - value - carry

        # Update flags
        self.update_flags(
            z=(result & 0xFF) == 0,  # Zero flag: result is zero
            n=1,  # Subtract flag: always set for subtraction
            h=(self.registers["A"] & 0xF) < ((value & 0xF) + carry),  # Half-borrow
            c=result < 0,  # Carry flag: borrow occurred
        )

        # Store the result in A, masked to 8 bits
        self.registers["A"] = result & 0xFF

        # Debug output
        # print(f"SBC A, {src} -> A = {hex(self.registers['A'])}")

    def sub_a_mr(self, address_reg):
        """
        Subtract the value from the memory location pointed to by HL
        from the accumulator (A).
        """
        # Calculate the memory address from HL
        address = (self.registers["H"] << 8) | self.registers["L"]

        # Fetch the value from memory
        value = self.bus.read(address)

        # Perform the subtraction
        result = self.registers["A"] - value

        # Update flags
        self.update_flags(
            z=(result & 0xFF) == 0,  # Zero flag: result is zero
            n=1,  # Subtract flag: always set for subtraction
            h=(self.registers["A"] & 0xF) < (value & 0xF),  # Half-borrow
            c=result < 0,  # Carry flag: borrow occurred
        )

        # Store the result in A, masked to 8 bits
        self.registers["A"] = result & 0xFF

        # Debug output
        # print(
        #     f"SUB A, ({address_reg}) -> A = {hex(self.registers['A'])}, Memory[{hex(address)}] = {hex(value)}"
        # )

    def sbc_a_mr(self, address_reg):
        """
        Subtract the value from the memory location pointed to by HL and the Carry Flag (C)
        from the accumulator (A).
        """
        # Calculate the memory address from HL
        address = (self.registers["H"] << 8) | self.registers["L"]

        # Fetch the value from memory
        value = self.bus.read(address)

        # Get the current Carry Flag
        carry = self.get_flag("C")

        # Perform the subtraction
        result = self.registers["A"] - value - carry

        # Update flags
        self.update_flags(
            z=(result & 0xFF) == 0,  # Zero flag: result is zero
            n=1,  # Subtract flag: always set for subtraction
            h=(self.registers["A"] & 0xF) < ((value & 0xF) + carry),  # Half-borrow
            c=result < 0,  # Carry flag: borrow occurred
        )

        # Store the result in A, masked to 8 bits
        self.registers["A"] = result & 0xFF

        # Debug output
        # print(
        #     f"SBC A, ({address_reg}) -> A = {hex(self.registers['A'])}, Memory[{hex(address)}] = {hex(value)}"
        # )

    def and_a_r8(self, src):
        """
        Perform a logical AND between A and the specified 8-bit register.
        """
        # Perform AND operation
        result = self.registers["A"] & self.registers[src]

        # Update flags
        self.update_flags(
            z=(result == 0),  # Zero flag: result is zero
            n=0,  # Subtract flag: always reset
            h=1,  # Half-carry flag: always set for AND
            c=0,  # Carry flag: always reset
        )

        # Store the result in A
        self.registers["A"] = result

        # Debug output
        # print(f"AND A, {src} -> A = {hex(self.registers['A'])}")

    def xor_a_r8(self, src):
        """
        Perform a logical XOR between A and the specified 8-bit register.
        """
        # Perform XOR operation
        result = self.registers["A"] ^ self.registers[src]

        # Update flags
        self.update_flags(
            z=(result == 0),  # Zero flag: result is zero
            n=0,  # Subtract flag: always reset
            h=0,  # Half-carry flag: always reset
            c=0,  # Carry flag: always reset
        )

        # Store the result in A
        self.registers["A"] = result

        # Debug output
        # print(f"XOR A, {src} -> A = {hex(self.registers['A'])}")

    def and_a_mr(self, address_reg):
        """
        Perform a logical AND between A and the value in the memory location
        pointed to by HL.
        """
        # Calculate the memory address from HL
        address = (self.registers["H"] << 8) | self.registers["L"]

        # Fetch the value from memory
        value = self.bus.read(address)

        # Perform the AND operation
        result = self.registers["A"] & value

        # Update flags
        self.update_flags(
            z=(result == 0),  # Zero flag: result is zero
            n=0,  # Subtract flag: always reset
            h=1,  # Half-carry flag: always set for AND
            c=0,  # Carry flag: always reset
        )

        # Store the result in A
        self.registers["A"] = result

        # Debug output
        # print(
        #     f"AND A, ({address_reg}) -> A = {hex(self.registers['A'])}, Memory[{hex(address)}] = {hex(value)}"
        # )

    def xor_a_mr(self, address_reg):
        """
        Perform a logical XOR between A and the value in the memory location
        pointed to by HL.
        """
        # Calculate the memory address from HL
        address = (self.registers["H"] << 8) | self.registers["L"]

        # Fetch the value from memory
        value = self.bus.read(address)

        # Perform the XOR operation
        result = self.registers["A"] ^ value

        # Update flags
        self.update_flags(
            z=(result == 0),  # Zero flag: result is zero
            n=0,  # Subtract flag: always reset
            h=0,  # Half-carry flag: always reset
            c=0,  # Carry flag: always reset
        )

        # Store the result in A
        self.registers["A"] = result

        # Debug output
        # print(
        #     f"XOR A, ({address_reg}) -> A = {hex(self.registers['A'])}, Memory[{hex(address)}] = {hex(value)}"
        # )

    def or_a_r8(self, src):
        """
        Perform a logical OR between A and the specified 8-bit register.
        """
        # Perform OR operation
        result = self.registers["A"] | self.registers[src]

        # Update flags
        self.update_flags(
            z=(result == 0),  # Zero flag: result is zero
            n=0,  # Subtract flag: always reset
            h=0,  # Half-carry flag: always reset
            c=0,  # Carry flag: always reset
        )

        # Store the result in A
        self.registers["A"] = result

        # Debug output
        # print(f"OR A, {src} -> A = {hex(self.registers['A'])}")

    def cp_a_r8(self, src):
        """
        Compare the value of A with the specified 8-bit register by subtraction.
        Does not store the result but updates the flags.
        """
        # Perform comparison (subtraction without storing result)
        value = self.registers[src]
        result = self.registers["A"] - value

        # Update flags
        self.update_flags(
            z=(result & 0xFF) == 0,  # Zero flag: result is zero
            n=1,  # Subtract flag: always set
            h=(self.registers["A"] & 0xF) < (value & 0xF),  # Half-borrow
            c=result < 0,  # Carry flag: borrow occurred
        )

        # Debug output
        # print(
        #     f"CP A, {src} -> A = {hex(self.registers['A'])}, Compared with {hex(value)}"
        # )

    def or_a_mr(self, address_reg):
        """
        Perform a logical OR between A and the value in the memory location
        pointed to by HL.
        """
        # Calculate the memory address from HL
        address = (self.registers["H"] << 8) | self.registers["L"]

        # Fetch the value from memory
        value = self.bus.read(address)

        # Perform the OR operation
        result = self.registers["A"] | value

        # Update flags
        self.update_flags(
            z=(result == 0),  # Zero flag: result is zero
            n=0,  # Subtract flag: always reset
            h=0,  # Half-carry flag: always reset
            c=0,  # Carry flag: always reset
        )

        # Store the result in A
        self.registers["A"] = result

        # Debug output
        # print(
        #     f"OR A, ({address_reg}) -> A = {hex(self.registers['A'])}, Memory[{hex(address)}] = {hex(value)}"
        # )

    def cp_a_mr(self, address_reg):
        """
        Compare the value of A with the value in the memory location
        pointed to by HL by performing subtraction. Update flags but
        do not store the result.
        """
        # Calculate the memory address from HL
        address = (self.registers["H"] << 8) | self.registers["L"]

        # Fetch the value from memory
        value = self.bus.read(address)

        # Perform the comparison (subtraction without storing the result)
        result = self.registers["A"] - value

        # Update flags
        self.update_flags(
            z=(result & 0xFF) == 0,  # Zero flag: A equals value
            n=1,  # Subtract flag: always set
            h=(self.registers["A"] & 0xF) < (value & 0xF),  # Half-borrow
            c=result < 0,  # Carry flag: borrow occurred
        )

        # Debug output
        # print(
        #     f"CP A, ({address_reg}) -> A = {hex(self.registers['A'])}, Memory[{hex(address)}] = {hex(value)}"
        # )

    def ret_cond(self, condition):
        """
        Return from subroutine if the condition is met.
        """
        if condition:
            self.registers["PC"] = self.pop_stack()
            # self.clock_cycles += 12  # Extra cycles for the return
            self.emu_tick(12)

    def pop_r16(self, dest):
        """
        Pop two bytes from the stack into a 16-bit register pair.
        """
        # low = self.pop_stack()
        # high = self.pop_stack()
        # self.registers[dest[0]] = high
        # self.registers[dest[1]] = low
        value = self.pop_stack()
        self.registers[dest[0]] = (value >> 8) & 0xFF
        # self.registers[dest[1]] = value & 0xFF
        if dest == "AF":
            # Only lower 4 bits of 'F' are valid
            self.registers[dest[1]] = value & 0xF0  # Ensure upper 4 bits are 0
        else:
            self.registers[dest[1]] = value & 0xFF  # Low byte to 'F' (if not 'AF')

    def jp_cond(self, condition):
        """
        Jump to a 16-bit address if the condition is met.
        """
        address = self.fetch_word()
        if condition:
            self.registers["PC"] = address
            # self.clock_cycles += 4  # Extra cycles for the jump
            self.emu_tick(4)

    def call_cond(self, condition):
        """
        Call a subroutine at a 16-bit address if the condition is met.
        """
        address = self.fetch_word()
        if condition:
            self.push_stack(self.registers["PC"])
            self.registers["PC"] = address
            # self.clock_cycles += 12  # Extra cycles for the call
            self.emu_tick(12)

    def rst(self, target):
        """
        Push the current PC onto the stack and jump to the fixed address.
        """
        self.push_stack(self.registers["PC"])
        self.registers["PC"] = target

    def jp_a16(self):
        """
        Perform an unconditional jump to the 16-bit absolute address specified by a16.
        """
        # Fetch the 16-bit address from memory
        address = self.fetch_word()

        # Set the program counter to the fetched address
        self.registers["PC"] = address

        # Debug output
        # print(f"JP a16 -> Jumping to address: {hex(address)}")

    def push_r16(self, reg_pair):
        """
        Push the 16-bit value of the specified register pair onto the stack.
        """
        # Combine the high and low registers into a 16-bit value
        value = (self.registers[reg_pair[0]] << 8) | self.registers[reg_pair[1]]

        # Push the value onto the stack
        self.push_stack(value)

        # Debug output
        # print(
        #     f"PUSH {reg_pair} -> Value: {hex(value)}, SP: {hex(self.registers['SP'])}"
        # )

    def add_a_d8(self):
        """
        Add an 8-bit immediate value (d8) to the accumulator (A).
        """
        # Fetch the immediate 8-bit value
        value = self.fetch_byte()

        # Perform the addition
        result = self.registers["A"] + value

        # Update flags
        self.update_flags(
            z=(result & 0xFF) == 0,  # Zero flag: result is zero
            n=0,  # Subtract flag: always reset
            h=((self.registers["A"] & 0xF) + (value & 0xF)) > 0xF,  # Half-carry
            c=result > 0xFF,  # Carry flag: result exceeds 8 bits
        )

        # Store the result in A, masked to 8 bits
        self.registers["A"] = result & 0xFF

        # Debug output
        # print(f"ADD A, {hex(value)} -> A = {hex(self.registers['A'])}")

    def ret(self):
        """
        Unconditionally return from a subroutine.
        """
        # Pop the return address from the stack
        address = self.pop_stack()

        # Update the program counter
        self.registers["PC"] = address

        # Debug output
        # print(f"RET -> Returning to address: {hex(address)}")

    def prefix_cb(self):
        """
        Execute the CB-prefixed instruction set.
        """
        # Fetch the CB-prefixed opcode
        cb_opcode = self.fetch_byte()

        # Look up the instruction in the CB opcode table
        instr = self.cb_opcodes.get(cb_opcode)

        if instr:
            # Debug output
            # print(f"Executing {instr['mnemonic']} (CB Opcode: {hex(cb_opcode)})")

            # Execute the instruction
            instr["handler"]()

            # Add its cycle count to the clock
            # self.clock_cycles += instr["cycles"]
            self.emu_tick(instr["cycles"])
        else:
            # Raise an error for unknown CB-prefixed opcodes
            raise ValueError(f"Unknown CB-prefixed opcode: {hex(cb_opcode)}")

    def call_a16(self):
        """
        Unconditionally call a subroutine at a 16-bit absolute address (a16).
        """
        # Fetch the target address from the next two bytes in memory
        address = self.fetch_word()

        # Push the current PC onto the stack
        self.push_stack(self.registers["PC"])

        # Update the program counter to the target address
        self.registers["PC"] = address

        # Debug output
        # print(f"CALL a16 -> Calling subroutine at address: {hex(address)}")

    def adc_a_d8(self):
        """
        Add an 8-bit immediate value (d8) and the carry flag to the accumulator (A).
        """
        # Fetch the immediate 8-bit value
        value = self.fetch_byte()

        # Get the current carry flag
        carry = self.get_flag("C")

        # Perform the addition
        result = self.registers["A"] + value + carry

        # Update flags
        self.update_flags(
            z=(result & 0xFF) == 0,  # Zero flag: result is zero
            n=0,  # Subtract flag: always reset
            h=((self.registers["A"] & 0xF) + (value & 0xF) + carry) > 0xF,  # Half-carry
            c=result > 0xFF,  # Carry flag: result exceeds 8 bits
        )

        # Store the result in A, masked to 8 bits
        self.registers["A"] = result & 0xFF

        # Debug output
        # print(f"ADC A, {hex(value)} -> A = {hex(self.registers['A'])}")

    def sub_a_d8(self):
        """
        Subtract an 8-bit immediate value (d8) from the accumulator (A).
        """
        # Fetch the immediate 8-bit value
        value = self.fetch_byte()

        # Perform the subtraction
        result = self.registers["A"] - value

        # Update flags
        self.update_flags(
            z=(result & 0xFF) == 0,  # Zero flag: result is zero
            n=1,  # Subtract flag: always set
            h=(self.registers["A"] & 0xF) < (value & 0xF),  # Half-borrow
            c=result < 0,  # Carry flag: borrow occurred
        )

        # Store the result in A, masked to 8 bits
        self.registers["A"] = result & 0xFF

        # Debug output
        # print(f"SUB A, {hex(value)} -> A = {hex(self.registers['A'])}")

    def reti(self):
        """
        Return from an interrupt service routine and enable interrupts.
        """
        # Pop the return address from the stack
        self.registers["PC"] = self.pop_stack()

        # Enable interrupts
        self.int_master_enabled = True

        # Debug output
        # print(
        #     f"RETI -> Returning to address: {hex(self.registers['PC'])}, Interrupts enabled"
        # )

    def sbc_a_d8(self):
        """
        Subtract an 8-bit immediate value (d8) and the carry flag from the accumulator (A).
        """
        # Fetch the immediate 8-bit value
        value = self.fetch_byte()

        # Get the current carry flag
        carry = self.get_flag("C")

        # Perform the subtraction
        result = self.registers["A"] - value - carry

        # Update flags
        self.update_flags(
            z=(result & 0xFF) == 0,  # Zero flag: result is zero
            n=1,  # Subtract flag: always set
            h=(self.registers["A"] & 0xF) < ((value & 0xF) + carry),  # Half-borrow
            c=result < 0,  # Carry flag: borrow occurred
        )

        # Store the result in A, masked to 8 bits
        self.registers["A"] = result & 0xFF

        # Debug output
        # print(f"SBC A, {hex(value)} -> A = {hex(self.registers['A'])}")

    def ldh_a8_a(self):
        """
        Load the value of A into the memory address (0xFF00 + a8).
        """
        address = 0xFF00 + self.fetch_byte()
        self.bus.write(address, self.registers["A"])
        # print(
        #     f"LDH (a8), A -> A = {hex(self.registers['A'])}, Address = {hex(address)}"
        # )

    def jp_hl(self):
        """
        Jump to the address stored in the HL register pair.
        """
        address = (self.registers["H"] << 8) | self.registers["L"]
        self.registers["PC"] = address
        # print(f"JP (HL) -> Jumping to address {hex(address)}")

    def add_sp_r8(self):
        """
        Add a signed 8-bit value (r8) to the stack pointer (SP).
        """
        offset = self.fetch_byte()
        if offset & 0x80:  # Handle negative offsets
            offset = offset - 0x100
        old_sp = self.registers["SP"]
        self.registers["SP"] = (self.registers["SP"] + offset) & 0xFFFF

        # Update flags
        self.update_flags(
            z=0,  # Zero flag: always reset
            n=0,  # Subtract flag: always reset
            h=(old_sp & 0xF) + (offset & 0xF) > 0xF,  # Half-carry
            c=(old_sp & 0xFF) + (offset & 0xFF) > 0xFF,  # Carry
        )
        # print(
        #     f"ADD SP, r8 -> Old SP: {hex(old_sp)}, New SP: {hex(self.registers['SP'])}, Offset: {offset}"
        # )

    def ld_c_a(self):
        """
        Store the value of the accumulator (A) into the memory address (0xFF00 + C).
        """
        # Calculate the target address
        address = 0xFF00 + self.registers["C"]

        # Store the value of A into the memory address
        self.bus.write(address, self.registers["A"])

        # Debug output
        # print(f"LD (C), A -> A = {hex(self.registers['A'])}, Address = {hex(address)}")

    def and_a_d8(self):
        """
        Perform a bitwise AND operation between the accumulator (A) and an 8-bit immediate value (d8).
        """
        # Fetch the immediate 8-bit value
        value = self.fetch_byte()

        # Perform the AND operation
        result = self.registers["A"] & value

        # Update the flags
        self.update_flags(
            z=(result == 0),  # Zero flag: result is zero
            n=0,  # Subtract flag: always reset
            h=1,  # Half-carry flag: always set
            c=0,  # Carry flag: always reset
        )

        # Store the result in A
        self.registers["A"] = result

        # Debug output
        # print(f"AND A, {hex(value)} -> A = {hex(self.registers['A'])}")

    def ld_a16_a(self):
        """
        Store the value of the accumulator (A) into the memory address specified by a 16-bit absolute address (a16).
        """
        # Fetch the 16-bit address from memory
        address = self.fetch_word()

        # Store the value of A into the specified memory address
        self.bus.write(address, self.registers["A"])

        # Debug output
        # print(
        #     f"LD (a16), A -> A = {hex(self.registers['A'])}, Address = {hex(address)}"
        # )

    def xor_a_d8(self):
        """
        Perform a bitwise XOR operation between the accumulator (A) and an 8-bit immediate value (d8).
        """
        # Fetch the immediate 8-bit value
        value = self.fetch_byte()

        # Perform the XOR operation
        result = self.registers["A"] ^ value

        # Update flags
        self.update_flags(
            z=(result == 0),  # Zero flag: result is zero
            n=0,  # Subtract flag: always reset
            h=0,  # Half-carry flag: always reset
            c=0,  # Carry flag: always reset
        )

        # Store the result in A
        self.registers["A"] = result

        # Debug output
        # print(f"XOR A, {hex(value)} -> A = {hex(self.registers['A'])}")

    def ldh_a_a8(self):
        """
        Load the value from memory address (0xFF00 + a8) into the accumulator (A).
        """
        address = 0xFF00 + self.fetch_byte()
        self.registers["A"] = self.bus.read(address)
        # print(
        #     f"LDH A, (a8) -> A = {hex(self.registers['A'])}, Address = {hex(address)}"
        # )

    def ei(self):
        """
        Enable interrupts by setting the IME flag.
        """
        self.enabling_ime = True
        # print("EI -> Interrupts enabled")

    def cp_a_d8(self):
        """
        Compare the accumulator (A) with an 8-bit immediate value (d8).
        """
        value = self.fetch_byte()
        result = self.registers["A"] - value
        self.update_flags(
            z=(result & 0xFF) == 0,  # Zero flag: result is zero
            n=1,  # Subtract flag: always set
            h=(self.registers["A"] & 0xF) < (value & 0xF),  # Half-borrow
            c=self.registers["A"] < value,  # Carry flag: A < value
        )
        # print(
        #     f"CP A, {hex(value)} -> A = {hex(self.registers['A'])} (Flags: Z={self.get_flag('Z')}, N={self.get_flag('N')}, H={self.get_flag('H')}, C={self.get_flag('C')})"
        # )

    def ld_a_c(self):
        """
        Load the value from memory address (0xFF00 + C) into the accumulator (A).
        """
        # Calculate the target address
        address = 0xFF00 + self.registers["C"]

        # Load the value from the memory address into A
        self.registers["A"] = self.bus.read(address)

        # Debug output
        # print(f"LD A, (C) -> A = {hex(self.registers['A'])}, Address = {hex(address)}")

    def di(self):
        """
        Disable interrupts by clearing the IME flag.
        """
        # Disable interrupts
        self.int_master_enabled = False

        # Debug output
        # print("DI -> Interrupts disabled")

    def or_a_d8(self):
        """
        Perform a bitwise OR operation between the accumulator (A) and an 8-bit immediate value (d8).
        """
        # Fetch the immediate 8-bit value
        value = self.fetch_byte()

        # Perform the OR operation
        result = self.registers["A"] | value

        # Update flags
        self.update_flags(
            z=(result == 0),  # Zero flag: result is zero
            n=0,  # Subtract flag: always reset
            h=0,  # Half-carry flag: always reset
            c=0,  # Carry flag: always reset
        )

        # Store the result in A
        self.registers["A"] = result

        # Debug output
        # print(f"OR A, {hex(value)} -> A = {hex(self.registers['A'])}")

    def ld_hl_sp_r8(self):
        """
        Load the result of SP + r8 into the HL register pair.
        """
        # Fetch the signed 8-bit offset
        offset = self.fetch_byte()
        if offset & 0x80:  # Convert to signed 8-bit if the high bit is set
            offset -= 0x100

        # Compute the result
        result = (self.registers["SP"] + offset) & 0xFFFF

        # Update flags
        self.update_flags(
            z=0,  # Zero flag: always reset
            n=0,  # Subtract flag: always reset
            h=((self.registers["SP"] & 0xF) + (offset & 0xF)) > 0xF,  # Half-carry
            c=((self.registers["SP"] & 0xFF) + (offset & 0xFF)) > 0xFF,  # Carry
        )

        # Store the result in HL
        self.registers["H"] = (result >> 8) & 0xFF  # High byte
        self.registers["L"] = result & 0xFF  # Low byte

        # Debug output
        # print(
        #     f"LD HL, SP + {offset} -> HL = {hex(result)}, SP = {hex(self.registers['SP'])}"
        # )

    def ld_sp_hl(self):
        """
        Load the value of HL into the stack pointer (SP).
        """
        # Combine H and L to form the 16-bit value
        self.registers["SP"] = (self.registers["H"] << 8) | self.registers["L"]

        # Debug output
        # print(f"LD SP, HL -> SP = {hex(self.registers['SP'])}")

    def ld_a_a16(self):
        """
        Load the value from memory address (a16) into the accumulator (A).
        """
        # Fetch the 16-bit address
        address = self.fetch_word()

        # Load the value from memory into A
        self.registers["A"] = self.bus.read(address)

        # Debug output
        # print(
        #     f"LD A, (a16) -> A = {hex(self.registers['A'])}, Address = {hex(address)}"
        # )

    ####################################### Prefix CB ############################################

    def get_memory_address(self, register_pair):
        """
        Get the memory address based on the provided 16-bit register pair (e.g., HL, BC, DE).
        """
        if register_pair == "HL":
            return (self.registers["H"] << 8) | self.registers["L"]
        elif register_pair == "BC":
            return (self.registers["B"] << 8) | self.registers["C"]
        elif register_pair == "DE":
            return (self.registers["D"] << 8) | self.registers["E"]
        else:
            return 0
            # raise ValueError(f"Unsupported register pair: {register_pair}")

    def get_carry_flag(self):
        # Assuming the carry flag is stored in the F register (bit 4)
        return (self.registers["F"] >> 4) & 0x01

    def rlc_r8(self, register):
        """
        Rotate Left Circular (RLC) for an 8-bit register (e.g., B, C, D, etc.).
        """
        value = self.registers[register]
        msb = (value >> 7) & 0x01  # Get the most significant bit (MSB)
        result = ((value << 1) | msb) & 0xFF  # Rotate left and mask to 8 bits

        # Update the flags
        self.update_flags(
            z=result == 0,  # Zero flag: set if result is 0
            n=0,  # Subtract flag: reset to 0
            h=0,  # Half-carry flag: reset to 0
            c=msb,  # Carry flag: set if MSB was 1
        )

        # Store the result back in the register
        self.registers[register] = result
        # print(f"RLC {register} -> {register} = {hex(self.registers[register])}")

    def rlc_hl(self):
        """
        Perform Rotate Left Circular (RLC) on the value at the memory address pointed to by HL.

        The value at the memory location (HL) is rotated left, and the flags are updated accordingly.
        The MSB (most significant bit) is moved to the LSB (least significant bit), and the carry flag
        is updated based on the original MSB.

        Flags updated:
        - Z: Set if the result is 0 (Zero flag).
        - N: Reset to 0 (No subtraction).
        - H: Reset to 0 (No half-carry).
        - C: Set if the MSB of the value was 1 (Carry flag).
        """
        # Fetch the value at the memory address pointed by HL
        address = self.get_memory_address("HL")
        value = self.bus.read(
            address
        )  # Assuming self.memory is the memory array or dictionary

        msb = (value >> 7) & 0x01  # Get the most significant bit (MSB)
        result = ((value << 1) | msb) & 0xFF  # Rotate left and mask to 8 bits

        # Update the flags
        self.update_flags(
            z=result == 0,  # Zero flag: set if result is 0
            n=0,  # Subtract flag: reset to 0
            h=0,  # Half-carry flag: reset to 0
            c=msb,  # Carry flag: set if MSB was 1
        )

        # Store the result back in memory at the address pointed by HL
        self.bus.write(address, result)
        # print(f"RLC (HL) -> {hex(address)} = {hex(result)}")

    def rrc_r8(self, register):
        """
        Perform Rotate Right Circular (RRC) on an 8-bit register.

        Args:
        - register (str): The register to perform the RRC on (e.g., 'B', 'C', 'D', etc.).

        This operation rotates the bits of the register right. The least significant bit (LSB) is
        moved to the most significant bit (MSB), and the carry flag is updated accordingly.

        Flags updated:
        - Z: Set if the result is 0 (Zero flag).
        - N: Reset to 0 (No subtraction).
        - H: Reset to 0 (No half-carry).
        - C: Set if the original LSB was 1 (Carry flag).
        """
        value = self.registers[register]
        lsb = value & 0x01  # Get the least significant bit (LSB)
        result = (value >> 1) | (lsb << 7)  # Rotate right and place the LSB in the MSB

        # Update the flags
        self.update_flags(
            z=result == 0,  # Zero flag: set if result is 0
            n=0,  # Subtract flag: reset to 0
            h=0,  # Half-carry flag: reset to 0
            c=lsb,  # Carry flag: set if the original LSB was 1
        )

        # Store the result back in the register
        self.registers[register] = result
        # print(f"RRC {register} -> {register} = {hex(self.registers[register])}")

    def rrc_hl(self):
        """
        Perform Rotate Right Circular (RRC) on the value at the memory address pointed to by HL.

        The value at the memory location (HL) is rotated right. The least significant bit (LSB)
        is moved to the most significant bit (MSB), and the carry flag is updated accordingly.

        Flags updated:
        - Z: Set if the result is 0 (Zero flag).
        - N: Reset to 0 (No subtraction).
        - H: Reset to 0 (No half-carry).
        - C: Set if the original LSB was 1 (Carry flag).
        """
        # Fetch the memory address pointed by HL
        address = self.get_memory_address("HL")
        value = self.bus.read(address)

        lsb = value & 0x01  # Get the least significant bit (LSB)
        result = (value >> 1) | (lsb << 7)  # Rotate right and place the LSB in the MSB

        # Update the flags
        self.update_flags(
            z=result == 0,  # Zero flag: set if result is 0
            n=0,  # Subtract flag: reset to 0
            h=0,  # Half-carry flag: reset to 0
            c=lsb,  # Carry flag: set if the original LSB was 1
        )

        # Store the result back in memory at the address pointed by HL
        self.bus.write(address, result)
        # print(f"RRC (HL) -> {hex(address)} = {hex(result)}")

    def rl_r8(self, register):
        """
        Rotate Left (RL) for an 8-bit register (e.g., B, C, D, etc.).
        The most significant bit (MSB) is shifted into the carry flag and the carry flag is rotated into the least significant bit (LSB).
        """
        value = self.registers[register]
        msb = (value >> 7) & 0x01  # Get the most significant bit (MSB)
        carry = self.get_carry_flag()  # Get the current carry flag value
        result = ((value << 1) | carry) & 0xFF  # Rotate left and mask to 8 bits

        # Update the flags
        self.update_flags(
            z=result == 0,  # Zero flag: set if result is 0
            n=0,  # Subtract flag: reset to 0
            h=0,  # Half-carry flag: reset to 0
            c=msb,  # Carry flag: set if MSB was 1
        )

        # Store the result back in the register
        self.registers[register] = result
        # print(f"RL {register} -> {register} = {hex(self.registers[register])}")

    def rl_hl(self):
        """
        Rotate Left (RL) for the memory location pointed to by HL.
        The most significant bit (MSB) of the byte is shifted into the carry flag,
        and the carry flag is rotated into the least significant bit (LSB) of the byte at memory[HL].
        """
        address = self.get_memory_address(
            "HL"
        )  # Get the memory address from HL register pair
        value = self.bus.read(address)  # Get the value at that memory address
        msb = (value >> 7) & 0x01  # Get the most significant bit (MSB)
        carry = self.get_carry_flag()  # Get the current carry flag value
        result = ((value << 1) | carry) & 0xFF  # Rotate left and mask to 8 bits

        # Update the flags
        self.update_flags(
            z=result == 0,  # Zero flag: set if result is 0
            n=0,  # Subtract flag: reset to 0
            h=0,  # Half-carry flag: reset to 0
            c=msb,  # Carry flag: set if MSB was 1
        )

        # Store the result back at the memory address
        self.bus.write(address, result)
        # print(f"RL (HL) -> {hex(address)} = {hex(result)}")

    def rr_r8(self, register):
        """
        Rotate Right (RR) for an 8-bit register (e.g., B, C, D, etc.).
        The least significant bit (LSB) is shifted into the carry flag,
        and the carry flag is rotated into the most significant bit (MSB) of the register.
        """
        value = self.registers[register]
        lsb = value & 0x01  # Get the least significant bit (LSB)
        carry = self.get_carry_flag()  # Get the current carry flag value
        result = (value >> 1) | (carry << 7)  # Rotate right and place carry in MSB

        # Update the flags
        self.update_flags(
            z=result == 0,  # Zero flag: set if result is 0
            n=0,  # Subtract flag: reset to 0
            h=0,  # Half-carry flag: reset to 0
            c=lsb,  # Carry flag: set if LSB was 1
        )

        # Store the result back in the register
        self.registers[register] = result
        # print(f"RR {register} -> {register} = {hex(self.registers[register])}")

    def rr_hl(self):
        """
        Rotate Right (RR) for the memory location pointed to by HL.
        The least significant bit (LSB) of the byte is shifted into the carry flag,
        and the carry flag is rotated into the most significant bit (MSB) of the byte at memory[HL].
        """
        address = self.get_memory_address(
            "HL"
        )  # Get the memory address from HL register pair
        value = self.bus.read(address)  # Get the value at that memory address
        lsb = value & 0x01  # Get the least significant bit (LSB)
        carry = self.get_carry_flag()  # Get the current carry flag value
        result = (value >> 1) | (carry << 7)  # Rotate right and place carry in MSB

        # Update the flags
        self.update_flags(
            z=result == 0,  # Zero flag: set if result is 0
            n=0,  # Subtract flag: reset to 0
            h=0,  # Half-carry flag: reset to 0
            c=lsb,  # Carry flag: set if LSB was 1
        )

        # Store the result back at the memory address
        self.bus.write(address, result)
        # print(f"RR (HL) -> {hex(address)} = {hex(result)}")

    def sla_r8(self, register):
        """
        Shift Left Arithmetic (SLA) for an 8-bit register (e.g., B, C, D, etc.).
        The MSB is shifted into the carry flag, and the LSB is set to 0.
        """
        value = self.registers[register]
        msb = (value >> 7) & 0x01  # Get the most significant bit (MSB)
        result = (value << 1) & 0xFF  # Shift left and mask to 8 bits

        # Update the flags
        self.update_flags(
            z=result == 0,  # Zero flag: set if result is 0
            n=0,  # Subtract flag: reset to 0
            h=0,  # Half-carry flag: reset to 0
            c=msb,  # Carry flag: set if MSB was 1
        )

        # Store the result back in the register
        self.registers[register] = result
        # print(f"SLA {register} -> {register} = {hex(self.registers[register])}")

    def sla_hl(self):
        """
        Shift Left Arithmetic (SLA) for the memory location pointed to by HL.
        The MSB is shifted into the carry flag, and the LSB is set to 0.
        """
        address = self.get_memory_address(
            "HL"
        )  # Get the memory address from HL register pair
        value = self.bus.read(address)  # Get the value at that memory address
        msb = (value >> 7) & 0x01  # Get the most significant bit (MSB)
        result = (value << 1) & 0xFF  # Shift left and mask to 8 bits

        # Update the flags
        self.update_flags(
            z=result == 0,  # Zero flag: set if result is 0
            n=0,  # Subtract flag: reset to 0
            h=0,  # Half-carry flag: reset to 0
            c=msb,  # Carry flag: set if MSB was 1
        )

        # Store the result back at the memory address
        self.bus.write(address, result)
        # print(f"SLA (HL) -> {hex(address)} = {hex(result)}")

    def sra_r8(self, register):
        """
        Shift Right Arithmetic (SRA) for an 8-bit register (e.g., B, C, D, etc.).
        The MSB (sign bit) is preserved and shifted into the carry flag, while the LSB is moved to the carry.
        """
        value = self.registers[register]
        lsb = value & 0x01  # Get the least significant bit (LSB)
        msb = (value >> 7) & 0x01  # Get the most significant bit (MSB)
        result = (value >> 1) | (msb << 7)  # Shift right and preserve MSB

        # Update the flags
        self.update_flags(
            z=result == 0,  # Zero flag: set if result is 0
            n=0,  # Subtract flag: reset to 0
            h=0,  # Half-carry flag: reset to 0
            c=lsb,  # Carry flag: set if LSB was 1
        )

        # Store the result back in the register
        self.registers[register] = result
        # print(f"SRA {register} -> {register} = {hex(self.registers[register])}")

    def sra_hl(self):
        """
        Shift Right Arithmetic (SRA) for the memory location pointed to by HL.
        The MSB (sign bit) is preserved and shifted into the carry flag, while the LSB is moved to the carry.
        """
        address = self.get_memory_address(
            "HL"
        )  # Get the memory address from HL register pair
        value = self.bus.read(address)  # Get the value at that memory address
        lsb = value & 0x01  # Get the least significant bit (LSB)
        msb = (value >> 7) & 0x01  # Get the most significant bit (MSB)
        result = (value >> 1) | (
            msb << 7
        )  # Shift right and preserve MSB (sign extension)

        # Update the flags
        self.update_flags(
            z=result == 0,  # Zero flag: set if result is 0
            n=0,  # Subtract flag: reset to 0
            h=0,  # Half-carry flag: reset to 0
            c=lsb,  # Carry flag: set if LSB was 1
        )

        # Store the result back at the memory address
        self.bus.write(address, result)
        # print(f"SRA (HL) -> {hex(address)} = {hex(result)}")

    def swap_r8(self, register):
        """
        Swap the upper and lower nibbles (4 bits each) of an 8-bit register (e.g., B, C, D, etc.).
        The upper 4 bits are swapped with the lower 4 bits.
        """
        value = self.registers[register]
        result = ((value & 0x0F) << 4) | ((value & 0xF0) >> 4)  # Swap the nibbles

        # Update the flags
        self.update_flags(
            z=result == 0,  # Zero flag: set if result is 0
            n=0,  # Subtract flag: reset to 0
            h=0,  # Half-carry flag: reset to 0
            c=0,  # Carry flag: reset to 0 (this operation does not affect the carry flag)
        )

        # Store the result back in the register
        self.registers[register] = result
        # print(f"SWAP {register} -> {register} = {hex(self.registers[register])}")

    def swap_hl(self):
        """
        Swap the upper and lower nibbles (4 bits each) of the byte at the memory location pointed to by HL.
        The upper 4 bits are swapped with the lower 4 bits.
        """
        address = self.get_memory_address(
            "HL"
        )  # Get the memory address from HL register pair
        value = self.bus.read(address)  # Get the value at that memory address
        result = ((value & 0x0F) << 4) | ((value & 0xF0) >> 4)  # Swap the nibbles

        # Update the flags
        self.update_flags(
            z=result == 0,  # Zero flag: set if result is 0
            n=0,  # Subtract flag: reset to 0
            h=0,  # Half-carry flag: reset to 0
            c=0,  # Carry flag: reset to 0 (this operation does not affect the carry flag)
        )

        # Store the result back at the memory address
        self.bus.write(address, result)
        # print(f"SWAP (HL) -> {hex(address)} = {hex(result)}")

    def srl_r8(self, register):
        """
        Shift Right Logical (SRL) for an 8-bit register (e.g., B, C, D, etc.).
        The LSB is shifted into the carry flag, and the MSB is set to 0.
        """
        value = self.registers[register]
        lsb = value & 0x01  # Get the least significant bit (LSB)
        result = value >> 1  # Perform the logical right shift

        # Update the flags
        self.update_flags(
            z=result == 0,  # Zero flag: set if result is 0
            n=0,  # Subtract flag: reset to 0
            h=0,  # Half-carry flag: reset to 0
            c=lsb,  # Carry flag: set if LSB was 1
        )

        # Store the result back in the register
        self.registers[register] = result
        # print(f"SRL {register} -> {register} = {hex(self.registers[register])}")

    def srl_hl(self):
        """
        Shift Right Logical (SRL) for the memory location pointed to by HL.
        The LSB is shifted into the carry flag, and the MSB is set to 0.
        """
        address = self.get_memory_address(
            "HL"
        )  # Get the memory address from HL register pair
        value = self.bus.read(address)  # Get the value at that memory address
        lsb = value & 0x01  # Get the least significant bit (LSB)
        result = value >> 1  # Perform the logical right shift

        # Update the flags
        self.update_flags(
            z=result == 0,  # Zero flag: set if result is 0
            n=0,  # Subtract flag: reset to 0
            h=0,  # Half-carry flag: reset to 0
            c=lsb,  # Carry flag: set if LSB was 1
        )

        # Store the result back at the memory address
        self.bus.write(address, result)
        # print(f"SRL (HL) -> {hex(address)} = {hex(result)}")

    def bit_r8(self, bit, register):
        """
        Perform a BIT test on a specific bit (0-7) of an 8-bit register (e.g., B, C, D, etc.).
        The result updates the flags based on the state of the bit.

        :param bit: The bit number to test (0-7).
        :param register: The register to test (e.g., "B", "C", "D", etc.).
        """
        value = self.registers[register]
        bit_set = (
            value >> bit
        ) & 0x01  # Shift the desired bit to the least significant position and isolate it

        # Update the flags
        self.update_flags(
            z=bit_set == 0,  # Zero flag: set if the bit is 0
            n=0,  # Subtract flag: reset to 0
            h=1,  # Half-carry flag: always set to 1 for BIT operation
            c=-1,  # Carry flag: not affected
        )

        # print(
        #     f"BIT {bit}, {register} -> {hex(value)} (Bit {bit} is {'set' if bit_set else 'unset'})"
        # )

    def bit_hl(self, bit):
        """
        Perform a BIT test on a specific bit (0-7) of the byte at the memory location pointed to by HL.
        The result updates the flags based on the state of the bit.

        :param bit: The bit number to test (0-7).
        """
        address = self.get_memory_address(
            "HL"
        )  # Get the memory address from HL register pair
        value = self.bus.read(address)  # Get the value at that memory address
        bit_set = (
            value >> bit
        ) & 0x01  # Shift the desired bit to the least significant position and isolate it

        # Update the flags
        self.update_flags(
            z=bit_set == 0,  # Zero flag: set if the bit is 0
            n=0,  # Subtract flag: reset to 0
            h=1,  # Half-carry flag: always set to 1 for BIT operation
            c=-1,  # Carry flag: not affected
        )

        # print(
        #     f"BIT {bit}, (HL) -> {hex(value)} (Bit {bit} is {'set' if bit_set else 'unset'})"
        # )

    def res_r8(self, bit, register):
        """
        Reset (clear) a specific bit (0-7) in an 8-bit register (e.g., B, C, D, etc.).
        The bit is set to 0.

        :param bit: The bit number to reset (0-7).
        :param register: The register to reset the bit in (e.g., "B", "C", "D", etc.).
        """
        value = self.registers[register]

        # Reset the specified bit by performing a bitwise AND with a mask
        mask = ~(1 << bit)  # Create a mask where the target bit is 0 and others are 1
        result = value & mask  # Apply the mask to reset the bit

        # Update the register with the new value
        self.registers[register] = result

        # Update the flags
        # self.update_flags(
        #     z=result == 0,  # Zero flag: set if result is 0
        #     n=0,  # Subtract flag: reset to 0 (this is a reset, not subtraction)
        #     h=1,  # Half-carry flag: set to 1 for bit operations
        #     c=0,  # Carry flag: not affected by this operation
        # )

        # #print the result for debugging
        # print(f"RES {bit}, {register} -> {register} = {hex(self.registers[register])}")

    def res_hl(self, bit):
        """
        Reset (clear) a specific bit (0-7) in the byte at the memory location pointed to by HL.
        The bit is set to 0.

        :param bit: The bit number to reset (0-7).
        """
        address = self.get_memory_address(
            "HL"
        )  # Get the memory address from HL register pair
        value = self.bus.read(address)  # Get the value at that memory address

        # Create a mask where the target bit is 0 and others are 1
        mask = ~(1 << bit)

        # Reset the specified bit by performing a bitwise AND with the mask
        result = value & mask  # Apply the mask to reset the bit

        # Update the memory with the new value
        self.bus.write(address, result)

        # Update the flags
        # self.update_flags(
        #     z=result == 0,  # Zero flag: set if result is 0
        #     n=0,  # Subtract flag: reset to 0 (this is a reset, not subtraction)
        #     h=1,  # Half-carry flag: set to 1 for bit operations
        #     c=0,  # Carry flag: not affected by this operation
        # )

        # #print the result for debugging
        # print(f"RES {bit}, (HL) -> {hex(address)} = {hex(self.bus.read(address))}")

    def set_r8(self, bit, register):
        """
        Set (set to 1) a specific bit (0-7) in an 8-bit register (e.g., B, C, D, etc.).
        The bit is set to 1.

        :param bit: The bit number to set (0-7).
        :param register: The register to set the bit in (e.g., "B", "C", "D", etc.).
        """
        value = self.registers[register]

        # Set the specified bit by performing a bitwise OR with a mask
        mask = 1 << bit  # Create a mask with the target bit set to 1
        result = value | mask  # Apply the mask to set the bit

        # Update the register with the new value
        self.registers[register] = result

        # Update the flags
        # self.update_flags(
        #     z=result == 0,  # Zero flag: set if result is 0
        #     n=0,  # Subtract flag: reset to 0 (this is a set, not subtraction)
        #     h=1,  # Half-carry flag: set to 1 for bit operations
        #     c=0,  # Carry flag: not affected by this operation
        # )

        # #print the result for debugging
        # print(f"SET {bit}, {register} -> {register} = {hex(self.registers[register])}")

    def set_hl(self, bit):
        """
        Set (set to 1) a specific bit (0-7) in the byte at the memory location pointed to by HL.
        The bit is set to 1.

        :param bit: The bit number to set (0-7).
        """
        address = self.get_memory_address(
            "HL"
        )  # Get the memory address from HL register pair
        value = self.bus.read(address)  # Get the value at that memory address

        # Create a mask with the target bit set to 1
        mask = 1 << bit  # Shift 1 to the position of the bit we want to set
        result = value | mask  # Apply the mask to set the bit

        # Update the memory with the new value
        self.bus.write(address, result)

        # Update the flags
        # self.update_flags(
        #     z=result == 0,  # Zero flag: set if result is 0
        #     n=0,  # Subtract flag: reset to 0 (this is a set, not subtraction)
        #     h=1,  # Half-carry flag: set to 1 for bit operations
        #     c=0,  # Carry flag: not affected by this operation
        # )

        # #print the result for debugging
        # print(f"SET {bit}, (HL) -> {hex(address)} = {hex(self.bus.read(address))}")

    def get_opcodes(self):
        return {
            # 0x00 - 0x0F: Basic and 16-bit Load/Arithmetic
            0x00: {"mnemonic": "NOP", "handler": self.nop, "cycles": 4},
            0x01: {
                "mnemonic": "LD BC, d16",
                "handler": lambda: self.ld_r16_d16("BC"),
                "cycles": 12,
            },
            0x02: {
                "mnemonic": "LD (BC), A",
                "handler": lambda: self.ld_mr_r("BC", "A"),
                "cycles": 8,
            },
            0x03: {
                "mnemonic": "INC BC",
                "handler": lambda: self.inc_r16("BC"),
                "cycles": 8,
            },
            0x04: {
                "mnemonic": "INC B",
                "handler": lambda: self.inc_r8("B"),
                "cycles": 4,
            },
            0x05: {
                "mnemonic": "DEC B",
                "handler": lambda: self.dec_r8("B"),
                "cycles": 4,
            },
            0x06: {
                "mnemonic": "LD B, d8",
                "handler": lambda: self.ld_r8_d8("B"),
                "cycles": 8,
            },
            0x07: {"mnemonic": "RLCA", "handler": self.rlca, "cycles": 4},
            0x08: {"mnemonic": "LD (a16), SP", "handler": self.ld_a16_sp, "cycles": 20},
            0x09: {
                "mnemonic": "ADD HL, BC",
                "handler": lambda: self.add_hl_r16("BC"),
                "cycles": 8,
            },
            0x0A: {
                "mnemonic": "LD A, (BC)",
                "handler": lambda: self.ld_r_mr("A", "BC"),
                "cycles": 8,
            },
            0x0B: {
                "mnemonic": "DEC BC",
                "handler": lambda: self.dec_r16("BC"),
                "cycles": 8,
            },
            0x0C: {
                "mnemonic": "INC C",
                "handler": lambda: self.inc_r8("C"),
                "cycles": 4,
            },
            0x0D: {
                "mnemonic": "DEC C",
                "handler": lambda: self.dec_r8("C"),
                "cycles": 4,
            },
            0x0E: {
                "mnemonic": "LD C, d8",
                "handler": lambda: self.ld_r8_d8("C"),
                "cycles": 8,
            },
            0x0F: {"mnemonic": "RRCA", "handler": self.rrca, "cycles": 4},
            # 0x10 - 0x1F: Miscellaneous and DE Instructions
            0x10: {"mnemonic": "STOP", "handler": self.stop, "cycles": 4},
            0x11: {
                "mnemonic": "LD DE, d16",
                "handler": lambda: self.ld_r16_d16("DE"),
                "cycles": 12,
            },
            0x12: {
                "mnemonic": "LD (DE), A",
                "handler": lambda: self.ld_mr_r("DE", "A"),
                "cycles": 8,
            },
            0x13: {
                "mnemonic": "INC DE",
                "handler": lambda: self.inc_r16("DE"),
                "cycles": 8,
            },
            0x14: {
                "mnemonic": "INC D",
                "handler": lambda: self.inc_r8("D"),
                "cycles": 4,
            },
            0x15: {
                "mnemonic": "DEC D",
                "handler": lambda: self.dec_r8("D"),
                "cycles": 4,
            },
            0x16: {
                "mnemonic": "LD D, d8",
                "handler": lambda: self.ld_r8_d8("D"),
                "cycles": 8,
            },
            0x17: {"mnemonic": "RLA", "handler": self.rla, "cycles": 4},
            0x18: {"mnemonic": "JR r8", "handler": self.jr_r8, "cycles": 12},
            0x19: {
                "mnemonic": "ADD HL, DE",
                "handler": lambda: self.add_hl_r16("DE"),
                "cycles": 8,
            },
            0x1A: {
                "mnemonic": "LD A, (DE)",
                "handler": lambda: self.ld_r_mr("A", "DE"),
                "cycles": 8,
            },
            0x1B: {
                "mnemonic": "DEC DE",
                "handler": lambda: self.dec_r16("DE"),
                "cycles": 8,
            },
            0x1C: {
                "mnemonic": "INC E",
                "handler": lambda: self.inc_r8("E"),
                "cycles": 4,
            },
            0x1D: {
                "mnemonic": "DEC E",
                "handler": lambda: self.dec_r8("E"),
                "cycles": 4,
            },
            0x1E: {
                "mnemonic": "LD E, d8",
                "handler": lambda: self.ld_r8_d8("E"),
                "cycles": 8,
            },
            0x1F: {"mnemonic": "RRA", "handler": self.rra, "cycles": 4},
            # 0x20 - 0x2F: Conditional Jumps and HL Instructions
            0x20: {
                "mnemonic": "JR NZ, r8",
                "handler": lambda: self.jr_cond(not self.get_flag("Z")),
                "cycles": 8,
            },
            0x21: {
                "mnemonic": "LD HL, d16",
                "handler": lambda: self.ld_r16_d16("HL"),
                "cycles": 12,
            },
            0x22: {"mnemonic": "LDI (HL), A", "handler": self.ldi_hl_a, "cycles": 8},
            0x23: {
                "mnemonic": "INC HL",
                "handler": lambda: self.inc_r16("HL"),
                "cycles": 8,
            },
            0x24: {
                "mnemonic": "INC H",
                "handler": lambda: self.inc_r8("H"),
                "cycles": 4,
            },
            0x25: {
                "mnemonic": "DEC H",
                "handler": lambda: self.dec_r8("H"),
                "cycles": 4,
            },
            0x26: {
                "mnemonic": "LD H, d8",
                "handler": lambda: self.ld_r8_d8("H"),
                "cycles": 8,
            },
            0x27: {"mnemonic": "DAA", "handler": self.daa, "cycles": 4},
            0x28: {
                "mnemonic": "JR Z, r8",
                "handler": lambda: self.jr_cond(self.get_flag("Z")),
                "cycles": 8,
            },
            0x29: {
                "mnemonic": "ADD HL, HL",
                "handler": lambda: self.add_hl_r16("HL"),
                "cycles": 8,
            },
            0x2A: {"mnemonic": "LDI A, (HL)", "handler": self.ldi_a_hl, "cycles": 8},
            0x2B: {
                "mnemonic": "DEC HL",
                "handler": lambda: self.dec_r16("HL"),
                "cycles": 8,
            },
            0x2C: {
                "mnemonic": "INC L",
                "handler": lambda: self.inc_r8("L"),
                "cycles": 4,
            },
            0x2D: {
                "mnemonic": "DEC L",
                "handler": lambda: self.dec_r8("L"),
                "cycles": 4,
            },
            0x2E: {
                "mnemonic": "LD L, d8",
                "handler": lambda: self.ld_r8_d8("L"),
                "cycles": 8,
            },
            0x2F: {"mnemonic": "CPL", "handler": self.cpl, "cycles": 4},
            0x30: {
                "mnemonic": "JR NC, r8",
                "handler": lambda: self.jr_cond(not self.get_flag("C")),
                "cycles": 8,
            },  # Conditional relative jump
            0x31: {
                "mnemonic": "LD SP, d16",
                "handler": lambda: self.ld_r16_d16("SP"),
                "cycles": 12,
            },  # Load 16-bit immediate into SP
            0x32: {
                "mnemonic": "LDD (HL), A",
                "handler": self.ldd_hl_a,
                "cycles": 8,
            },  # Load A into (HL), then decrement HL
            0x33: {
                "mnemonic": "INC SP",
                "handler": lambda: self.inc_r16("SP"),
                "cycles": 8,
            },  # Increment Stack Pointer
            0x34: {
                "mnemonic": "INC (HL)",
                "handler": self.inc_mr_hl,
                "cycles": 12,
            },  # Increment value at memory location (HL)
            0x35: {
                "mnemonic": "DEC (HL)",
                "handler": self.dec_mr_hl,
                "cycles": 12,
            },  # Decrement value at memory location (HL)
            0x36: {
                "mnemonic": "LD (HL), d8",
                "handler": self.ld_hl_d8,
                "cycles": 12,
            },  # Load immediate 8-bit value into (HL)
            0x37: {
                "mnemonic": "SCF",
                "handler": self.scf,
                "cycles": 4,
            },  # Set Carry Flag
            0x38: {
                "mnemonic": "JR C, r8",
                "handler": lambda: self.jr_cond(self.get_flag("C")),
                "cycles": 8,
            },  # Conditional relative jump
            0x39: {
                "mnemonic": "ADD HL, SP",
                "handler": lambda: self.add_hl_r16("SP"),
                "cycles": 8,
            },  # Add SP to HL
            0x3A: {
                "mnemonic": "LDD A, (HL)",
                "handler": self.ldd_a_hl,
                "cycles": 8,
            },  # Load value from (HL) into A, then decrement HL
            0x3B: {
                "mnemonic": "DEC SP",
                "handler": lambda: self.dec_r16("SP"),
                "cycles": 8,
            },  # Decrement Stack Pointer
            0x3C: {
                "mnemonic": "INC A",
                "handler": lambda: self.inc_r8("A"),
                "cycles": 4,
            },  # Increment Register A
            0x3D: {
                "mnemonic": "DEC A",
                "handler": lambda: self.dec_r8("A"),
                "cycles": 4,
            },  # Decrement Register A
            0x3E: {
                "mnemonic": "LD A, d8",
                "handler": lambda: self.ld_r8_d8("A"),
                "cycles": 8,
            },  # Load immediate 8-bit value into A
            0x3F: {
                "mnemonic": "CCF",
                "handler": self.ccf,
                "cycles": 4,
            },  # Complement Carry Flag
            # 0x40 - 0x4F: 8-bit Load Operations
            0x40: {
                "mnemonic": "LD B, B",
                "handler": lambda: self.ld_r8_r8("B", "B"),
                "cycles": 4,
            },
            0x41: {
                "mnemonic": "LD B, C",
                "handler": lambda: self.ld_r8_r8("B", "C"),
                "cycles": 4,
            },
            0x42: {
                "mnemonic": "LD B, D",
                "handler": lambda: self.ld_r8_r8("B", "D"),
                "cycles": 4,
            },
            0x43: {
                "mnemonic": "LD B, E",
                "handler": lambda: self.ld_r8_r8("B", "E"),
                "cycles": 4,
            },
            0x44: {
                "mnemonic": "LD B, H",
                "handler": lambda: self.ld_r8_r8("B", "H"),
                "cycles": 4,
            },
            0x45: {
                "mnemonic": "LD B, L",
                "handler": lambda: self.ld_r8_r8("B", "L"),
                "cycles": 4,
            },
            0x46: {
                "mnemonic": "LD B, (HL)",
                "handler": lambda: self.ld_r8_mr("B", "HL"),
                "cycles": 8,
            },
            0x47: {
                "mnemonic": "LD B, A",
                "handler": lambda: self.ld_r8_r8("B", "A"),
                "cycles": 4,
            },
            0x48: {
                "mnemonic": "LD C, B",
                "handler": lambda: self.ld_r8_r8("C", "B"),
                "cycles": 4,
            },
            0x49: {
                "mnemonic": "LD C, C",
                "handler": lambda: self.ld_r8_r8("C", "C"),
                "cycles": 4,
            },
            0x4A: {
                "mnemonic": "LD C, D",
                "handler": lambda: self.ld_r8_r8("C", "D"),
                "cycles": 4,
            },
            0x4B: {
                "mnemonic": "LD C, E",
                "handler": lambda: self.ld_r8_r8("C", "E"),
                "cycles": 4,
            },
            0x4C: {
                "mnemonic": "LD C, H",
                "handler": lambda: self.ld_r8_r8("C", "H"),
                "cycles": 4,
            },
            0x4D: {
                "mnemonic": "LD C, L",
                "handler": lambda: self.ld_r8_r8("C", "L"),
                "cycles": 4,
            },
            0x4E: {
                "mnemonic": "LD C, (HL)",
                "handler": lambda: self.ld_r8_mr("C", "HL"),
                "cycles": 8,
            },
            0x4F: {
                "mnemonic": "LD C, A",
                "handler": lambda: self.ld_r8_r8("C", "A"),
                "cycles": 4,
            },
            # 0x50 - 0x5F: 8-bit Load Operations
            0x50: {
                "mnemonic": "LD D, B",
                "handler": lambda: self.ld_r8_r8("D", "B"),
                "cycles": 4,
            },
            0x51: {
                "mnemonic": "LD D, C",
                "handler": lambda: self.ld_r8_r8("D", "C"),
                "cycles": 4,
            },
            0x52: {
                "mnemonic": "LD D, D",
                "handler": lambda: self.ld_r8_r8("D", "D"),
                "cycles": 4,
            },
            0x53: {
                "mnemonic": "LD D, E",
                "handler": lambda: self.ld_r8_r8("D", "E"),
                "cycles": 4,
            },
            0x54: {
                "mnemonic": "LD D, H",
                "handler": lambda: self.ld_r8_r8("D", "H"),
                "cycles": 4,
            },
            0x55: {
                "mnemonic": "LD D, L",
                "handler": lambda: self.ld_r8_r8("D", "L"),
                "cycles": 4,
            },
            0x56: {
                "mnemonic": "LD D, (HL)",
                "handler": lambda: self.ld_r8_mr("D", "HL"),
                "cycles": 8,
            },
            0x57: {
                "mnemonic": "LD D, A",
                "handler": lambda: self.ld_r8_r8("D", "A"),
                "cycles": 4,
            },
            0x58: {
                "mnemonic": "LD E, B",
                "handler": lambda: self.ld_r8_r8("E", "B"),
                "cycles": 4,
            },
            0x59: {
                "mnemonic": "LD E, C",
                "handler": lambda: self.ld_r8_r8("E", "C"),
                "cycles": 4,
            },
            0x5A: {
                "mnemonic": "LD E, D",
                "handler": lambda: self.ld_r8_r8("E", "D"),
                "cycles": 4,
            },
            0x5B: {
                "mnemonic": "LD E, E",
                "handler": lambda: self.ld_r8_r8("E", "E"),
                "cycles": 4,
            },
            0x5C: {
                "mnemonic": "LD E, H",
                "handler": lambda: self.ld_r8_r8("E", "H"),
                "cycles": 4,
            },
            0x5D: {
                "mnemonic": "LD E, L",
                "handler": lambda: self.ld_r8_r8("E", "L"),
                "cycles": 4,
            },
            0x5E: {
                "mnemonic": "LD E, (HL)",
                "handler": lambda: self.ld_r8_mr("E", "HL"),
                "cycles": 8,
            },
            0x5F: {
                "mnemonic": "LD E, A",
                "handler": lambda: self.ld_r8_r8("E", "A"),
                "cycles": 4,
            },
            # 0x60 - 0x6F: 8-bit Load Operations
            0x60: {
                "mnemonic": "LD H, B",
                "handler": lambda: self.ld_r8_r8("H", "B"),
                "cycles": 4,
            },
            0x61: {
                "mnemonic": "LD H, C",
                "handler": lambda: self.ld_r8_r8("H", "C"),
                "cycles": 4,
            },
            0x62: {
                "mnemonic": "LD H, D",
                "handler": lambda: self.ld_r8_r8("H", "D"),
                "cycles": 4,
            },
            0x63: {
                "mnemonic": "LD H, E",
                "handler": lambda: self.ld_r8_r8("H", "E"),
                "cycles": 4,
            },
            0x64: {
                "mnemonic": "LD H, H",
                "handler": lambda: self.ld_r8_r8("H", "H"),
                "cycles": 4,
            },
            0x65: {
                "mnemonic": "LD H, L",
                "handler": lambda: self.ld_r8_r8("H", "L"),
                "cycles": 4,
            },
            0x66: {
                "mnemonic": "LD H, (HL)",
                "handler": lambda: self.ld_r8_mr("H", "HL"),
                "cycles": 8,
            },
            0x67: {
                "mnemonic": "LD H, A",
                "handler": lambda: self.ld_r8_r8("H", "A"),
                "cycles": 4,
            },
            0x68: {
                "mnemonic": "LD L, B",
                "handler": lambda: self.ld_r8_r8("L", "B"),
                "cycles": 4,
            },
            0x69: {
                "mnemonic": "LD L, C",
                "handler": lambda: self.ld_r8_r8("L", "C"),
                "cycles": 4,
            },
            0x6A: {
                "mnemonic": "LD L, D",
                "handler": lambda: self.ld_r8_r8("L", "D"),
                "cycles": 4,
            },
            0x6B: {
                "mnemonic": "LD L, E",
                "handler": lambda: self.ld_r8_r8("L", "E"),
                "cycles": 4,
            },
            0x6C: {
                "mnemonic": "LD L, H",
                "handler": lambda: self.ld_r8_r8("L", "H"),
                "cycles": 4,
            },
            0x6D: {
                "mnemonic": "LD L, L",
                "handler": lambda: self.ld_r8_r8("L", "L"),
                "cycles": 4,
            },
            0x6E: {
                "mnemonic": "LD L, (HL)",
                "handler": lambda: self.ld_r8_mr("L", "HL"),
                "cycles": 8,
            },
            0x6F: {
                "mnemonic": "LD L, A",
                "handler": lambda: self.ld_r8_r8("L", "A"),
                "cycles": 4,
            },
            # 0x70 - 0x7F: 8-bit Load Operations
            0x70: {
                "mnemonic": "LD (HL), B",
                "handler": lambda: self.ld_mr_r("HL", "B"),
                "cycles": 8,
            },
            0x71: {
                "mnemonic": "LD (HL), C",
                "handler": lambda: self.ld_mr_r("HL", "C"),
                "cycles": 8,
            },
            0x72: {
                "mnemonic": "LD (HL), D",
                "handler": lambda: self.ld_mr_r("HL", "D"),
                "cycles": 8,
            },
            0x73: {
                "mnemonic": "LD (HL), E",
                "handler": lambda: self.ld_mr_r("HL", "E"),
                "cycles": 8,
            },
            0x74: {
                "mnemonic": "LD (HL), H",
                "handler": lambda: self.ld_mr_r("HL", "H"),
                "cycles": 8,
            },
            0x75: {
                "mnemonic": "LD (HL), L",
                "handler": lambda: self.ld_mr_r("HL", "L"),
                "cycles": 8,
            },
            0x76: {
                "mnemonic": "HALT",
                "handler": self.halt,
                "cycles": 4,
            },
            0x77: {
                "mnemonic": "LD (HL), A",
                "handler": lambda: self.ld_mr_r("HL", "A"),
                "cycles": 8,
            },
            0x78: {
                "mnemonic": "LD A, B",
                "handler": lambda: self.ld_r8_r8("A", "B"),
                "cycles": 4,
            },
            0x79: {
                "mnemonic": "LD A, C",
                "handler": lambda: self.ld_r8_r8("A", "C"),
                "cycles": 4,
            },
            0x7A: {
                "mnemonic": "LD A, D",
                "handler": lambda: self.ld_r8_r8("A", "D"),
                "cycles": 4,
            },
            0x7B: {
                "mnemonic": "LD A, E",
                "handler": lambda: self.ld_r8_r8("A", "E"),
                "cycles": 4,
            },
            0x7C: {
                "mnemonic": "LD A, H",
                "handler": lambda: self.ld_r8_r8("A", "H"),
                "cycles": 4,
            },
            0x7D: {
                "mnemonic": "LD A, L",
                "handler": lambda: self.ld_r8_r8("A", "L"),
                "cycles": 4,
            },
            0x7E: {
                "mnemonic": "LD A, (HL)",
                "handler": lambda: self.ld_r8_mr("A", "HL"),
                "cycles": 8,
            },
            0x7F: {
                "mnemonic": "LD A, A",
                "handler": lambda: self.ld_r8_r8("A", "A"),
                "cycles": 4,
            },
            # 0x80 - 0x8F: 8-bit Arithmetic and Logical Operations (ADD A, r and ADC A, r)
            0x80: {
                "mnemonic": "ADD A, B",
                "handler": lambda: self.add_a_r8("B"),
                "cycles": 4,
            },
            0x81: {
                "mnemonic": "ADD A, C",
                "handler": lambda: self.add_a_r8("C"),
                "cycles": 4,
            },
            0x82: {
                "mnemonic": "ADD A, D",
                "handler": lambda: self.add_a_r8("D"),
                "cycles": 4,
            },
            0x83: {
                "mnemonic": "ADD A, E",
                "handler": lambda: self.add_a_r8("E"),
                "cycles": 4,
            },
            0x84: {
                "mnemonic": "ADD A, H",
                "handler": lambda: self.add_a_r8("H"),
                "cycles": 4,
            },
            0x85: {
                "mnemonic": "ADD A, L",
                "handler": lambda: self.add_a_r8("L"),
                "cycles": 4,
            },
            0x86: {
                "mnemonic": "ADD A, (HL)",
                "handler": lambda: self.add_a_mr("HL"),
                "cycles": 8,
            },
            0x87: {
                "mnemonic": "ADD A, A",
                "handler": lambda: self.add_a_r8("A"),
                "cycles": 4,
            },
            0x88: {
                "mnemonic": "ADC A, B",
                "handler": lambda: self.adc_a_r8("B"),
                "cycles": 4,
            },
            0x89: {
                "mnemonic": "ADC A, C",
                "handler": lambda: self.adc_a_r8("C"),
                "cycles": 4,
            },
            0x8A: {
                "mnemonic": "ADC A, D",
                "handler": lambda: self.adc_a_r8("D"),
                "cycles": 4,
            },
            0x8B: {
                "mnemonic": "ADC A, E",
                "handler": lambda: self.adc_a_r8("E"),
                "cycles": 4,
            },
            0x8C: {
                "mnemonic": "ADC A, H",
                "handler": lambda: self.adc_a_r8("H"),
                "cycles": 4,
            },
            0x8D: {
                "mnemonic": "ADC A, L",
                "handler": lambda: self.adc_a_r8("L"),
                "cycles": 4,
            },
            0x8E: {
                "mnemonic": "ADC A, (HL)",
                "handler": lambda: self.adc_a_mr("HL"),
                "cycles": 8,
            },
            0x8F: {
                "mnemonic": "ADC A, A",
                "handler": lambda: self.adc_a_r8("A"),
                "cycles": 4,
            },
            # 0x90 - 0x97: SUB A, r (Subtract register from A)
            0x90: {
                "mnemonic": "SUB A, B",
                "handler": lambda: self.sub_a_r8("B"),
                "cycles": 4,
            },
            0x91: {
                "mnemonic": "SUB A, C",
                "handler": lambda: self.sub_a_r8("C"),
                "cycles": 4,
            },
            0x92: {
                "mnemonic": "SUB A, D",
                "handler": lambda: self.sub_a_r8("D"),
                "cycles": 4,
            },
            0x93: {
                "mnemonic": "SUB A, E",
                "handler": lambda: self.sub_a_r8("E"),
                "cycles": 4,
            },
            0x94: {
                "mnemonic": "SUB A, H",
                "handler": lambda: self.sub_a_r8("H"),
                "cycles": 4,
            },
            0x95: {
                "mnemonic": "SUB A, L",
                "handler": lambda: self.sub_a_r8("L"),
                "cycles": 4,
            },
            0x96: {
                "mnemonic": "SUB A, (HL)",
                "handler": lambda: self.sub_a_mr("HL"),
                "cycles": 8,
            },
            0x97: {
                "mnemonic": "SUB A, A",
                "handler": lambda: self.sub_a_r8("A"),
                "cycles": 4,
            },
            # 0x98 - 0x9F: SBC A, r (Subtract register and Carry Flag from A)
            0x98: {
                "mnemonic": "SBC A, B",
                "handler": lambda: self.sbc_a_r8("B"),
                "cycles": 4,
            },
            0x99: {
                "mnemonic": "SBC A, C",
                "handler": lambda: self.sbc_a_r8("C"),
                "cycles": 4,
            },
            0x9A: {
                "mnemonic": "SBC A, D",
                "handler": lambda: self.sbc_a_r8("D"),
                "cycles": 4,
            },
            0x9B: {
                "mnemonic": "SBC A, E",
                "handler": lambda: self.sbc_a_r8("E"),
                "cycles": 4,
            },
            0x9C: {
                "mnemonic": "SBC A, H",
                "handler": lambda: self.sbc_a_r8("H"),
                "cycles": 4,
            },
            0x9D: {
                "mnemonic": "SBC A, L",
                "handler": lambda: self.sbc_a_r8("L"),
                "cycles": 4,
            },
            0x9E: {
                "mnemonic": "SBC A, (HL)",
                "handler": lambda: self.sbc_a_mr("HL"),
                "cycles": 8,
            },
            0x9F: {
                "mnemonic": "SBC A, A",
                "handler": lambda: self.sbc_a_r8("A"),
                "cycles": 4,
            },
            # 0xA0 - 0xA7: AND A, r (Logical AND)
            0xA0: {
                "mnemonic": "AND A, B",
                "handler": lambda: self.and_a_r8("B"),
                "cycles": 4,
            },
            0xA1: {
                "mnemonic": "AND A, C",
                "handler": lambda: self.and_a_r8("C"),
                "cycles": 4,
            },
            0xA2: {
                "mnemonic": "AND A, D",
                "handler": lambda: self.and_a_r8("D"),
                "cycles": 4,
            },
            0xA3: {
                "mnemonic": "AND A, E",
                "handler": lambda: self.and_a_r8("E"),
                "cycles": 4,
            },
            0xA4: {
                "mnemonic": "AND A, H",
                "handler": lambda: self.and_a_r8("H"),
                "cycles": 4,
            },
            0xA5: {
                "mnemonic": "AND A, L",
                "handler": lambda: self.and_a_r8("L"),
                "cycles": 4,
            },
            0xA6: {
                "mnemonic": "AND A, (HL)",
                "handler": lambda: self.and_a_mr("HL"),
                "cycles": 8,
            },
            0xA7: {
                "mnemonic": "AND A, A",
                "handler": lambda: self.and_a_r8("A"),
                "cycles": 4,
            },
            # 0xA8 - 0xAF: XOR A, r (Logical XOR)
            0xA8: {
                "mnemonic": "XOR A, B",
                "handler": lambda: self.xor_a_r8("B"),
                "cycles": 4,
            },
            0xA9: {
                "mnemonic": "XOR A, C",
                "handler": lambda: self.xor_a_r8("C"),
                "cycles": 4,
            },
            0xAA: {
                "mnemonic": "XOR A, D",
                "handler": lambda: self.xor_a_r8("D"),
                "cycles": 4,
            },
            0xAB: {
                "mnemonic": "XOR A, E",
                "handler": lambda: self.xor_a_r8("E"),
                "cycles": 4,
            },
            0xAC: {
                "mnemonic": "XOR A, H",
                "handler": lambda: self.xor_a_r8("H"),
                "cycles": 4,
            },
            0xAD: {
                "mnemonic": "XOR A, L",
                "handler": lambda: self.xor_a_r8("L"),
                "cycles": 4,
            },
            0xAE: {
                "mnemonic": "XOR A, (HL)",
                "handler": lambda: self.xor_a_mr("HL"),
                "cycles": 8,
            },
            0xAF: {
                "mnemonic": "XOR A, A",
                "handler": lambda: self.xor_a_r8("A"),
                "cycles": 4,
            },
            # 0xB0 - 0xB7: OR A, r (Logical OR)
            0xB0: {
                "mnemonic": "OR A, B",
                "handler": lambda: self.or_a_r8("B"),
                "cycles": 4,
            },
            0xB1: {
                "mnemonic": "OR A, C",
                "handler": lambda: self.or_a_r8("C"),
                "cycles": 4,
            },
            0xB2: {
                "mnemonic": "OR A, D",
                "handler": lambda: self.or_a_r8("D"),
                "cycles": 4,
            },
            0xB3: {
                "mnemonic": "OR A, E",
                "handler": lambda: self.or_a_r8("E"),
                "cycles": 4,
            },
            0xB4: {
                "mnemonic": "OR A, H",
                "handler": lambda: self.or_a_r8("H"),
                "cycles": 4,
            },
            0xB5: {
                "mnemonic": "OR A, L",
                "handler": lambda: self.or_a_r8("L"),
                "cycles": 4,
            },
            0xB6: {
                "mnemonic": "OR A, (HL)",
                "handler": lambda: self.or_a_mr("HL"),
                "cycles": 8,
            },
            0xB7: {
                "mnemonic": "OR A, A",
                "handler": lambda: self.or_a_r8("A"),
                "cycles": 4,
            },
            # 0xB8 - 0xBF: CP A, r (Compare A with r)
            0xB8: {
                "mnemonic": "CP A, B",
                "handler": lambda: self.cp_a_r8("B"),
                "cycles": 4,
            },
            0xB9: {
                "mnemonic": "CP A, C",
                "handler": lambda: self.cp_a_r8("C"),
                "cycles": 4,
            },
            0xBA: {
                "mnemonic": "CP A, D",
                "handler": lambda: self.cp_a_r8("D"),
                "cycles": 4,
            },
            0xBB: {
                "mnemonic": "CP A, E",
                "handler": lambda: self.cp_a_r8("E"),
                "cycles": 4,
            },
            0xBC: {
                "mnemonic": "CP A, H",
                "handler": lambda: self.cp_a_r8("H"),
                "cycles": 4,
            },
            0xBD: {
                "mnemonic": "CP A, L",
                "handler": lambda: self.cp_a_r8("L"),
                "cycles": 4,
            },
            0xBE: {
                "mnemonic": "CP A, (HL)",
                "handler": lambda: self.cp_a_mr("HL"),
                "cycles": 8,
            },
            0xBF: {
                "mnemonic": "CP A, A",
                "handler": lambda: self.cp_a_r8("A"),
                "cycles": 4,
            },
            # 0xC0 - 0xCF: Conditional Return, Pop, Jump, Call, and Restart Instructions
            0xC0: {
                "mnemonic": "RET NZ",
                "handler": lambda: self.ret_cond(not self.get_flag("Z")),
                "cycles": 8,  # If returning 20; otherwise 8
            },
            0xC1: {
                "mnemonic": "POP BC",
                "handler": lambda: self.pop_r16("BC"),
                "cycles": 12,
            },
            0xC2: {
                "mnemonic": "JP NZ, a16",
                "handler": lambda: self.jp_cond(not self.get_flag("Z")),
                "cycles": 12,  # If jumping 16; otherwise 12
            },
            0xC3: {
                "mnemonic": "JP a16",
                "handler": self.jp_a16,
                "cycles": 16,
            },
            0xC4: {
                "mnemonic": "CALL NZ, a16",
                "handler": lambda: self.call_cond(not self.get_flag("Z")),
                "cycles": 12,  # If calling 24; otherwise 12
            },
            0xC5: {
                "mnemonic": "PUSH BC",
                "handler": lambda: self.push_r16("BC"),
                "cycles": 16,
            },
            0xC6: {
                "mnemonic": "ADD A, d8",
                "handler": lambda: self.add_a_d8(),
                "cycles": 8,
            },
            0xC7: {
                "mnemonic": "RST 00H",
                "handler": lambda: self.rst(0x00),
                "cycles": 16,
            },
            0xC8: {
                "mnemonic": "RET Z",
                "handler": lambda: self.ret_cond(self.get_flag("Z")),
                "cycles": 8,  # If returning 20; otherwise 8
            },
            0xC9: {
                "mnemonic": "RET",
                "handler": self.ret,
                "cycles": 16,
            },
            0xCA: {
                "mnemonic": "JP Z, a16",
                "handler": lambda: self.jp_cond(self.get_flag("Z")),
                "cycles": 12,  # If jumping 16; otherwise 12
            },
            0xCB: {
                "mnemonic": "PREFIX CB",
                "handler": self.prefix_cb,
                "cycles": 4,
            },
            0xCC: {
                "mnemonic": "CALL Z, a16",
                "handler": lambda: self.call_cond(self.get_flag("Z")),
                "cycles": 12,  # If calling 24; otherwise 12
            },
            0xCD: {
                "mnemonic": "CALL a16",
                "handler": self.call_a16,
                "cycles": 24,
            },
            0xCE: {
                "mnemonic": "ADC A, d8",
                "handler": lambda: self.adc_a_d8(),
                "cycles": 8,
            },
            0xCF: {
                "mnemonic": "RST 08H",
                "handler": lambda: self.rst(0x08),
                "cycles": 16,
            },
            # 0xD0 - 0xDF: Conditional Return, Pop, Jump, Call, and Restart Instructions
            0xD0: {
                "mnemonic": "RET NC",
                "handler": lambda: self.ret_cond(not self.get_flag("C")),
                "cycles": 8,  # If returning 20; otherwise 8
            },
            0xD1: {
                "mnemonic": "POP DE",
                "handler": lambda: self.pop_r16("DE"),
                "cycles": 12,
            },
            0xD2: {
                "mnemonic": "JP NC, a16",
                "handler": lambda: self.jp_cond(not self.get_flag("C")),
                "cycles": 12,  # If jumping 16; otherwise 12
            },
            0xD3: {
                "mnemonic": "INVALID",
                "handler": None,
                "cycles": 0,  # Invalid opcode
            },
            0xD4: {
                "mnemonic": "CALL NC, a16",
                "handler": lambda: self.call_cond(not self.get_flag("C")),
                "cycles": 12,  # If calling 24; otherwise 12
            },
            0xD5: {
                "mnemonic": "PUSH DE",
                "handler": lambda: self.push_r16("DE"),
                "cycles": 16,
            },
            0xD6: {
                "mnemonic": "SUB A, d8",
                "handler": lambda: self.sub_a_d8(),
                "cycles": 8,
            },
            0xD7: {
                "mnemonic": "RST 10H",
                "handler": lambda: self.rst(0x10),
                "cycles": 16,
            },
            0xD8: {
                "mnemonic": "RET C",
                "handler": lambda: self.ret_cond(self.get_flag("C")),
                "cycles": 8,  # If returning 20; otherwise 8
            },
            0xD9: {
                "mnemonic": "RETI",
                "handler": self.reti,
                "cycles": 16,
            },
            0xDA: {
                "mnemonic": "JP C, a16",
                "handler": lambda: self.jp_cond(self.get_flag("C")),
                "cycles": 12,  # If jumping 16; otherwise 12
            },
            0xDB: {
                "mnemonic": "INVALID",
                "handler": None,
                "cycles": 0,  # Invalid opcode
            },
            0xDC: {
                "mnemonic": "CALL C, a16",
                "handler": lambda: self.call_cond(self.get_flag("C")),
                "cycles": 12,  # If calling 24; otherwise 12
            },
            0xDD: {
                "mnemonic": "INVALID",
                "handler": None,
                "cycles": 0,  # Invalid opcode
            },
            0xDE: {
                "mnemonic": "SBC A, d8",
                "handler": lambda: self.sbc_a_d8(),
                "cycles": 8,
            },
            0xDF: {
                "mnemonic": "RST 18H",
                "handler": lambda: self.rst(0x18),
                "cycles": 16,
            },
            # 0xE0 - 0xEF: LD, POP, PUSH, and Restart Instructions
            0xE0: {
                "mnemonic": "LDH (a8), A",
                "handler": lambda: self.ldh_a8_a(),
                "cycles": 12,
            },
            0xE1: {
                "mnemonic": "POP HL",
                "handler": lambda: self.pop_r16("HL"),
                "cycles": 12,
            },
            0xE2: {
                "mnemonic": "LD (C), A",
                "handler": lambda: self.ld_c_a(),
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
                "handler": lambda: self.push_r16("HL"),
                "cycles": 16,
            },
            0xE6: {
                "mnemonic": "AND A, d8",
                "handler": lambda: self.and_a_d8(),
                "cycles": 8,
            },
            0xE7: {
                "mnemonic": "RST 20H",
                "handler": lambda: self.rst(0x20),
                "cycles": 16,
            },
            0xE8: {
                "mnemonic": "ADD SP, r8",
                "handler": lambda: self.add_sp_r8(),
                "cycles": 16,
            },
            0xE9: {
                "mnemonic": "JP (HL)",
                "handler": self.jp_hl,
                "cycles": 4,
            },
            0xEA: {
                "mnemonic": "LD (a16), A",
                "handler": lambda: self.ld_a16_a(),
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
                "handler": lambda: self.xor_a_d8(),
                "cycles": 8,
            },
            0xEF: {
                "mnemonic": "RST 28H",
                "handler": lambda: self.rst(0x28),
                "cycles": 16,
            },
            # 0xF0 - 0xFF: LD, POP, PUSH, DI/EI, and Restart Instructions
            0xF0: {
                "mnemonic": "LDH A, (a8)",
                "handler": lambda: self.ldh_a_a8(),
                "cycles": 12,
            },
            0xF1: {
                "mnemonic": "POP AF",
                "handler": lambda: self.pop_r16("AF"),
                "cycles": 12,
            },
            0xF2: {
                "mnemonic": "LD A, (C)",
                "handler": lambda: self.ld_a_c(),
                "cycles": 8,
            },
            0xF3: {
                "mnemonic": "DI",
                "handler": self.di,
                "cycles": 4,
            },
            0xF4: {
                "mnemonic": "INVALID",
                "handler": None,
                "cycles": 0,  # Invalid opcode
            },
            0xF5: {
                "mnemonic": "PUSH AF",
                "handler": lambda: self.push_r16("AF"),
                "cycles": 16,
            },
            0xF6: {
                "mnemonic": "OR A, d8",
                "handler": lambda: self.or_a_d8(),
                "cycles": 8,
            },
            0xF7: {
                "mnemonic": "RST 30H",
                "handler": lambda: self.rst(0x30),
                "cycles": 16,
            },
            0xF8: {
                "mnemonic": "LD HL, SP + r8",
                "handler": lambda: self.ld_hl_sp_r8(),
                "cycles": 12,
            },
            0xF9: {
                "mnemonic": "LD SP, HL",
                "handler": self.ld_sp_hl,
                "cycles": 8,
            },
            0xFA: {
                "mnemonic": "LD A, (a16)",
                "handler": lambda: self.ld_a_a16(),
                "cycles": 16,
            },
            0xFB: {
                "mnemonic": "EI",
                "handler": self.ei,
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
                "handler": lambda: self.cp_a_d8(),
                "cycles": 8,
            },
            0xFF: {
                "mnemonic": "RST 38H",
                "handler": lambda: self.rst(0x38),
                "cycles": 16,
            },
        }

    def get_cb_opcodes(self):
        return {
            0x00: {
                "mnemonic": "RLC B",
                "handler": lambda: self.rlc_r8("B"),
                "cycles": 8,
            },
            0x01: {
                "mnemonic": "RLC C",
                "handler": lambda: self.rlc_r8("C"),
                "cycles": 8,
            },
            0x02: {
                "mnemonic": "RLC D",
                "handler": lambda: self.rlc_r8("D"),
                "cycles": 8,
            },
            0x03: {
                "mnemonic": "RLC E",
                "handler": lambda: self.rlc_r8("E"),
                "cycles": 8,
            },
            0x04: {
                "mnemonic": "RLC H",
                "handler": lambda: self.rlc_r8("H"),
                "cycles": 8,
            },
            0x05: {
                "mnemonic": "RLC L",
                "handler": lambda: self.rlc_r8("L"),
                "cycles": 8,
            },
            0x06: {
                "mnemonic": "RLC (HL)",
                "handler": lambda: self.rlc_hl(),
                "cycles": 16,
            },
            0x07: {
                "mnemonic": "RLC A",
                "handler": lambda: self.rlc_r8("A"),
                "cycles": 8,
            },
            0x08: {
                "mnemonic": "RRC B",
                "handler": lambda: self.rrc_r8("B"),
                "cycles": 8,
            },
            0x09: {
                "mnemonic": "RRC C",
                "handler": lambda: self.rrc_r8("C"),
                "cycles": 8,
            },
            0x0A: {
                "mnemonic": "RRC D",
                "handler": lambda: self.rrc_r8("D"),
                "cycles": 8,
            },
            0x0B: {
                "mnemonic": "RRC E",
                "handler": lambda: self.rrc_r8("E"),
                "cycles": 8,
            },
            0x0C: {
                "mnemonic": "RRC H",
                "handler": lambda: self.rrc_r8("H"),
                "cycles": 8,
            },
            0x0D: {
                "mnemonic": "RRC L",
                "handler": lambda: self.rrc_r8("L"),
                "cycles": 8,
            },
            0x0E: {
                "mnemonic": "RRC (HL)",
                "handler": lambda: self.rrc_hl(),
                "cycles": 16,
            },
            0x0F: {
                "mnemonic": "RRC A",
                "handler": lambda: self.rrc_r8("A"),
                "cycles": 8,
            },
            0x10: {
                "mnemonic": "RL B",
                "handler": lambda: self.rl_r8("B"),
                "cycles": 8,
            },
            0x11: {
                "mnemonic": "RL C",
                "handler": lambda: self.rl_r8("C"),
                "cycles": 8,
            },
            0x12: {
                "mnemonic": "RL D",
                "handler": lambda: self.rl_r8("D"),
                "cycles": 8,
            },
            0x13: {
                "mnemonic": "RL E",
                "handler": lambda: self.rl_r8("E"),
                "cycles": 8,
            },
            0x14: {
                "mnemonic": "RL H",
                "handler": lambda: self.rl_r8("H"),
                "cycles": 8,
            },
            0x15: {
                "mnemonic": "RL L",
                "handler": lambda: self.rl_r8("L"),
                "cycles": 8,
            },
            0x16: {
                "mnemonic": "RL (HL)",
                "handler": lambda: self.rl_hl(),
                "cycles": 16,
            },
            0x17: {
                "mnemonic": "RL A",
                "handler": lambda: self.rl_r8("A"),
                "cycles": 8,
            },
            0x18: {
                "mnemonic": "RR B",
                "handler": lambda: self.rr_r8("B"),
                "cycles": 8,
            },
            0x19: {
                "mnemonic": "RR C",
                "handler": lambda: self.rr_r8("C"),
                "cycles": 8,
            },
            0x1A: {
                "mnemonic": "RR D",
                "handler": lambda: self.rr_r8("D"),
                "cycles": 8,
            },
            0x1B: {
                "mnemonic": "RR E",
                "handler": lambda: self.rr_r8("E"),
                "cycles": 8,
            },
            0x1C: {
                "mnemonic": "RR H",
                "handler": lambda: self.rr_r8("H"),
                "cycles": 8,
            },
            0x1D: {
                "mnemonic": "RR L",
                "handler": lambda: self.rr_r8("L"),
                "cycles": 8,
            },
            0x1E: {
                "mnemonic": "RR (HL)",
                "handler": lambda: self.rr_hl(),
                "cycles": 16,
            },
            0x1F: {
                "mnemonic": "RR A",
                "handler": lambda: self.rr_r8("A"),
                "cycles": 8,
            },
            0x20: {
                "mnemonic": "SLA B",
                "handler": lambda: self.sla_r8("B"),
                "cycles": 8,
            },
            0x21: {
                "mnemonic": "SLA C",
                "handler": lambda: self.sla_r8("C"),
                "cycles": 8,
            },
            0x22: {
                "mnemonic": "SLA D",
                "handler": lambda: self.sla_r8("D"),
                "cycles": 8,
            },
            0x23: {
                "mnemonic": "SLA E",
                "handler": lambda: self.sla_r8("E"),
                "cycles": 8,
            },
            0x24: {
                "mnemonic": "SLA H",
                "handler": lambda: self.sla_r8("H"),
                "cycles": 8,
            },
            0x25: {
                "mnemonic": "SLA L",
                "handler": lambda: self.sla_r8("L"),
                "cycles": 8,
            },
            0x26: {
                "mnemonic": "SLA (HL)",
                "handler": lambda: self.sla_hl(),
                "cycles": 16,
            },
            0x27: {
                "mnemonic": "SLA A",
                "handler": lambda: self.sla_r8("A"),
                "cycles": 8,
            },
            0x28: {
                "mnemonic": "SRA B",
                "handler": lambda: self.sra_r8("B"),
                "cycles": 8,
            },
            0x29: {
                "mnemonic": "SRA C",
                "handler": lambda: self.sra_r8("C"),
                "cycles": 8,
            },
            0x2A: {
                "mnemonic": "SRA D",
                "handler": lambda: self.sra_r8("D"),
                "cycles": 8,
            },
            0x2B: {
                "mnemonic": "SRA E",
                "handler": lambda: self.sra_r8("E"),
                "cycles": 8,
            },
            0x2C: {
                "mnemonic": "SRA H",
                "handler": lambda: self.sra_r8("H"),
                "cycles": 8,
            },
            0x2D: {
                "mnemonic": "SRA L",
                "handler": lambda: self.sra_r8("L"),
                "cycles": 8,
            },
            0x2E: {
                "mnemonic": "SRA (HL)",
                "handler": lambda: self.sra_hl(),
                "cycles": 16,
            },
            0x2F: {
                "mnemonic": "SRA A",
                "handler": lambda: self.sra_r8("A"),
                "cycles": 8,
            },
            0x30: {
                "mnemonic": "SWAP B",
                "handler": lambda: self.swap_r8("B"),
                "cycles": 8,
            },
            0x31: {
                "mnemonic": "SWAP C",
                "handler": lambda: self.swap_r8("C"),
                "cycles": 8,
            },
            0x32: {
                "mnemonic": "SWAP D",
                "handler": lambda: self.swap_r8("D"),
                "cycles": 8,
            },
            0x33: {
                "mnemonic": "SWAP E",
                "handler": lambda: self.swap_r8("E"),
                "cycles": 8,
            },
            0x34: {
                "mnemonic": "SWAP H",
                "handler": lambda: self.swap_r8("H"),
                "cycles": 8,
            },
            0x35: {
                "mnemonic": "SWAP L",
                "handler": lambda: self.swap_r8("L"),
                "cycles": 8,
            },
            0x36: {
                "mnemonic": "SWAP (HL)",
                "handler": lambda: self.swap_hl(),
                "cycles": 16,
            },
            0x37: {
                "mnemonic": "SWAP A",
                "handler": lambda: self.swap_r8("A"),
                "cycles": 8,
            },
            0x38: {
                "mnemonic": "SRL B",
                "handler": lambda: self.srl_r8("B"),
                "cycles": 8,
            },
            0x39: {
                "mnemonic": "SRL C",
                "handler": lambda: self.srl_r8("C"),
                "cycles": 8,
            },
            0x3A: {
                "mnemonic": "SRL D",
                "handler": lambda: self.srl_r8("D"),
                "cycles": 8,
            },
            0x3B: {
                "mnemonic": "SRL E",
                "handler": lambda: self.srl_r8("E"),
                "cycles": 8,
            },
            0x3C: {
                "mnemonic": "SRL H",
                "handler": lambda: self.srl_r8("H"),
                "cycles": 8,
            },
            0x3D: {
                "mnemonic": "SRL L",
                "handler": lambda: self.srl_r8("L"),
                "cycles": 8,
            },
            0x3E: {
                "mnemonic": "SRL (HL)",
                "handler": lambda: self.srl_hl(),
                "cycles": 16,
            },
            0x3F: {
                "mnemonic": "SRL A",
                "handler": lambda: self.srl_r8("A"),
                "cycles": 8,
            },
            0x40: {
                "mnemonic": "BIT 0, B",
                "handler": lambda: self.bit_r8(0, "B"),
                "cycles": 8,
            },
            0x41: {
                "mnemonic": "BIT 0, C",
                "handler": lambda: self.bit_r8(0, "C"),
                "cycles": 8,
            },
            0x42: {
                "mnemonic": "BIT 0, D",
                "handler": lambda: self.bit_r8(0, "D"),
                "cycles": 8,
            },
            0x43: {
                "mnemonic": "BIT 0, E",
                "handler": lambda: self.bit_r8(0, "E"),
                "cycles": 8,
            },
            0x44: {
                "mnemonic": "BIT 0, H",
                "handler": lambda: self.bit_r8(0, "H"),
                "cycles": 8,
            },
            0x45: {
                "mnemonic": "BIT 0, L",
                "handler": lambda: self.bit_r8(0, "L"),
                "cycles": 8,
            },
            0x46: {
                "mnemonic": "BIT 0, (HL)",
                "handler": lambda: self.bit_hl(0),
                "cycles": 12,
            },
            0x47: {
                "mnemonic": "BIT 0, A",
                "handler": lambda: self.bit_r8(0, "A"),
                "cycles": 8,
            },
            0x48: {
                "mnemonic": "BIT 1, B",
                "handler": lambda: self.bit_r8(1, "B"),
                "cycles": 8,
            },
            0x49: {
                "mnemonic": "BIT 1, C",
                "handler": lambda: self.bit_r8(1, "C"),
                "cycles": 8,
            },
            0x4A: {
                "mnemonic": "BIT 1, D",
                "handler": lambda: self.bit_r8(1, "D"),
                "cycles": 8,
            },
            0x4B: {
                "mnemonic": "BIT 1, E",
                "handler": lambda: self.bit_r8(1, "E"),
                "cycles": 8,
            },
            0x4C: {
                "mnemonic": "BIT 1, H",
                "handler": lambda: self.bit_r8(1, "H"),
                "cycles": 8,
            },
            0x4D: {
                "mnemonic": "BIT 1, L",
                "handler": lambda: self.bit_r8(1, "L"),
                "cycles": 8,
            },
            0x4E: {
                "mnemonic": "BIT 1, (HL)",
                "handler": lambda: self.bit_hl(1),
                "cycles": 12,
            },
            0x4F: {
                "mnemonic": "BIT 1, A",
                "handler": lambda: self.bit_r8(1, "A"),
                "cycles": 8,
            },
            0x50: {
                "mnemonic": "BIT 2, B",
                "handler": lambda: self.bit_r8(2, "B"),
                "cycles": 8,
            },
            0x51: {
                "mnemonic": "BIT 2, C",
                "handler": lambda: self.bit_r8(2, "C"),
                "cycles": 8,
            },
            0x52: {
                "mnemonic": "BIT 2, D",
                "handler": lambda: self.bit_r8(2, "D"),
                "cycles": 8,
            },
            0x53: {
                "mnemonic": "BIT 2, E",
                "handler": lambda: self.bit_r8(2, "E"),
                "cycles": 8,
            },
            0x54: {
                "mnemonic": "BIT 2, H",
                "handler": lambda: self.bit_r8(2, "H"),
                "cycles": 8,
            },
            0x55: {
                "mnemonic": "BIT 2, L",
                "handler": lambda: self.bit_r8(2, "L"),
                "cycles": 8,
            },
            0x56: {
                "mnemonic": "BIT 2, (HL)",
                "handler": lambda: self.bit_hl(2),
                "cycles": 12,
            },
            0x57: {
                "mnemonic": "BIT 2, A",
                "handler": lambda: self.bit_r8(2, "A"),
                "cycles": 8,
            },
            0x58: {
                "mnemonic": "BIT 3, B",
                "handler": lambda: self.bit_r8(3, "B"),
                "cycles": 8,
            },
            0x59: {
                "mnemonic": "BIT 3, C",
                "handler": lambda: self.bit_r8(3, "C"),
                "cycles": 8,
            },
            0x5A: {
                "mnemonic": "BIT 3, D",
                "handler": lambda: self.bit_r8(3, "D"),
                "cycles": 8,
            },
            0x5B: {
                "mnemonic": "BIT 3, E",
                "handler": lambda: self.bit_r8(3, "E"),
                "cycles": 8,
            },
            0x5C: {
                "mnemonic": "BIT 3, H",
                "handler": lambda: self.bit_r8(3, "H"),
                "cycles": 8,
            },
            0x5D: {
                "mnemonic": "BIT 3, L",
                "handler": lambda: self.bit_r8(3, "L"),
                "cycles": 8,
            },
            0x5E: {
                "mnemonic": "BIT 3, (HL)",
                "handler": lambda: self.bit_hl(3),
                "cycles": 12,
            },
            0x5F: {
                "mnemonic": "BIT 3, A",
                "handler": lambda: self.bit_r8(3, "A"),
                "cycles": 8,
            },
            0x60: {
                "mnemonic": "BIT 4, B",
                "handler": lambda: self.bit_r8(4, "B"),
                "cycles": 8,
            },
            0x61: {
                "mnemonic": "BIT 4, C",
                "handler": lambda: self.bit_r8(4, "C"),
                "cycles": 8,
            },
            0x62: {
                "mnemonic": "BIT 4, D",
                "handler": lambda: self.bit_r8(4, "D"),
                "cycles": 8,
            },
            0x63: {
                "mnemonic": "BIT 4, E",
                "handler": lambda: self.bit_r8(4, "E"),
                "cycles": 8,
            },
            0x64: {
                "mnemonic": "BIT 4, H",
                "handler": lambda: self.bit_r8(4, "H"),
                "cycles": 8,
            },
            0x65: {
                "mnemonic": "BIT 4, L",
                "handler": lambda: self.bit_r8(4, "L"),
                "cycles": 8,
            },
            0x66: {
                "mnemonic": "BIT 4, (HL)",
                "handler": lambda: self.bit_hl(4),
                "cycles": 12,
            },
            0x67: {
                "mnemonic": "BIT 4, A",
                "handler": lambda: self.bit_r8(4, "A"),
                "cycles": 8,
            },
            0x68: {
                "mnemonic": "BIT 5, B",
                "handler": lambda: self.bit_r8(5, "B"),
                "cycles": 8,
            },
            0x69: {
                "mnemonic": "BIT 5, C",
                "handler": lambda: self.bit_r8(5, "C"),
                "cycles": 8,
            },
            0x6A: {
                "mnemonic": "BIT 5, D",
                "handler": lambda: self.bit_r8(5, "D"),
                "cycles": 8,
            },
            0x6B: {
                "mnemonic": "BIT 5, E",
                "handler": lambda: self.bit_r8(5, "E"),
                "cycles": 8,
            },
            0x6C: {
                "mnemonic": "BIT 5, H",
                "handler": lambda: self.bit_r8(5, "H"),
                "cycles": 8,
            },
            0x6D: {
                "mnemonic": "BIT 5, L",
                "handler": lambda: self.bit_r8(5, "L"),
                "cycles": 8,
            },
            0x6E: {
                "mnemonic": "BIT 5, (HL)",
                "handler": lambda: self.bit_hl(5),
                "cycles": 12,
            },
            0x6F: {
                "mnemonic": "BIT 5, A",
                "handler": lambda: self.bit_r8(5, "A"),
                "cycles": 8,
            },
            0x70: {
                "mnemonic": "BIT 6, B",
                "handler": lambda: self.bit_r8(6, "B"),
                "cycles": 8,
            },
            0x71: {
                "mnemonic": "BIT 6, C",
                "handler": lambda: self.bit_r8(6, "C"),
                "cycles": 8,
            },
            0x72: {
                "mnemonic": "BIT 6, D",
                "handler": lambda: self.bit_r8(6, "D"),
                "cycles": 8,
            },
            0x73: {
                "mnemonic": "BIT 6, E",
                "handler": lambda: self.bit_r8(6, "E"),
                "cycles": 8,
            },
            0x74: {
                "mnemonic": "BIT 6, H",
                "handler": lambda: self.bit_r8(6, "H"),
                "cycles": 8,
            },
            0x75: {
                "mnemonic": "BIT 6, L",
                "handler": lambda: self.bit_r8(6, "L"),
                "cycles": 8,
            },
            0x76: {
                "mnemonic": "BIT 6, (HL)",
                "handler": lambda: self.bit_hl(6),
                "cycles": 12,
            },
            0x77: {
                "mnemonic": "BIT 6, A",
                "handler": lambda: self.bit_r8(6, "A"),
                "cycles": 8,
            },
            0x78: {
                "mnemonic": "BIT 7, B",
                "handler": lambda: self.bit_r8(7, "B"),
                "cycles": 8,
            },
            0x79: {
                "mnemonic": "BIT 7, C",
                "handler": lambda: self.bit_r8(7, "C"),
                "cycles": 8,
            },
            0x7A: {
                "mnemonic": "BIT 7, D",
                "handler": lambda: self.bit_r8(7, "D"),
                "cycles": 8,
            },
            0x7B: {
                "mnemonic": "BIT 7, E",
                "handler": lambda: self.bit_r8(7, "E"),
                "cycles": 8,
            },
            0x7C: {
                "mnemonic": "BIT 7, H",
                "handler": lambda: self.bit_r8(7, "H"),
                "cycles": 8,
            },
            0x7D: {
                "mnemonic": "BIT 7, L",
                "handler": lambda: self.bit_r8(7, "L"),
                "cycles": 8,
            },
            0x7E: {
                "mnemonic": "BIT 7, (HL)",
                "handler": lambda: self.bit_hl(7),
                "cycles": 12,
            },
            0x7F: {
                "mnemonic": "BIT 7, A",
                "handler": lambda: self.bit_r8(7, "A"),
                "cycles": 8,
            },
            0x80: {
                "mnemonic": "RES 0, B",
                "handler": lambda: self.res_r8(0, "B"),
                "cycles": 8,
            },
            0x81: {
                "mnemonic": "RES 0, C",
                "handler": lambda: self.res_r8(0, "C"),
                "cycles": 8,
            },
            0x82: {
                "mnemonic": "RES 0, D",
                "handler": lambda: self.res_r8(0, "D"),
                "cycles": 8,
            },
            0x83: {
                "mnemonic": "RES 0, E",
                "handler": lambda: self.res_r8(0, "E"),
                "cycles": 8,
            },
            0x84: {
                "mnemonic": "RES 0, H",
                "handler": lambda: self.res_r8(0, "H"),
                "cycles": 8,
            },
            0x85: {
                "mnemonic": "RES 0, L",
                "handler": lambda: self.res_r8(0, "L"),
                "cycles": 8,
            },
            0x86: {
                "mnemonic": "RES 0, (HL)",
                "handler": lambda: self.res_hl(0),
                "cycles": 16,
            },
            0x87: {
                "mnemonic": "RES 0, A",
                "handler": lambda: self.res_r8(0, "A"),
                "cycles": 8,
            },
            0x88: {
                "mnemonic": "RES 1, B",
                "handler": lambda: self.res_r8(1, "B"),
                "cycles": 8,
            },
            0x89: {
                "mnemonic": "RES 1, C",
                "handler": lambda: self.res_r8(1, "C"),
                "cycles": 8,
            },
            0x8A: {
                "mnemonic": "RES 1, D",
                "handler": lambda: self.res_r8(1, "D"),
                "cycles": 8,
            },
            0x8B: {
                "mnemonic": "RES 1, E",
                "handler": lambda: self.res_r8(1, "E"),
                "cycles": 8,
            },
            0x8C: {
                "mnemonic": "RES 1, H",
                "handler": lambda: self.res_r8(1, "H"),
                "cycles": 8,
            },
            0x8D: {
                "mnemonic": "RES 1, L",
                "handler": lambda: self.res_r8(1, "L"),
                "cycles": 8,
            },
            0x8E: {
                "mnemonic": "RES 1, (HL)",
                "handler": lambda: self.res_hl(1),
                "cycles": 16,
            },
            0x8F: {
                "mnemonic": "RES 1, A",
                "handler": lambda: self.res_r8(1, "A"),
                "cycles": 8,
            },
            0x90: {
                "mnemonic": "RES 2, B",
                "handler": lambda: self.res_r8(2, "B"),
                "cycles": 8,
            },
            0x91: {
                "mnemonic": "RES 2, C",
                "handler": lambda: self.res_r8(2, "C"),
                "cycles": 8,
            },
            0x92: {
                "mnemonic": "RES 2, D",
                "handler": lambda: self.res_r8(2, "D"),
                "cycles": 8,
            },
            0x93: {
                "mnemonic": "RES 2, E",
                "handler": lambda: self.res_r8(2, "E"),
                "cycles": 8,
            },
            0x94: {
                "mnemonic": "RES 2, H",
                "handler": lambda: self.res_r8(2, "H"),
                "cycles": 8,
            },
            0x95: {
                "mnemonic": "RES 2, L",
                "handler": lambda: self.res_r8(2, "L"),
                "cycles": 8,
            },
            0x96: {
                "mnemonic": "RES 2, (HL)",
                "handler": lambda: self.res_hl(2),
                "cycles": 16,
            },
            0x97: {
                "mnemonic": "RES 2, A",
                "handler": lambda: self.res_r8(2, "A"),
                "cycles": 8,
            },
            0x98: {
                "mnemonic": "RES 3, B",
                "handler": lambda: self.res_r8(3, "B"),
                "cycles": 8,
            },
            0x99: {
                "mnemonic": "RES 3, C",
                "handler": lambda: self.res_r8(3, "C"),
                "cycles": 8,
            },
            0x9A: {
                "mnemonic": "RES 3, D",
                "handler": lambda: self.res_r8(3, "D"),
                "cycles": 8,
            },
            0x9B: {
                "mnemonic": "RES 3, E",
                "handler": lambda: self.res_r8(3, "E"),
                "cycles": 8,
            },
            0x9C: {
                "mnemonic": "RES 3, H",
                "handler": lambda: self.res_r8(3, "H"),
                "cycles": 8,
            },
            0x9D: {
                "mnemonic": "RES 3, L",
                "handler": lambda: self.res_r8(3, "L"),
                "cycles": 8,
            },
            0x9E: {
                "mnemonic": "RES 3, (HL)",
                "handler": lambda: self.res_hl(3),
                "cycles": 16,
            },
            0x9F: {
                "mnemonic": "RES 3, A",
                "handler": lambda: self.res_r8(3, "A"),
                "cycles": 8,
            },
            0xA0: {
                "mnemonic": "RES 4, B",
                "handler": lambda: self.res_r8(4, "B"),
                "cycles": 8,
            },
            0xA1: {
                "mnemonic": "RES 4, C",
                "handler": lambda: self.res_r8(4, "C"),
                "cycles": 8,
            },
            0xA2: {
                "mnemonic": "RES 4, D",
                "handler": lambda: self.res_r8(4, "D"),
                "cycles": 8,
            },
            0xA3: {
                "mnemonic": "RES 4, E",
                "handler": lambda: self.res_r8(4, "E"),
                "cycles": 8,
            },
            0xA4: {
                "mnemonic": "RES 4, H",
                "handler": lambda: self.res_r8(4, "H"),
                "cycles": 8,
            },
            0xA5: {
                "mnemonic": "RES 4, L",
                "handler": lambda: self.res_r8(4, "L"),
                "cycles": 8,
            },
            0xA6: {
                "mnemonic": "RES 4, (HL)",
                "handler": lambda: self.res_hl(4),
                "cycles": 16,
            },
            0xA7: {
                "mnemonic": "RES 4, A",
                "handler": lambda: self.res_r8(4, "A"),
                "cycles": 8,
            },
            0xA8: {
                "mnemonic": "RES 5, B",
                "handler": lambda: self.res_r8(5, "B"),
                "cycles": 8,
            },
            0xA9: {
                "mnemonic": "RES 5, C",
                "handler": lambda: self.res_r8(5, "C"),
                "cycles": 8,
            },
            0xAA: {
                "mnemonic": "RES 5, D",
                "handler": lambda: self.res_r8(5, "D"),
                "cycles": 8,
            },
            0xAB: {
                "mnemonic": "RES 5, E",
                "handler": lambda: self.res_r8(5, "E"),
                "cycles": 8,
            },
            0xAC: {
                "mnemonic": "RES 5, H",
                "handler": lambda: self.res_r8(5, "H"),
                "cycles": 8,
            },
            0xAD: {
                "mnemonic": "RES 5, L",
                "handler": lambda: self.res_r8(5, "L"),
                "cycles": 8,
            },
            0xAE: {
                "mnemonic": "RES 5, (HL)",
                "handler": lambda: self.res_hl(5),
                "cycles": 16,
            },
            0xAF: {
                "mnemonic": "RES 5, A",
                "handler": lambda: self.res_r8(5, "A"),
                "cycles": 8,
            },
            0xB0: {
                "mnemonic": "RES 6, B",
                "handler": lambda: self.res_r8(6, "B"),
                "cycles": 8,
            },
            0xB1: {
                "mnemonic": "RES 6, C",
                "handler": lambda: self.res_r8(6, "C"),
                "cycles": 8,
            },
            0xB2: {
                "mnemonic": "RES 6, D",
                "handler": lambda: self.res_r8(6, "D"),
                "cycles": 8,
            },
            0xB3: {
                "mnemonic": "RES 6, E",
                "handler": lambda: self.res_r8(6, "E"),
                "cycles": 8,
            },
            0xB4: {
                "mnemonic": "RES 6, H",
                "handler": lambda: self.res_r8(6, "H"),
                "cycles": 8,
            },
            0xB5: {
                "mnemonic": "RES 6, L",
                "handler": lambda: self.res_r8(6, "L"),
                "cycles": 8,
            },
            0xB6: {
                "mnemonic": "RES 6, (HL)",
                "handler": lambda: self.res_hl(6),
                "cycles": 16,
            },
            0xB7: {
                "mnemonic": "RES 6, A",
                "handler": lambda: self.res_r8(6, "A"),
                "cycles": 8,
            },
            0xB8: {
                "mnemonic": "RES 7, B",
                "handler": lambda: self.res_r8(7, "B"),
                "cycles": 8,
            },
            0xB9: {
                "mnemonic": "RES 7, C",
                "handler": lambda: self.res_r8(7, "C"),
                "cycles": 8,
            },
            0xBA: {
                "mnemonic": "RES 7, D",
                "handler": lambda: self.res_r8(7, "D"),
                "cycles": 8,
            },
            0xBB: {
                "mnemonic": "RES 7, E",
                "handler": lambda: self.res_r8(7, "E"),
                "cycles": 8,
            },
            0xBC: {
                "mnemonic": "RES 7, H",
                "handler": lambda: self.res_r8(7, "H"),
                "cycles": 8,
            },
            0xBD: {
                "mnemonic": "RES 7, L",
                "handler": lambda: self.res_r8(7, "L"),
                "cycles": 8,
            },
            0xBE: {
                "mnemonic": "RES 7, (HL)",
                "handler": lambda: self.res_hl(7),
                "cycles": 16,
            },
            0xBF: {
                "mnemonic": "RES 7, A",
                "handler": lambda: self.res_r8(7, "A"),
                "cycles": 8,
            },
            0xC0: {
                "mnemonic": "SET 0, B",
                "handler": lambda: self.set_r8(0, "B"),
                "cycles": 8,
            },
            0xC1: {
                "mnemonic": "SET 0, C",
                "handler": lambda: self.set_r8(0, "C"),
                "cycles": 8,
            },
            0xC2: {
                "mnemonic": "SET 0, D",
                "handler": lambda: self.set_r8(0, "D"),
                "cycles": 8,
            },
            0xC3: {
                "mnemonic": "SET 0, E",
                "handler": lambda: self.set_r8(0, "E"),
                "cycles": 8,
            },
            0xC4: {
                "mnemonic": "SET 0, H",
                "handler": lambda: self.set_r8(0, "H"),
                "cycles": 8,
            },
            0xC5: {
                "mnemonic": "SET 0, L",
                "handler": lambda: self.set_r8(0, "L"),
                "cycles": 8,
            },
            0xC6: {
                "mnemonic": "SET 0, (HL)",
                "handler": lambda: self.set_hl(0),
                "cycles": 16,
            },
            0xC7: {
                "mnemonic": "SET 0, A",
                "handler": lambda: self.set_r8(0, "A"),
                "cycles": 8,
            },
            0xC8: {
                "mnemonic": "SET 1, B",
                "handler": lambda: self.set_r8(1, "B"),
                "cycles": 8,
            },
            0xC9: {
                "mnemonic": "SET 1, C",
                "handler": lambda: self.set_r8(1, "C"),
                "cycles": 8,
            },
            0xCA: {
                "mnemonic": "SET 1, D",
                "handler": lambda: self.set_r8(1, "D"),
                "cycles": 8,
            },
            0xCB: {
                "mnemonic": "SET 1, E",
                "handler": lambda: self.set_r8(1, "E"),
                "cycles": 8,
            },
            0xCC: {
                "mnemonic": "SET 1, H",
                "handler": lambda: self.set_r8(1, "H"),
                "cycles": 8,
            },
            0xCD: {
                "mnemonic": "SET 1, L",
                "handler": lambda: self.set_r8(1, "L"),
                "cycles": 8,
            },
            0xCE: {
                "mnemonic": "SET 1, (HL)",
                "handler": lambda: self.set_hl(1),
                "cycles": 16,
            },
            0xCF: {
                "mnemonic": "SET 1, A",
                "handler": lambda: self.set_r8(1, "A"),
                "cycles": 8,
            },
            0xD0: {
                "mnemonic": "SET 2, B",
                "handler": lambda: self.set_r8(2, "B"),
                "cycles": 8,
            },
            0xD1: {
                "mnemonic": "SET 2, C",
                "handler": lambda: self.set_r8(2, "C"),
                "cycles": 8,
            },
            0xD2: {
                "mnemonic": "SET 2, D",
                "handler": lambda: self.set_r8(2, "D"),
                "cycles": 8,
            },
            0xD3: {
                "mnemonic": "SET 2, E",
                "handler": lambda: self.set_r8(2, "E"),
                "cycles": 8,
            },
            0xD4: {
                "mnemonic": "SET 2, H",
                "handler": lambda: self.set_r8(2, "H"),
                "cycles": 8,
            },
            0xD5: {
                "mnemonic": "SET 2, L",
                "handler": lambda: self.set_r8(2, "L"),
                "cycles": 8,
            },
            0xD6: {
                "mnemonic": "SET 2, (HL)",
                "handler": lambda: self.set_hl(2),
                "cycles": 16,
            },
            0xD7: {
                "mnemonic": "SET 2, A",
                "handler": lambda: self.set_r8(2, "A"),
                "cycles": 8,
            },
            0xD8: {
                "mnemonic": "SET 3, B",
                "handler": lambda: self.set_r8(3, "B"),
                "cycles": 8,
            },
            0xD9: {
                "mnemonic": "SET 3, C",
                "handler": lambda: self.set_r8(3, "C"),
                "cycles": 8,
            },
            0xDA: {
                "mnemonic": "SET 3, D",
                "handler": lambda: self.set_r8(3, "D"),
                "cycles": 8,
            },
            0xDB: {
                "mnemonic": "SET 3, E",
                "handler": lambda: self.set_r8(3, "E"),
                "cycles": 8,
            },
            0xDC: {
                "mnemonic": "SET 3, H",
                "handler": lambda: self.set_r8(3, "H"),
                "cycles": 8,
            },
            0xDD: {
                "mnemonic": "SET 3, L",
                "handler": lambda: self.set_r8(3, "L"),
                "cycles": 8,
            },
            0xDE: {
                "mnemonic": "SET 3, (HL)",
                "handler": lambda: self.set_hl(3),
                "cycles": 16,
            },
            0xDF: {
                "mnemonic": "SET 3, A",
                "handler": lambda: self.set_r8(3, "A"),
                "cycles": 8,
            },
            0xE0: {
                "mnemonic": "SET 4, B",
                "handler": lambda: self.set_r8(4, "B"),
                "cycles": 8,
            },
            0xE1: {
                "mnemonic": "SET 4, C",
                "handler": lambda: self.set_r8(4, "C"),
                "cycles": 8,
            },
            0xE2: {
                "mnemonic": "SET 4, D",
                "handler": lambda: self.set_r8(4, "D"),
                "cycles": 8,
            },
            0xE3: {
                "mnemonic": "SET 4, E",
                "handler": lambda: self.set_r8(4, "E"),
                "cycles": 8,
            },
            0xE4: {
                "mnemonic": "SET 4, H",
                "handler": lambda: self.set_r8(4, "H"),
                "cycles": 8,
            },
            0xE5: {
                "mnemonic": "SET 4, L",
                "handler": lambda: self.set_r8(4, "L"),
                "cycles": 8,
            },
            0xE6: {
                "mnemonic": "SET 4, (HL)",
                "handler": lambda: self.set_hl(4),
                "cycles": 16,
            },
            0xE7: {
                "mnemonic": "SET 4, A",
                "handler": lambda: self.set_r8(4, "A"),
                "cycles": 8,
            },
            0xE8: {
                "mnemonic": "SET 5, B",
                "handler": lambda: self.set_r8(5, "B"),
                "cycles": 8,
            },
            0xE9: {
                "mnemonic": "SET 5, C",
                "handler": lambda: self.set_r8(5, "C"),
                "cycles": 8,
            },
            0xEA: {
                "mnemonic": "SET 5, D",
                "handler": lambda: self.set_r8(5, "D"),
                "cycles": 8,
            },
            0xEB: {
                "mnemonic": "SET 5, E",
                "handler": lambda: self.set_r8(5, "E"),
                "cycles": 8,
            },
            0xEC: {
                "mnemonic": "SET 5, H",
                "handler": lambda: self.set_r8(5, "H"),
                "cycles": 8,
            },
            0xED: {
                "mnemonic": "SET 5, L",
                "handler": lambda: self.set_r8(5, "L"),
                "cycles": 8,
            },
            0xEE: {
                "mnemonic": "SET 5, (HL)",
                "handler": lambda: self.set_hl(5),
                "cycles": 16,
            },
            0xEF: {
                "mnemonic": "SET 5, A",
                "handler": lambda: self.set_r8(5, "A"),
                "cycles": 8,
            },
            0xF0: {
                "mnemonic": "SET 6, B",
                "handler": lambda: self.set_r8(6, "B"),
                "cycles": 8,
            },
            0xF1: {
                "mnemonic": "SET 6, C",
                "handler": lambda: self.set_r8(6, "C"),
                "cycles": 8,
            },
            0xF2: {
                "mnemonic": "SET 6, D",
                "handler": lambda: self.set_r8(6, "D"),
                "cycles": 8,
            },
            0xF3: {
                "mnemonic": "SET 6, E",
                "handler": lambda: self.set_r8(6, "E"),
                "cycles": 8,
            },
            0xF4: {
                "mnemonic": "SET 6, H",
                "handler": lambda: self.set_r8(6, "H"),
                "cycles": 8,
            },
            0xF5: {
                "mnemonic": "SET 6, L",
                "handler": lambda: self.set_r8(6, "L"),
                "cycles": 8,
            },
            0xF6: {
                "mnemonic": "SET 6, (HL)",
                "handler": lambda: self.set_hl(6),
                "cycles": 16,
            },
            0xF7: {
                "mnemonic": "SET 6, A",
                "handler": lambda: self.set_r8(6, "A"),
                "cycles": 8,
            },
            0xF8: {
                "mnemonic": "SET 7, B",
                "handler": lambda: self.set_r8(7, "B"),
                "cycles": 8,
            },
            0xF9: {
                "mnemonic": "SET 7, C",
                "handler": lambda: self.set_r8(7, "C"),
                "cycles": 8,
            },
            0xFA: {
                "mnemonic": "SET 7, D",
                "handler": lambda: self.set_r8(7, "D"),
                "cycles": 8,
            },
            0xFB: {
                "mnemonic": "SET 7, E",
                "handler": lambda: self.set_r8(7, "E"),
                "cycles": 8,
            },
            0xFC: {
                "mnemonic": "SET 7, H",
                "handler": lambda: self.set_r8(7, "H"),
                "cycles": 8,
            },
            0xFD: {
                "mnemonic": "SET 7, L",
                "handler": lambda: self.set_r8(7, "L"),
                "cycles": 8,
            },
            0xFE: {
                "mnemonic": "SET 7, (HL)",
                "handler": lambda: self.set_hl(7),
                "cycles": 16,
            },
            0xFF: {
                "mnemonic": "SET 7, A",
                "handler": lambda: self.set_r8(7, "A"),
                "cycles": 8,
            },
        }
