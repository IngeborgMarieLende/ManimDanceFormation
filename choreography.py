"""
THE TOOLBOX
===========
Each dancer is drawn like this:
  - COLOUR = feeling     (FEELINGS below, fixed colour per feeling)
  - SHAPE  = level       floor = square, standing = circle, air = triangle
  - BORDER = dynamic     (DYNAMICS below, also changes the timing of the move)
  - small text under it = movement type (anything you write, e.g. "waves")

You write the actual choreography in a separate file (see my_piece.py).
"""
from manim import *
from manim.utils import rate_functions as rf
import numpy as np
from scipy.optimize import linear_sum_assignment

import formations as F

# Colour = feeling. Change or add as you like.
FEELINGS = {
    "neutral": GREY_B,
    "joy": YELLOW,
    "anxiety": PURPLE_B,
    "sadness": BLUE,
    "anger": RED,
    "calm": TEAL,
    "fear": "#9ACD32",
    "confusion": "#FF8C1A",
    "sexy": "#E0218A",
}

LEVELS = ["floor", "standing", "air"]

# How strong the outlines are. Lower = softer (0 = invisible, 1 = full white).
OUTLINE_COLOUR = GREY_A
OUTLINE_OPACITY = 0.55


def _suspend(t):
    """Arrives early and hangs there."""
    return smooth(min(1.0, t / 0.7))


# Dynamic -> how the border looks + how the dancer moves (timing)
DYNAMICS = {
    "sustained": {"border": "thin",        "timing": linear},
    "impulse":   {"border": "thick",       "timing": rush_from},
    "impact":    {"border": "double",      "timing": rush_into},
    "suspend":   {"border": "dashed",      "timing": _suspend},
    "swing":     {"border": "long dashes", "timing": rf.ease_out_back},
    "collapse":  {"border": "dotted",      "timing": rf.ease_in_expo},
    "shaking":   {"border": "jagged",      "timing": linear},
}

STAGE_CENTRE = ORIGIN


def _check(value, allowed, what):
    if value not in allowed:
        raise ValueError(f"Unknown {what} '{value}'. Choose from: {', '.join(allowed)}")


def _shape(level):
    if level == "floor":
        return Square(side_length=0.6)
    if level == "air":
        return Triangle().scale_to_fit_height(0.64)
    return Circle(radius=0.32)


def _soft(mob, width):
    return mob.set_stroke(OUTLINE_COLOUR, width, opacity=OUTLINE_OPACITY)


def _border(level, dynamic):
    outline = _shape(level).scale(1.35).set_fill(opacity=0)
    if dynamic is None:
        return outline.set_stroke(OUTLINE_COLOUR, 1, opacity=0)  # invisible
    kind = DYNAMICS[dynamic]["border"]
    if kind == "thin":
        return _soft(outline, 1)
    if kind == "thick":
        return _soft(outline, 3.5)
    if kind == "double":
        outer = _shape(level).scale(1.6).set_fill(opacity=0)
        return VGroup(_soft(outline, 1.2), _soft(outer, 1.2))
    if kind == "dashed":
        return _soft(DashedVMobject(outline, num_dashes=12), 1.6)
    if kind == "long dashes":
        return _soft(DashedVMobject(outline, num_dashes=4, dashed_ratio=0.6), 1.6)
    if kind == "dotted":
        return _soft(DashedVMobject(outline, num_dashes=22, dashed_ratio=0.25), 2.5)
    if kind == "jagged":
        centre = outline.get_center()
        points = []
        for i in range(36):
            p = outline.point_from_proportion(i / 36)
            direction = (p - centre) / np.linalg.norm(p - centre)
            points.append(p + direction * (0.07 if i % 2 else -0.03))
        return _soft(Polygon(*points).set_fill(opacity=0), 1.3)
    raise ValueError(f"Unknown border '{kind}'")


class Dancer(VGroup):
    """One dancer: shape (level) + border (dynamic) + number + movement text."""

    def __init__(self, number, feeling="neutral", level="standing", dynamic=None,
                 movement=None, show_movement=True, **kwargs):
        super().__init__(**kwargs)
        _check(feeling, FEELINGS, "feeling")
        _check(level, LEVELS, "level")
        if dynamic is not None:
            _check(dynamic, DYNAMICS, "dynamic")
        self.number = number
        self.feeling, self.level, self.dynamic, self.movement = feeling, level, dynamic, movement

        body = _shape(level).set_fill(FEELINGS[feeling], 1).set_stroke(OUTLINE_COLOUR, 1, opacity=OUTLINE_OPACITY)
        border = _border(level, dynamic)
        label = Text(str(number), font_size=22, color=BLACK, weight=BOLD)
        label.move_to(body.get_center() + (DOWN * 0.08 if level == "air" else ORIGIN))
        if movement and show_movement:
            tag = Text(movement, font_size=14, color=GREY_A)
        else:
            tag = Text(".", font_size=14).set_opacity(0)
        tag.move_to(body.get_center() + DOWN * 0.62)
        self.add(body, border, label, tag)

    def state(self):
        return {"feeling": self.feeling, "level": self.level,
                "dynamic": self.dynamic, "movement": self.movement}

    def position(self):
        return self[0].get_center()


class Choreography(Scene):
    DANCERS = 8           # number of dancers
    BPM = 120             # tempo of the music (beats per minute)
    SHOW_MOVEMENT = True  # show the movement-type text under each dancer

    # ------------------------------------------------------------ setup

    def setup(self):
        self._draw_stage()
        self.dancers = [Dancer(i + 1, show_movement=self.SHOW_MOVEMENT)
                        for i in range(self.DANCERS)]

    def _draw_stage(self):
        floor = Rectangle(width=F.STAGE_WIDTH, height=F.STAGE_DEPTH,
                          stroke_color=GREY_C, stroke_width=2,
                          fill_color="#1c1c24", fill_opacity=1).move_to(STAGE_CENTRE)
        centre_line = DashedLine(floor.get_top(), floor.get_bottom(),
                                 stroke_color=GREY_D, stroke_width=1)
        self.add(floor, centre_line)

    # ------------------------------------------------------------ helpers

    def dancer(self, number):
        return self.dancers[number - 1]

    def _pick(self, who):
        """None = everyone, 3 = dancer 3, [1, 2, 5] = those three."""
        if who is None:
            return list(self.dancers)
        if isinstance(who, int):
            who = [who]
        return [self.dancer(n) for n in who]

    def _seconds(self, counts):
        return counts * 60 / self.BPM

    def _points(self, formation, n, at=None, **options):
        if isinstance(formation, str):
            _check(formation, F.FORMATIONS, "formation")
            points = F.FORMATIONS[formation](n, **options)
        else:  # your own list of points, e.g. [(0, 0), (1, 2)]
            points = [F.point(*p[:2]) for p in formation]
        if at is not None:
            points = F.place(points, at)
        return [p + STAGE_CENTRE for p in points]

    def _circling(self, dancers, counts, timing_of, path):
        """Runs a path(dancer, start, alpha) -> position for each dancer."""
        animations = []
        for d in dancers:
            start = d.position()

            def follow(m, alpha, start=start, d=d):
                m.shift(path(d, start, alpha) - m.position())

            animations.append(UpdateFromAlphaFunc(d, follow, rate_func=timing_of(d)))
        self.play(*animations, run_time=self._seconds(counts))

    def _timing(self, d):
        return DYNAMICS[d.dynamic]["timing"] if d.dynamic else smooth

    def _transition(self, d, point, changes, style):
        """Builds the animation for one dancer going to a point with new qualities."""
        state = d.state()
        for key, value in changes.items():
            if value is not None:                     # None = keep as it is
                state[key] = None if value == "none" else value
        target = Dancer(d.number, show_movement=self.SHOW_MOVEMENT, **state)
        target.shift(point - target.position())
        d.target = target
        d.feeling, d.level, d.dynamic, d.movement = (state["feeling"], state["level"],
                                                     state["dynamic"], state["movement"])
        timing = DYNAMICS[state["dynamic"]]["timing"] if state["dynamic"] else smooth
        return MoveToTarget(d, path_arc=PI / 2 if style == "arc" else 0, rate_func=timing)

    def _movements(self, dancers, formation, keep_order, style, changes, **options):
        points = self._points(formation, len(dancers), **options)
        if keep_order:
            # Dancer 1 -> spot 1, dancer 2 -> spot 2, and so on.
            assignment = list(zip(dancers, points))
        else:
            # Everyone gets the spot that makes the group's total path shortest
            cost = np.array([[np.sum((d.position() - p) ** 2) for p in points]
                             for d in dancers])
            rows, cols = linear_sum_assignment(cost)
            assignment = [(dancers[r], points[c]) for r, c in zip(rows, cols)]
        return [self._transition(d, p, changes, style) for d, p in assignment]

    def _play(self, animations, style, counts):
        if style == "one by one":
            self.play(LaggedStart(*animations, lag_ratio=0.25),
                      run_time=self._seconds(counts))
        else:
            self.play(*animations, run_time=self._seconds(counts))

    # ------------------------------------------------------------ what you use
    #
    # feeling / level / dynamic / movement are optional everywhere:
    #   leave it out  -> stays as it was
    #   "none"        -> removes dynamic or movement

    def start(self, formation, feeling=None, level=None, dynamic=None, movement=None,
              **options):
        """Puts all dancers straight into a formation (no animation)."""
        changes = dict(feeling=feeling, level=level, dynamic=dynamic, movement=movement)
        for d, p in zip(self.dancers, self._points(formation, len(self.dancers), **options)):
            self._transition(d, p, changes, "together")
            d.become(d.target)
        self.add(*self.dancers)

    def move(self, formation, who=None, counts=8, style="together", keep_order=False,
             feeling=None, level=None, dynamic=None, movement=None, **options):
        """
        Moves dancers into a new formation.
          formation  : the name, e.g. "circle"
          who        : who moves (None = everyone, or e.g. [1, 2, 3])
          counts     : how long the transition takes, in counts
          style      : "together", "one by one" or "arc"
          keep_order : False = shortest path, True = fixed spots by number
          feeling, level, dynamic, movement : change these at the same time
        """
        changes = dict(feeling=feeling, level=level, dynamic=dynamic, movement=movement)
        self._play(self._movements(self._pick(who), formation, keep_order, style, changes,
                                   **options), style, counts)

    def change(self, who=None, counts=2, feeling=None, level=None, dynamic=None,
               movement=None):
        """Changes feeling / level / dynamic / movement without moving anyone."""
        changes = dict(feeling=feeling, level=level, dynamic=dynamic, movement=movement)
        self.play(*[self._transition(d, d.position(), changes, "together")
                    for d in self._pick(who)],
                  run_time=self._seconds(counts))

    def solo(self, number, group="semicircle", spot=(0, -1.8), counts=8, style="together",
             feeling=None, level=None, dynamic=None, movement=None):
        """
        One dancer comes forward while the rest form a group behind.
        feeling / level / dynamic / movement apply to the soloist only.
        """
        rest = [d for d in self.dancers if d.number != number]
        animations = self._movements(rest, group, False, style, {})
        changes = dict(feeling=feeling, level=level, dynamic=dynamic, movement=movement)
        animations += self._movements([self.dancer(number)], [F.point(*spot)], True,
                                      style, changes)
        self._play(animations, style, counts)

    def circle_around(self, who=None, around=None, turns=1, counts=8,
                      direction="counterclockwise"):
        """
        Dancers travel together along a circle, like a turning wheel.
          around    : None = the middle of the group,
                      3 = around dancer 3, (x, y) = around that spot
          turns     : 1 = a full circle, 0.5 = half, 2 = twice round
          direction : "counterclockwise" or "clockwise" (seen from above)
        """
        dancers = self._pick(who)
        if around is None:
            centre = np.mean([d.position() for d in dancers], axis=0)
        elif isinstance(around, int):
            centre = self.dancer(around).position()
            dancers = [d for d in dancers if d.number != around]
        else:
            centre = F.point(*around) + STAGE_CENTRE
        sign = -1 if direction == "clockwise" else 1

        reach = max(np.linalg.norm(d.position() - centre) for d in dancers)
        c = centre - STAGE_CENTRE
        if abs(c[0]) + reach > F.STAGE_WIDTH / 2 or abs(c[1]) + reach > F.STAGE_DEPTH / 2:
            print("\n>>> Warning: circle_around will take some dancers off the stage\n")

        def path(d, start, alpha):
            return centre + rotate_vector(start - centre, sign * TAU * turns * alpha)

        self._circling(dancers, counts, self._timing, path)

    def circle_pairs(self, pairs=None, turns=1, counts=8, direction="counterclockwise"):
        """
        Several pairs (or small groups) circle around each other at the same time.
          pairs : e.g. [(1, 2), (3, 4)] or a trio [(1, 2, 3), (4, 5)]
                  None = 1+2, 3+4, 5+6 ... (an odd dancer out stays still)
        """
        if pairs is None:
            numbers = [d.number for d in self.dancers]
            pairs = [tuple(numbers[i:i + 2]) for i in range(0, len(numbers) - 1, 2)]
        sign = -1 if direction == "clockwise" else 1

        centres = {}
        for group in pairs:
            centre = np.mean([self.dancer(n).position() for n in group], axis=0)
            for n in group:
                centres[n] = centre

        def path(d, start, alpha):
            centre = centres[d.number]
            return centre + rotate_vector(start - centre, sign * TAU * turns * alpha)

        dancers = [self.dancer(n) for n in centres]
        self._circling(dancers, counts, self._timing, path)

    def circle_on_spot(self, who=None, size=0.6, turns=1, counts=8,
                       direction="counterclockwise"):
        """Each dancer walks a small circle and ends where they started."""
        sign = -1 if direction == "clockwise" else 1

        def path(d, start, alpha):
            loop_centre = start + UP * size / 2
            return loop_centre + rotate_vector(DOWN * size / 2, sign * TAU * turns * alpha)

        self._circling(self._pick(who), counts, lambda d: smooth, path)

    def hold(self, counts=8):
        """Stand still for a number of counts."""
        self.wait(self._seconds(counts))
