# Ant Rules Simulator

A small pygame app where an "ant" walks on a grid and colors it, following rules you set yourself.

## The basic rule (Langton's Ant)

The grid starts all dark. The ant sits on one square, facing one way. Every step:

1. Look at the color of the square it is standing on.
2. Dark square: turn right, then light the square up (make it white).
3. White square: turn left, then switch the square back to dark.
4. Move forward one square.

That is the whole rule. For about 10,000 steps the ant makes what looks like random mess.
Then it suddenly starts building a straight diagonal "highway" and keeps going forever.
Nobody has proved why this always happens.

## What I made

A simulator where you are not stuck with two colors. You pick:

- Up to 20 colors (plus "empty", the color every square starts as).
- For each color: does the ant turn Left or Right when it stands on it?
- For each color: which color does that square flip to after the ant turns?

Each step, the ant does this, in this order:

1. Read the color of the square it is on.
2. Turn the way that color says.
3. Flip that same square to its "flips to" color.
4. Move forward one square.

The classic Langton's Ant is just this with 2 colors:
empty (black) = Right, flips to white; white = Left, flips to empty.

Other things it does:

- The grid has no edge. The world grows as the ant walks.
- You can zoom from 0.1 to 40 pixels per square and move around freely.
- Speed goes from 1 step per frame up to 131,072 steps per frame (60 frames per second).

## How to run

Needs Python 3 and pygame.

```
pip install pygame
python algo.py
```

## How to use

### Setup screen (opens first)

Each row is one color. Click a box to change it.

| Box | Left click | Right click |
|---|---|---|
| color | next color | previous color |
| turn | switch Left / Right | switch Left / Right |
| flips to | next row | previous row |

| Button | What it does |
|---|---|
| + add | add a color row (up to 20 colors) |
| - remove | remove the last row |
| Start | clear the world and start the ant |

When you add a row, the old last row is set to flip to the new one, and the new one flips back
to empty. So the colors always form a loop until you change it.

### Simulation

| Key / mouse | What it does |
|---|---|
| Mouse wheel | zoom in / out around the mouse |
| Left drag or arrow keys | move around |
| + / - | double / halve the speed |
| Space | pause / resume |
| C | jump the view back to the ant |
| Esc | back to the setup screen |

The window title shows the rule (for example RLR), the step count, the speed and the zoom.
The ant is the red square with a white outline; the small yellow dot shows which way it faces.
Grid lines show only when squares are 6 pixels or bigger.

## Rules worth trying

Set each color to flip to the next row, and the last one back to empty. Then set the turns:

| Turns (row 1, 2, 3, ...) | What happens |
|---|---|
| R L | classic Langton's Ant: mess, then a highway |
| R L R | grows a big chaotic blob, no highway |
| R R L L | grows a symmetric pattern that keeps getting bigger |
| L R R R R R L L R | fills a growing square around itself |
| R R L L L R L L L R R R | grows a filled triangle |

Note: these four plus the classic are known results for multi-color ants. Only R L was checked
in this app; try the others and see.

## Limits

- Memory keeps growing while the ant runs: about 1 GB per ~50 million steps. Leaving it at top
  speed for a long time can slow your machine down.
- At top speed it draws about 7 frames per second, so it looks choppy. Press - a few times for
  smooth motion.
