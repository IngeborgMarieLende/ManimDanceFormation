# ManimDance

**Plan group choreography as animated stage diagrams.**

ManimDance turns a few lines of simple text into a video of your dancers moving around the stage, seen from above. Every dancer is a numbered figure. Its colour, shape, border and label show *how* they are dancing, so you can see the formations, transitions, feelings and dynamics of a piece before (or while) you set it on real dancers.

![A soloist in front of a semicircle](docs/example.png)

It is built on [Manim](https://www.manim.community/), the Python animation library.

---

## Who is it for?

- **Choreographers** who want to sketch formations and transitions for groups of any size and try ideas quickly. "What if the cluster opens into a V over 8 counts?"
- **Dance teachers and rehearsal directors** who want a clear visual to show dancers where to go and when.
- **Dancers** who want to remember spacing and counts between rehearsals.

You do **not** need to be a programmer. You write your choreography as a list of steps in plain words, like `self.move("circle")`. Everything else is handled for you.

---

## What can it do?

- **Any number of dancers.** Change one number and every formation adapts.
- **Named formations.** line, diagonal, circle, semicircle, triangle, wedge, square, flower, v, rows, pairs, cluster, and **random** (with the option to keep a random result you like).
- **Place formations anywhere on stage**, for example `at="top left"` or at exact coordinates.
- **Transitions in counts**, matched to the tempo (BPM) of your music.
- **Transition styles.** Everyone together, one by one (a domino/canon effect), or in an arc.
- **Smart paths.** By default each dancer takes the spot that keeps everyone's path short, so there are fewer crossings. You can also lock spots to dancer numbers.
- **Solos.** One dancer comes forward while the group forms behind.
- **Circling.** The whole group turns like a wheel, pairs circle each other at the same time, or dancers make small loops on their own spot.
- **A visual language for each dancer:**

| What | Shown as |
|---|---|
| **Feeling** | colour (one fixed colour per feeling) |
| **Level** | shape: floor = square, standing = circle, air = triangle |
| **Dynamic** | border style, *and* the timing of the dancer's movement |
| **Movement type** | a small text label under the dancer, e.g. "waves" |

![Feelings, levels and dynamics](docs/legend.png)

*From left to right: neutral, joy, anxiety, sadness, anger, calm, fear, confusion and sexy, shown with different levels and dynamics.*

See [DYNAMICS.md](DYNAMICS.md) for the full table of dynamics.

---

## Installation

These steps are for **Linux / WSL (Ubuntu)**. On macOS or Windows, follow the [Manim installation guide](https://docs.manim.community/en/stable/installation.html) for step 1, then continue from step 2.

**1. Install system packages** (needs your password):

```bash
sudo apt update
sudo apt install -y build-essential python3-dev python3-venv libcairo2-dev libpango1.0-dev ffmpeg
```

**2. Get the project and make a virtual environment:**

```bash
git clone https://github.com/<your-username>/ManimDance.git
cd ManimDance
python3 -m venv .venv
source .venv/bin/activate
```

**3. Install Manim:**

```bash
pip install -r requirements.txt
```

**4. Check that it works:**

```bash
manim --version
```

> Every time you open a new terminal, run `source .venv/bin/activate` inside the project folder first. You will see `(.venv)` at the start of the line when it is active.

---

## Quick start

Render the example piece:

```bash
manim -ql my_piece.py MyPiece
```

The video is saved to `media/videos/my_piece/480p15/MyPiece.mp4`. In VS Code you can click it to play it.

- `-ql` means low quality, which is fast. Use `-qh` for high quality when you are happy with the piece.
- Do **not** add `-p` on WSL. It tries to open a video player that doesn't exist and asks you to pick a program.

---

## How to write a choreography

Your choreography lives in [my_piece.py](my_piece.py). It looks like this:

```python
from choreography import Choreography


class MyPiece(Choreography):
    DANCERS = 9          # how many dancers
    BPM = 120            # tempo of the music
    SHOW_MOVEMENT = True # show movement labels under the dancers

    def construct(self):
        self.start("line")
        self.hold(4)

        self.move("circle", feeling="joy", dynamic="sustained", movement="waves")
        self.move("cluster", at="top left", feeling="fear", level="floor")
        self.solo(3, feeling="joy", level="air", dynamic="suspend")
        self.circle_pairs()
        self.hold(8)
```

Each line under `def construct(self):` is one step, and the steps happen in order from top to bottom.

The text between `"""` at the top of `my_piece.py` is just notes. It is not shown in the video, so you can write anything there.

To make a second piece, copy `my_piece.py` to a new file (e.g. `winter_show.py`), rename the class, and render it with `manim -ql winter_show.py WinterShow`.

### Time: counts and BPM

All durations are in **counts**. With `BPM = 120`, 8 counts = 4 seconds. Set `BPM` to the tempo of your music and the video will follow your counts.

### The stage

The stage is seen from above. **The audience is at the bottom of the screen.** The dashed line marks centre stage.

---

## All commands

Everything in *italics* below is optional. If you leave it out, a sensible default is used.

### `start` – where the piece begins

```python
self.start("line")
self.start("cluster", at="top left", feeling="calm")
```

This places all dancers immediately, with no movement.

### `move` – go to a new formation

```python
self.move("circle")
self.move("v", counts=4, style="one by one", feeling="anger", dynamic="impact")
self.move("pairs", keep_order=True)          # 1+2, 3+4, 5+6 ...
self.move("line", who=[1, 2, 3], at="bottom")  # only dancers 1, 2 and 3 move
```

| Option | Meaning | Default |
|---|---|---|
| *who* | who moves: one number `3`, a list `[1, 2, 5]`, or leave out for everyone | everyone |
| *counts* | how long the transition takes | 8 |
| *style* | `"together"`, `"one by one"` or `"arc"` | `"together"` |
| *keep_order* | `True` = dancer 1 takes spot 1, dancer 2 spot 2 …; `False` = shortest paths | `False` |
| *at* | where on stage (see below) | centre |
| *feeling, level, dynamic, movement* | change these at the same time | unchanged |

### `change` – change how they dance, without moving

```python
self.change(feeling="confusion")
self.change(who=[2, 4], level="floor", dynamic="collapse")
self.change(movement="none")   # remove the movement label
```

### `solo` – one dancer comes forward

```python
self.solo(3)
self.solo(5, group="circle", feeling="sexy", dynamic="swing", movement="hip circles")
```

The soloist goes to the front centre (or `spot=(x, y)`), and the rest form `group` behind (default `"semicircle"`). Feeling, level, dynamic and movement apply to the soloist only.

### Circling

```python
self.circle_around()                         # the whole group turns like a wheel
self.circle_around(turns=0.5)                # half a turn
self.circle_around(around=3)                 # everyone circles around dancer 3
self.circle_around(who=[1, 2])               # two dancers circle each other
self.circle_pairs()                          # 1+2, 3+4 … all circle each other at once
self.circle_pairs([(1, 2), (3, 4, 5)])       # choose pairs (or trios) yourself
self.circle_on_spot(who=[1, 2], size=0.6)    # small loop, ending where they started
```

All of these accept *counts*, *turns* and *direction* (`"counterclockwise"` or `"clockwise"`).

### `hold` – stand still

```python
self.hold(8)   # 8 counts
```

---

## Formations

| Name | Description |
|---|---|
| `"line"` | straight line across the stage |
| `"diagonal"` | diagonal line (`angle=25` to change steepness) |
| `"circle"` | circle |
| `"semicircle"` | half circle upstage, open to the audience |
| `"triangle"` | triangle outline, point towards the audience |
| `"wedge"` | filled triangle: 1, then 2, then 3 … |
| `"square"` | square outline |
| `"flower"` | one in the middle, petals around |
| `"v"` | V shape, point towards the audience |
| `"rows"` | rows and columns (`columns=4`, `staggered=True` for a window formation) |
| `"pairs"` | two by two |
| `"cluster"` | tight huddle |
| `"random"` | random spots where nobody overlaps |

### Random formations

```python
self.move("random")          # new positions every time you render
self.move("random", seed=7)  # always the same positions
```

When you use `"random"` without a seed, the terminal prints a line like `>>> random formation used seed=4821`. If you like that result, write `seed=4821` to keep it.

### Placing a formation on stage

```python
self.move("cluster", at="top left")
```

The places are `"top left"`, `"top"`, `"top right"`, `"left"`, `"centre"`, `"right"`, `"bottom left"`, `"bottom"` and `"bottom right"`. Top is upstage, and bottom is downstage, nearest the audience.

For an exact spot, give coordinates: `at=(-3, 1.5)`. x goes from -5.4 (left) to 5.4 (right), and y from -2.4 (front) to 2.4 (back).

### Your own spots

Give a list of coordinates instead of a name, one per dancer:

```python
self.move([(-4, 2), (0, 0), (4, 2)], who=[1, 2, 3])
```

---

## Feelings, levels, dynamics and movement

| | Choices |
|---|---|
| **feeling** (colour) | `"neutral"`, `"joy"`, `"anxiety"`, `"sadness"`, `"anger"`, `"calm"`, `"fear"`, `"confusion"`, `"sexy"` |
| **level** (shape) | `"floor"` (square), `"standing"` (circle), `"air"` (triangle) |
| **dynamic** (border + timing) | `"sustained"`, `"impulse"`, `"impact"`, `"suspend"`, `"swing"`, `"collapse"`, `"shaking"` (see [DYNAMICS.md](DYNAMICS.md)) |
| **movement** (label) | any text you like: `"waves"`, `"isolation"`, `"tracing"`, `"head leads"` … |

- If you leave one out, it stays as it was.
- `"none"` removes a dynamic or a movement label: `dynamic="none"`, `movement="none"`.
- To hide all movement labels, set `SHOW_MOVEMENT = False`.

---

## Customising

| What | Where |
|---|---|
| Add or change a feeling colour | `FEELINGS` at the top of [choreography.py](choreography.py) |
| Make outlines softer or stronger | `OUTLINE_OPACITY` in [choreography.py](choreography.py) (0 = invisible, 1 = full) |
| Change how a dynamic looks or moves | `DYNAMICS` in [choreography.py](choreography.py) |
| Add a new formation | write a function in [formations.py](formations.py) and add it to `FORMATIONS` at the bottom |
| Change the stage size | `STAGE_WIDTH` and `STAGE_DEPTH` in [formations.py](formations.py) |

---

## Project files

| File | What it is |
|---|---|
| [my_piece.py](my_piece.py) | **your choreography**, the file you edit |
| [choreography.py](choreography.py) | the toolbox: dancers, colours, dynamics and all commands |
| [formations.py](formations.py) | all formations and stage placement |
| [DYNAMICS.md](DYNAMICS.md) | the dynamics table |
| `requirements.txt` | the Python packages needed |
| `media/` | rendered videos (created automatically, not uploaded to GitHub) |

---

## Troubleshooting

| Problem | Solution |
|---|---|
| `ModuleNotFoundError: No module named 'manim'` | Activate the environment: `source .venv/bin/activate` |
| VS Code underlines `from manim import *` in red | `Ctrl+Shift+P`, then **Python: Select Interpreter**, then pick the one with `.venv` |
| `pip install` fails with errors about `pycairo` or `manimpango` | Run the `sudo apt install …` line from step 1 of the installation |
| It asks which program to open the video with | Leave out `-p` from the command |
| `Unknown feeling 'happy'. Choose from: …` | Spelling: use one of the names listed in the message |
| `>>> Warning: circle_around will take some dancers off the stage` | Move the group further from the edge first, or circle around a different centre |
