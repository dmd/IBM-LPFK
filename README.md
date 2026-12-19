# IBM-LPFK
Some games and a bare bones Python driver for the [IBM LPFK](https://www.brutman.com/IBM_LPFK/IBM_LPFK.html).

Sorry, I haven't really documented this.
It's basically a series of games I wrote for my (then, in 2016 or so) young children to play on the LPFK,
like:

* `wamole` - wack-a-mole, turns some lights on, every time you turn one off, another turns on
* `toggler` - just lets you turn lights on and off
* `blackout` - pressing a key inverts that key's row and column. hit a bunch and then challenge someone to undo what you did.
* `soundgame` - each key plays its own note and lights up itself and the keys around it.
* `echo` - a memory game on the four middle keys (G, C, E, A). Repeat the sequence it plays; it gets one step longer each round. Get it wrong and it buzzes, then lights one key per round you completed.

`games` starts `toggler`. To switch games, enter the ["sentinel sequence" 0,1,2,3,31](https://github.com/dmd/IBM-LPFK/blob/master/lpfk.py#L58) (the top row left to right, then the bottom-right key). One key lights up per game, starting with key 4 (the leftmost key of the second row), in the order toggler, blackout, wamole, soundgame, echo. Press a lit key to start that game.

### See Also

Phil Pemberton has [written a driver for the LPFK](https://wiki.philpem.me.uk/code/liblpfk).

![IMG_6009](https://user-images.githubusercontent.com/41439/150862696-934adcca-abfb-4889-ade0-4b677693231d.jpeg)
