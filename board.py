import time
from collections import deque

from lpfk import lpfk

SENTINEL = [0, 1, 2, 3, 31]


class Board:
    def __init__(self):
        self.lp = lpfk()
        self.lp.sp.timeout = 0.02
        self.pending = deque()
        self.history = deque([None] * len(SENTINEL), maxlen=len(SENTINEL))
        self.lit_until = [0.0] * 32
        self.quit = False
        self.send_lights()

    def light_bytes(self):
        keys = self.lp.keys
        return bytes(int(''.join(str(k) for k in keys[i:i + 8]), 2) for i in range(0, 32, 8))

    def await_ack(self):
        deadline = time.monotonic() + 0.5
        while time.monotonic() < deadline:
            byte = self.lp.get()
            if not byte:
                continue
            if byte in (self.lp.OK, self.lp.RETRANSMIT):
                return byte
            if byte[0] < 32:
                self.pending.append(byte[0])
        return None

    def send_lights(self):
        for attempt in range(3):
            self.lp.sp.write(self.lp.SET + self.light_bytes())
            if self.await_ack() == self.lp.OK:
                return
        print('lights did not acknowledge')

    def read_key(self):
        if self.pending:
            key = self.pending.popleft()
        else:
            byte = self.lp.get()
            if not byte:
                return None
            if byte == self.lp.RETRANSMIT:
                self.send_lights()
                return None
            if byte[0] >= 32:
                return None
            key = byte[0]
        print('button {}'.format(key))
        self.history.append(key)
        if list(self.history) == SENTINEL:
            self.quit = True
        return key

    def flash(self, keys, seconds):
        until = time.monotonic() + seconds
        for key in keys:
            self.lit_until[key] = until

    def refresh_lights(self):
        now = time.monotonic()
        wanted = [1 if until > now else 0 for until in self.lit_until]
        if wanted != self.lp.keys:
            self.lp.keys = wanted
            self.send_lights()

    def wait(self, seconds):
        end = time.monotonic() + seconds
        while time.monotonic() < end and not self.quit:
            self.read_key()
            self.refresh_lights()

    def finish(self):
        self.lit_until = [0.0] * 32
        self.lp.keys = [0] * 32
        self.send_lights()
        self.lp.close()
