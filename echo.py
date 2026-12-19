#!/usr/bin/env python3

import random

import tones
from board import Board

PADS = [12, 13, 18, 19]
PAD_SEMITONES_FROM_A4 = [-2, 3, 7, 12]
WRONG_HZ = 98.0
PRESS_SECONDS = 0.3
GAP_SECONDS = 0.15
ROUND_PAUSE_SECONDS = 0.8
SCORE_SECONDS = 2.5


def step_seconds(length):
    return max(0.22, 0.5 - 0.02 * length)


class EchoGame:
    def __init__(self):
        self.pad_tones = None
        self.wrong_sound = None
        if tones.init_mixer():
            self.pad_tones = [tones.make_tone(tones.semitones_from_a4(s))
                              for s in PAD_SEMITONES_FROM_A4]
            self.wrong_sound = tones.make_buzz(WRONG_HZ)
        self.board = Board()

    def sound_pad(self, pad, seconds):
        if self.pad_tones:
            self.pad_tones[pad].play()
        self.board.flash([PADS[pad]], seconds)

    def play_sequence(self, sequence):
        self.board.wait(ROUND_PAUSE_SECONDS)
        seconds = step_seconds(len(sequence))
        for pad in sequence:
            if self.board.quit:
                return
            self.sound_pad(pad, seconds)
            self.board.wait(seconds + GAP_SECONDS)

    def next_pad(self):
        while not self.board.quit:
            key = self.board.read_key()
            self.board.refresh_lights()
            if key in PADS and not self.board.quit:
                return PADS.index(key)
        return None

    def player_repeats(self, sequence):
        for expected in sequence:
            pad = self.next_pad()
            if pad is None:
                return False
            if pad != expected:
                return False
            self.sound_pad(pad, PRESS_SECONDS)
        return True

    def show_failure(self, score):
        if self.wrong_sound:
            self.wrong_sound.play()
        for flash in range(3):
            self.board.flash(PADS, 0.2)
            self.board.wait(0.35)
        self.board.flash(range(min(score, 32)), SCORE_SECONDS)
        self.board.wait(SCORE_SECONDS + 0.5)

    def run(self):
        while not self.board.quit:
            sequence = [random.randrange(len(PADS))]
            while not self.board.quit:
                self.play_sequence(sequence)
                if self.board.quit:
                    break
                if not self.player_repeats(sequence):
                    if not self.board.quit:
                        self.show_failure(len(sequence) - 1)
                    break
                sequence.append(random.randrange(len(PADS)))
        self.board.finish()
        tones.fade_out()


if __name__ == '__main__':
    EchoGame().run()
