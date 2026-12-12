"""
FORMATIONS
==========
Each formation is a function that takes the number of dancers (n) and
returns a list of n positions on the stage.

Stage orientation (seen from above):
  - The centre of the stage is (0, 0)
  - The audience sits at the BOTTOM of the screen
  - x: stage left (-) / stage right (+), as seen from the audience
  - y: downstage, towards the audience (-) / upstage (+)

Want a new formation? Copy one of the functions below, give it a new
name, and add it to FORMATIONS at the bottom of this file.
"""
import math
import random

import numpy as np

STAGE_WIDTH = 12.0
STAGE_DEPTH = 6.0
MARGIN = 0.6  # how close to the edge dancers may stand

MAX_X = STAGE_WIDTH / 2 - MARGIN
MAX_Y = STAGE_DEPTH / 2 - MARGIN


def point(x, y):
    return np.array([float(x), float(y), 0.0])


def _evenly_along_edge(corners, n):
    """Spreads n dancers evenly along the outline of a closed shape."""
    corners = [np.array(c, dtype=float) for c in corners]
    edges = list(zip(corners, corners[1:] + corners[:1]))
    lengths = [np.linalg.norm(b - a) for a, b in edges]
    total = sum(lengths)
    points = []
    for i in range(n):
        s = total * i / n
        for (a, b), length in zip(edges, lengths):
            if s <= length:
                q = a + (b - a) * (s / length)
                points.append(point(q[0], q[1]))
                break
            s -= length
    return points


# ---------------------------------------------------------------- formations

def line(n, y=0.0):
    """Straight line across the stage."""
    if n == 1:
        return [point(0, y)]
    width = min(2 * MAX_X, (n - 1) * 1.2)
    return [point(x, y) for x in np.linspace(-width / 2, width / 2, n)]


def diagonal(n, angle=25):
    """Diagonal line. angle = how steep (in degrees)."""
    if n == 1:
        return [point(0, 0)]
    length = min(11.0, (n - 1) * 1.2)
    a = math.radians(angle)
    points = []
    for t in np.linspace(-length / 2, length / 2, n):
        x = np.clip(t * math.cos(a), -MAX_X, MAX_X)
        y = np.clip(t * math.sin(a), -MAX_Y, MAX_Y)
        points.append(point(x, y))
    return points


def circle(n, radius=None):
    """Circle. The first spot is the one closest to the audience."""
    if n == 1:
        return [point(0, 0)]
    if radius is None:
        radius = float(np.clip(n * 1.0 / (2 * math.pi), 1.5, MAX_Y))
    return [
        point(radius * math.cos(-math.pi / 2 + 2 * math.pi * i / n),
              radius * math.sin(-math.pi / 2 + 2 * math.pi * i / n))
        for i in range(n)
    ]


def semicircle(n, radius=None):
    """Semicircle upstage, open towards the audience. Nice around a soloist."""
    if n == 1:
        return [point(0, 1)]
    if radius is None:
        radius = float(np.clip(n * 0.9 / math.pi, 1.8, 2.9))
    centre_y = -0.5
    return [
        point(radius * math.cos(math.pi - math.pi * i / (n - 1)),
              centre_y + radius * math.sin(math.pi - math.pi * i / (n - 1)))
        for i in range(n)
    ]


def triangle(n, size=None):
    """Triangle outline with the point towards the audience."""
    s = size or float(np.clip(n * 0.45, 3.0, 5.0))
    h = s * math.sqrt(3) / 2
    return _evenly_along_edge([(0, -h / 2), (s / 2, h / 2), (-s / 2, h / 2)], n)


def wedge(n):
    """Filled triangle: 1 in front, 2 behind, 3 behind them, and so on."""
    points, row = [], 0
    while len(points) < n:
        in_row = min(row + 1, n - len(points))
        y = -2.0 + row * 1.0
        for i in range(in_row):
            x = (i - (in_row - 1) / 2) * 1.1
            points.append(point(x, y))
        row += 1
    return points


def square(n, size=None):
    """Square outline."""
    s = size or float(np.clip(n * 0.5, 2.5, 4.8))
    return _evenly_along_edge(
        [(-s / 2, -s / 2), (s / 2, -s / 2), (s / 2, s / 2), (-s / 2, s / 2)], n)


def flower(n):
    """One in the middle and the rest as petals around."""
    if n <= 2:
        return line(n)
    points = [point(0, 0)]
    rest = n - 1
    if rest <= 8:
        rings = [(rest, 1.5, 0)]
    else:
        inner = rest // 3
        rings = [(inner, 1.2, 0), (rest - inner, 2.4, math.pi / (rest - inner))]
    for count, r, offset in rings:
        for i in range(count):
            a = math.pi / 2 + offset + 2 * math.pi * i / count
            points.append(point(r * math.cos(a), r * math.sin(a)))
    return points


def v_shape(n):
    """V with the point towards the audience."""
    points = [point(0, -2.0)]
    longest_arm = math.ceil((n - 1) / 2) or 1
    dx = min(0.8, MAX_X / longest_arm)
    dy = min(0.75, 4.4 / longest_arm)
    for i in range(1, n):
        k = (i + 1) // 2
        side = -1 if i % 2 else 1
        points.append(point(side * k * dx, -2.0 + k * dy))
    return points


def rows(n, columns=None, staggered=False):
    """Rows and columns. staggered=True gives a 'window' formation."""
    columns = columns or math.ceil(math.sqrt(n * 1.5))
    row_count = math.ceil(n / columns)
    points = []
    for i in range(n):
        row, col = divmod(i, columns)
        in_this_row = min(columns, n - row * columns)
        x = (col - (in_this_row - 1) / 2) * 1.4
        if staggered and row % 2:
            x += 0.7
        y = (row - (row_count - 1) / 2) * 1.2
        points.append(point(x, y))
    return points


def pairs(n):
    """Two by two. Use keep_order=True to get 1+2, 3+4, 5+6 ..."""
    pair_count = math.ceil(n / 2)
    columns = math.ceil(math.sqrt(pair_count * 2))
    row_count = math.ceil(pair_count / columns)
    points = []
    for i in range(pair_count):
        row, col = divmod(i, columns)
        in_this_row = min(columns, pair_count - row * columns)
        cx = (col - (in_this_row - 1) / 2) * 3.0
        cy = (row - (row_count - 1) / 2) * 1.8
        points += [point(cx - 0.55, cy), point(cx + 0.55, cy)]
    return points[:n]


def cluster(n):
    """Tight huddle (e.g. for anxiety)."""
    golden_angle = math.radians(137.5)
    return [
        point(0.6 * math.sqrt(i) * math.cos(i * golden_angle),
              0.6 * math.sqrt(i) * math.sin(i * golden_angle))
        for i in range(n)
    ]


def scattered(n, seed=None, min_distance=1.0):
    """
    Random positions where nobody overlaps.
    Without a seed you get new positions every time. The seed number is
    printed in the terminal: if you like the result, write seed=that_number
    to keep it.
    """
    if seed is None:
        seed = random.randint(0, 9999)
        print(f"\n>>> random formation used seed={seed}\n")
    rng = random.Random(seed)
    points, attempts = [], 0
    while len(points) < n:
        attempts += 1
        if attempts > 5000:  # too crowded: allow a bit less space
            min_distance *= 0.9
            attempts = 0
        q = point(rng.uniform(-MAX_X, MAX_X), rng.uniform(-MAX_Y, MAX_Y))
        if all(np.linalg.norm(q - p) >= min_distance for p in points):
            points.append(q)
    return points


# ---------------------------------------------------------------- placement
#
# at="top left" puts the whole formation in that part of the stage.
# "top" = upstage (far from audience), "bottom" = downstage (near audience).
# You can also give exact coordinates: at=(-3, 1.5)

PLACES = {
    "top left": (-1, 1),    "top": (0, 1),    "top right": (1, 1),
    "left": (-1, 0),        "centre": (0, 0), "right": (1, 0),
    "bottom left": (-1, -1), "bottom": (0, -1), "bottom right": (1, -1),
}


def place(points, at):
    """Moves a whole formation so it sits at the chosen place on the stage."""
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    if isinstance(at, str):
        if at not in PLACES:
            raise ValueError(f"Unknown place '{at}'. Choose from: {', '.join(PLACES)}")
        hx, hy = PLACES[at]
        # push the formation's edge against the chosen side of the stage
        dx = {-1: -MAX_X - min(xs), 0: -(min(xs) + max(xs)) / 2, 1: MAX_X - max(xs)}[hx]
        dy = {-1: -MAX_Y - min(ys), 0: -(min(ys) + max(ys)) / 2, 1: MAX_Y - max(ys)}[hy]
    else:
        # centre the formation on the given coordinates
        dx = at[0] - (min(xs) + max(xs)) / 2
        dy = at[1] - (min(ys) + max(ys)) / 2
    return [p + point(dx, dy) for p in points]


# The names you use in your choreography -> the function above
FORMATIONS = {
    "line": line,
    "diagonal": diagonal,
    "circle": circle,
    "semicircle": semicircle,
    "triangle": triangle,
    "wedge": wedge,
    "square": square,
    "flower": flower,
    "v": v_shape,
    "rows": rows,
    "pairs": pairs,
    "cluster": cluster,
    "random": scattered,
}
