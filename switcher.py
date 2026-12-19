#!/usr/bin/env python3

import os
import subprocess

from lpfk import lpfk

GAMES = ['./toggler.py', './blackout.py', './wamole.py', './soundgame.py', './echo.py']
FIRST_MENU_KEY = 4


def menu_keys():
    return range(FIRST_MENU_KEY, FIRST_MENU_KEY + len(GAMES))


def choose_game():
    lp = lpfk()
    lp.keys = [1 if key in menu_keys() else 0 for key in range(32)]
    lp.update_lights()
    print('switch mode: press a lit key')
    while True:
        byte = lp.get()
        if not byte:
            continue
        if byte == lp.RETRANSMIT:
            lp.update_lights()
            continue
        if byte[0] in menu_keys():
            break
    lp.keys = [0] * 32
    lp.update_lights()
    lp.close()
    return GAMES[byte[0] - FIRST_MENU_KEY]


def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    game = GAMES[0]
    while True:
        print('starting {}'.format(game), flush=True)
        subprocess.run([game])
        game = choose_game()


if __name__ == '__main__':
    main()
