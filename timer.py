class Timer:
    def __init__(self, cpu):
        self.cpu = cpu
        self.div = 0xAC00  # Initial value for DIV
        self.tima = 0x00  # Timer Counter
        self.tma = 0x00  # Timer Modulo
        self.tac = 0x00  # Timer Control

    def tick(self):
        prev_div = self.div
        self.div += 1
        timer_update = False
        condition = self.tac & 0b11
        if condition == 0b00:
            timer_update = (prev_div & (1 << 9)) and (not (self.div & (1 << 9)))
        elif condition == 0b01:
            timer_update = (prev_div & (1 << 3)) and (not (self.div & (1 << 3)))
        elif condition == 0b10:
            timer_update = (prev_div & (1 << 5)) and (not (self.div & (1 << 5)))
        elif condition == 0b11:
            timer_update = (prev_div & (1 << 7)) and (not (self.div & (1 << 7)))

        if timer_update and (self.tac & (1 << 2)):
            self.tima += 1

            if self.tima == 0xFF:
                self.tima = self.tma
                self.cpu.cpu_request_interrupt(1 << 2)

    def timer_write(self, address, value):
        if address == 0xFF04:
            self.div = 0
        elif address == 0xFF05:
            self.tima = value
        elif address == 0xFF06:
            self.tma = value
        elif address == 0xFF07:
            self.tac = value

    def timer_read(self, address):
        if address == 0xFF04:
            return self.div >> 8
        elif address == 0xFF05:
            return self.tima
        elif address == 0xFF06:
            return self.tma
        elif address == 0xFF07:
            return self.tac
