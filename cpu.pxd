import cython
from timer cimport Timer

cdef class CPU:
    cdef public bus
    cdef Timer timer
    cdef public dict[str, int] registers
    cdef public long long clock_cycles
    cdef bint running
    cdef public bint int_master_enabled
    cdef public bint enabling_ime
    cdef public bint halted
    cdef public int int_flags
    cdef public int ie_register
    cdef dict[int, dict[str, Any]] opcodes
    cdef dict[int, dict[str, Any]] cb_opcodes
    cdef pre_time

    cpdef void update_flags(self, int z, int n, int h, int c)

    @cython.locals(flag_map=dict[str, int])
    cdef int get_flag(self, str flag)

    cdef int get_HL(self)

    cpdef void cpu_request_interrupt(self, int interrupt_type)

    cdef void int_handle(self, int address)

    cdef bint int_check(self, int address, int interrupt_type)

    cpdef void cpu_handle_interrupts(self)

    cpdef void emu_tick(self, int cycles)

    @cython.locals(pc=str, opcode=int, instr=dict[str, Any], pre_time=object, curr_time=object)
    cpdef public void step(self)

    @cython.locals(byte=int)
    cdef int fetch_byte(self)

    @cython.locals(low=int, high=int)
    cdef int fetch_word(self)

    @cython.locals(low=int, high=int, value=int)
    cdef int pop_stack(self)

    @cython.locals(low=int, high=int, value=int)
    cdef void push_stack(self, int value)

    @cython.locals(a=int)
    cdef void nop(self)

    @cython.locals(low=int, high=int, value=int)
    cdef void ld_r16_d16(self, str register_pair)

    @cython.locals(low=str, high=str, value=int, address=int)
    cdef void ld_mr_r(self, str addr_pair, str src_reg)

    @cython.locals(low=str, high=str, value=int)
    cdef void inc_r16(self, str register_pair)

    @cython.locals(result=int, zero=int, half_carry=int, value=int)
    cdef void inc_r8(self, str reg)

    @cython.locals(result=int, zero=int, half_carry=int, value=int)
    cdef void dec_r8(self, str reg)

    @cython.locals(value=int)
    cdef void ld_r8_d8(self, str reg)

    @cython.locals(value=int, carry=int, result=int)
    cdef void rlca(self)

    @cython.locals(sp=int, address=int, low_byte=int, high_byte=int)
    cdef void ld_a16_sp(self)

    @cython.locals(high=str, low=str, reg_value=int, hl_value=int, result=int, half_carry=int, carry=int)
    cdef void add_hl_r16(self, str reg_pair)

    @cython.locals(value=int, address=int, high=str, low=str)
    cdef void ld_r_mr(self, str reg, str addr_pair)

    @cython.locals(value=int, high=str, low=str)
    cdef void dec_r16(self, str reg_pair)

    @cython.locals(value=int, carry=int, result=int)
    cdef void rrca(self)

    cdef void stop(self)

    @cython.locals(value=int, carry_in=int, result=int, carry_out=int)
    cdef void rla(self)

    @cython.locals(offset=int, signed_offset=int, current_pc=int, new_pc=int)
    cdef void jr_r8(self)

    @cython.locals(value=int, carry_in=int, carry_out=int, result=int)
    cdef void rra(self)

    @cython.locals(offset=int, signed_offset=int, current_pc=int, new_pc=int)
    cdef void jr_cond(self, bint condition)

    @cython.locals(address=int, hl_value=int)
    cdef void ldi_hl_a(self)

    @cython.locals(a=int, carry=int)
    cdef void daa(self)

    @cython.locals(address=int, hl_value=int)
    cdef void ldi_a_hl(self)

    @cython.locals(address=int, hl_value=int)
    cdef void ldd_a_hl(self)

    cdef void cpl(self)

    @cython.locals(address=int, hl_value=int)
    cdef void ldd_hl_a(self)

    @cython.locals(address=int, value=int, result=int, half_carry=int)
    cdef void inc_mr_hl(self)

    @cython.locals(address=int, value=int, result=int, half_carry=int)
    cdef void dec_mr_hl(self)

    @cython.locals(address=int, value=int)
    cdef void ld_hl_d8(self)

    @cython.locals(carry=int)
    cdef void scf(self)

    @cython.locals(current_carry=int, new_carry=int)
    cdef void scf(self)

    cdef void ld_r8_r8(self, str dest, str src)

    @cython.locals(address=int, value=int)
    cdef void ld_r8_mr(self, str dest, str address_reg)

    cdef void halt(self)

    @cython.locals(value=int, result=int)
    cdef void add_a_r8(self, str src)

    @cython.locals(value=int, address=int, result=int)
    cdef void add_a_mr(self, str address_reg)

    @cython.locals(value=int, carry=int, result=int)
    cdef void adc_a_r8(self, str src)

    @cython.locals(value=int, carry=int, result=int, address=int)
    cdef void adc_a_mr(self, str address_reg)

    @cython.locals(value=int, result=int)
    cdef void sub_a_r8(self, str src)

    @cython.locals(value=int, result=int, carry=int)
    cdef void sbc_a_r8(self, str src)

    @cython.locals(value=int, result=int, carry=int)
    cdef void sub_a_mr(self, str address_reg)

    @cython.locals(value=int, result=int, carry=int, address=int)
    cdef void sbc_a_mr(self, str address_reg)

    @cython.locals(result=int)
    cdef void and_a_r8(self, str src)

    @cython.locals(result=int)
    cdef void xor_a_r8(self, str src)

    @cython.locals(result=int, address=int, value=int)
    cdef void and_a_mr(self, str address_reg)

    @cython.locals(result=int, address=int, value=int)
    cdef void xor_a_mr(self, str address_reg)

    @cython.locals(result=int)
    cdef void or_a_r8(self, str src)

    @cython.locals(result=int, value=int)
    cdef void cp_a_r8(self, str src)

    @cython.locals(result=int, value=int, address=int)
    cdef void or_a_mr(self, str address_reg)

    @cython.locals(result=int, value=int, address=int)
    cdef void cp_a_mr(self, str address_reg)

    cdef void ret_cond(self, bint condition)

    @cython.locals(value=int)
    cdef void pop_r16(self, str dest)

    @cython.locals(address=int)
    cdef void jp_cond(self, bint condition)

    @cython.locals(address=int)
    cdef void call_cond(self, bint condition)

    cdef void rst(self, int target)

    @cython.locals(address=int)
    cdef void jp_a16(self)

    @cython.locals(value=int)
    cdef void push_r16(self, str reg_pair)

    @cython.locals(value=int, result=int)
    cdef void add_a_d8(self)

    @cython.locals(address=int)
    cdef void ret(self)

    @cython.locals(cb_opcode=int, instr=dict[str, Any])
    cdef void prefix_cb(self)

    @cython.locals(address=int)
    cdef void call_a16(self)

    @cython.locals(value=int, carry=int, result=int)
    cdef void adc_a_d8(self)

    @cython.locals(value=int, result=int)
    cdef void sub_a_d8(self)

    cdef void reti(self)

    @cython.locals(value=int, carry=int, result=int)
    cdef void sbc_a_d8(self)

    @cython.locals(address=int)
    cdef void ldh_a8_a(self)

    @cython.locals(address=int)
    cdef void jp_hl(self)

    @cython.locals(offset=int, old_sp=int)
    cdef void add_sp_r8(self)

    @cython.locals(address=int)
    cdef void ld_c_a(self)

    @cython.locals(value=int, result=int)
    cdef void and_a_d8(self)

    @cython.locals(address=int)
    cdef void ld_a16_a(self)

    @cython.locals(value=int, result=int)
    cdef void xor_a_d8(self)

    @cython.locals(address=int)
    cdef void ldh_a_a8(self)

    cdef void ei(self)

    @cython.locals(value=int, result=int)
    cdef void cp_a_d8(self)

    @cython.locals(address=int)
    cdef void ld_a_c(self)

    cdef void di(self)

    @cython.locals(value=int, result=int)
    cdef void or_a_d8(self)

    @cython.locals(offset=int, result=int)
    cdef void ld_hl_sp_r8(self)

    cdef void ld_sp_hl(self)

    @cython.locals(address=int)
    cdef void ld_a_a16(self)

    cdef int get_memory_address(self, str register_pair)

    cdef int get_carry_flag(self)

    @cython.locals(value=int, msb=int, result=int)
    cdef void rlc_r8(self, str register)

    @cython.locals(value=int, msb=int, result=int, address=int)
    cdef void rlc_hl(self)

    @cython.locals(value=int, lsb=int, result=int)
    cdef void rrc_r8(self, str register)

    @cython.locals(address=int, lsb=int, result=int, value=int)
    cdef void rrc_hl(self)

    @cython.locals(carry=int, msb=int, result=int, value=int)
    cdef void rl_r8(self, str register)

    @cython.locals(carry=int, msb=int, result=int, value=int, address=int)
    cdef void rl_hl(self)

    @cython.locals(carry=int, lsb=int, result=int, value=int)
    cdef void rr_r8(self, str register)

    @cython.locals(carry=int, lsb=int, result=int, value=int, address=int)
    cdef void rr_hl(self)

    @cython.locals(msb=int, result=int, value=int)
    cdef void sla_r8(self, str register)

    @cython.locals(msb=int, result=int, value=int, address=int)
    cdef void sla_hl(self)

    @cython.locals(msb=int, result=int, value=int, lsb=int)
    cdef void sra_r8(self, str register)

    @cython.locals(msb=int, result=int, value=int, lsb=int, address=int)
    cdef void sra_hl(self)

    @cython.locals(result=int, value=int)
    cdef void swap_r8(self, str register)

    @cython.locals(result=int, address=int, value=int)
    cdef void swap_hl(self)

    @cython.locals(value=int, lsb=int, result=int)
    cdef void srl_r8(self, str register)

    @cython.locals(address=int, lsb=int, result=int, value=int)
    cdef void srl_hl(self)

    @cython.locals(bit_set=int, value=int)
    cdef void bit_r8(self, int bit, str register)

    @cython.locals(bit_set=int, value=int, address=int)
    cdef void bit_hl(self, int bit)

    @cython.locals(mask=int, value=int, result=int)
    cdef void res_r8(self, int bit, str register)

    @cython.locals(mask=int, value=int, result=int, address=int)
    cdef void res_hl(self, int bit)

    @cython.locals(mask=int, value=int, result=int)
    cdef void set_r8(self, int bit, str register)

    @cython.locals(mask=int, value=int, result=int, address=int)
    cdef void set_hl(self, int bit)

    cdef dict get_cb_opcodes(self)

    cdef dict get_opcodes(self)










