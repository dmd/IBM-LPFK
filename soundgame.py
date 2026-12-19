#!/usr/bin/env python3

import tones
from board import Board

LIGHT_SECONDS = 0.3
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


def load_tones():
    if not tones.init_mixer():
        return None
    key_tones = [None] * 32
    for degree, key in enumerate(keys_low_to_high()):
        key_tones[key] = tones.make_tone(note_frequency(degree))
    return key_tones


def run():
    key_tones = load_tones()
    board = Board()
    while not board.quit:
        key = board.read_key()
        if key is not None and not board.quit:
            if key_tones:
                key_tones[key].play()
            board.flash(neighborhood(key), LIGHT_SECONDS)
        board.refresh_lights()
    board.finish()
    tones.fade_out()


if __name__ == '__main__':
    run()
