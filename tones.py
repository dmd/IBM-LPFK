import os

os.environ.setdefault('SDL_AUDIODRIVER', 'alsa')
os.environ.setdefault('AUDIODEV', 'plughw:CARD=Headphones,DEV=0')
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')

import numpy as np
import pygame

SAMPLE_RATE = 44100
REFERENCE_HZ = 130.81


def init_mixer():
    try:
        pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=1,
                          buffer=512, allowedchanges=0)
    except pygame.error as error:
        print('no sound, playing lights only: {}'.format(error))
        return False
    pygame.mixer.set_num_channels(32)
    return True


def semitones_from_a4(semitones):
    return 440.0 * 2 ** (semitones / 12)


def to_sound(samples):
    return pygame.mixer.Sound(buffer=(samples * 32767).astype(np.int16).tobytes())


def envelope(t, seconds, decay):
    attack = np.minimum(t / 0.005, 1.0)
    release = np.clip((seconds - t) / 0.05, 0.0, 1.0)
    return attack * np.exp(-t / decay) * release


def make_tone(frequency, seconds=1.5, decay=0.45):
    t = np.arange(int(SAMPLE_RATE * seconds)) / SAMPLE_RATE
    wave = (np.sin(2 * np.pi * frequency * t)
            + 0.3 * np.sin(2 * np.pi * 2 * frequency * t)
            + 0.08 * np.sin(2 * np.pi * 3 * frequency * t)) / 1.38
    loudness = 0.3 * (REFERENCE_HZ / frequency) ** 0.25
    return to_sound(wave * envelope(t, seconds, decay) * loudness)


def make_buzz(frequency, seconds=0.7):
    t = np.arange(int(SAMPLE_RATE * seconds)) / SAMPLE_RATE
    wave = sum(np.sin(2 * np.pi * harmonic * frequency * t) / harmonic
               for harmonic in range(1, 8)) / 2.6
    return to_sound(wave * envelope(t, seconds, decay=seconds) * 0.25)


def fade_out(milliseconds=300):
    if pygame.mixer.get_init():
        pygame.mixer.fadeout(milliseconds)
        pygame.time.wait(milliseconds)
