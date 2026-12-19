#!/usr/bin/env python3

import os
import time
from collections import deque

os.environ.setdefault('SDL_AUDIODRIVER', 'alsa')
os.environ.setdefault('AUDIODEV', 'plughw:CARD=Headphones,DEV=0')
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')

import numpy as np
import pygame

from lpfk import lpfk

SAMPLE_RATE = 44100
TONE_SECONDS = 1.5
LIGHT_SECONDS = 0.3
SENTINEL = [0, 1, 2, 3, 31]
ROWS = [(1, 4), (0, 6), (0, 6), (0, 6), (0, 6), (1, 4)]
MAJOR_SCALE_STEPS = [0, 2, 4, 5, 7, 9, 11]
LOWEST_NOTE_HZ = 130.81


def key_positions():
    positions = []
    for row, (first_column, count) in enumerate(ROWS):
        for column in range(first_column, first_column + count):
            positions.append((row, column))
    return positions


POSITIONS = key_positions()
KEY_AT = {position: key for key, position in enumerate(POSITIONS)}


def neighborhood(key):
    row, column = POSITIONS[key]
    return [KEY_AT[(row + row_offset, column + column_offset)]
            for row_offset in (-1, 0, 1)
            for column_offset in (-1, 0, 1)
            if (row + row_offset, column + column_offset) in KEY_AT]


def keys_low_to_high():
    return sorted(range(32), key=lambda key: (-POSITIONS[key][0], POSITIONS[key][1]))


def note_frequency(degree):
    octave, step = divmod(degree, len(MAJOR_SCALE_STEPS))
    semitones = 12 * octave + MAJOR_SCALE_STEPS[step]
    return LOWEST_NOTE_HZ * 2 ** (semitones / 12)


def make_tone(frequency):
    t = np.arange(int(SAMPLE_RATE * TONE_SECONDS)) / SAMPLE_RATE
    wave = (np.sin(2 * np.pi * frequency * t)
            + 0.3 * np.sin(2 * np.pi * 2 * frequency * t)
            + 0.08 * np.sin(2 * np.pi * 3 * frequency * t)) / 1.38
    attack = np.minimum(t / 0.005, 1.0)
    decay = np.exp(-t / 0.45)
    release = np.clip((TONE_SECONDS - t) / 0.05, 0.0, 1.0)
    loudness = 0.3 * (LOWEST_NOTE_HZ / frequency) ** 0.25
    samples = wave * attack * decay * release * loudness
    return pygame.mixer.Sound(buffer=(samples * 32767).astype(np.int16).tobytes())


def load_tones():
    try:
        pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=1,
                          buffer=512, allowedchanges=0)
    except pygame.error as error:
        print('no sound, playing lights only: {}'.format(error))
        return None
    pygame.mixer.set_num_channels(32)
    tones = [None] * 32
    for degree, key in enumerate(keys_low_to_high()):
        tones[key] = make_tone(note_frequency(degree))
    return tones


class SoundBoard:
    def __init__(self):
        self.tones = load_tones()
        self.lp = lpfk()
        self.lp.sp.timeout = 0.02
        self.lit_until = [0.0] * 32
        self.pending = deque()
        self.history = deque([None] * len(SENTINEL), maxlen=len(SENTINEL))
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

    def next_key(self):
        if self.pending:
            return self.pending.popleft()
        byte = self.lp.get()
        if not byte:
            return None
        if byte == self.lp.RETRANSMIT:
            self.send_lights()
            return None
        if byte[0] < 32:
            return byte[0]
        return None

    def press(self, key):
        if self.tones:
            self.tones[key].play()
        until = time.monotonic() + LIGHT_SECONDS
        for neighbor in neighborhood(key):
            self.lit_until[neighbor] = until

    def refresh_lights(self):
        now = time.monotonic()
        wanted = [1 if until > now else 0 for until in self.lit_until]
        if wanted != self.lp.keys:
            self.lp.keys = wanted
            self.send_lights()

    def finish(self):
        self.lp.keys = [0] * 32
        self.send_lights()
        self.lp.close()
        if self.tones:
            pygame.mixer.fadeout(300)
            time.sleep(0.3)

    def run(self):
        while True:
            key = self.next_key()
            if key is not None:
                print('button {}'.format(key))
                self.history.append(key)
                if list(self.history) == SENTINEL:
                    break
                self.press(key)
            self.refresh_lights()
        self.finish()


if __name__ == '__main__':
    SoundBoard().run()
