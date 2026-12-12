"""
MY CHOREOGRAPHY
===============
Run in the terminal:
    manim -ql my_piece.py MyPiece

Change DANCERS to decide how many dancers you have.
Time is measured in counts. With BPM = 120, 8 counts = 4 seconds.

Formations: "line", "diagonal", "circle", "semicircle", "triangle",
            "wedge", "square", "flower", "v", "rows", "pairs",
            "cluster", "random"
Styles:     "together", "one by one", "arc"

Colour = feeling:  "neutral", "joy", "anxiety", "sadness", "anger", "calm",
                   "fear", "confusion", "sexy"
Shape  = level:    "floor" (square), "standing" (circle), "air" (triangle)
Border = dynamic:  "sustained", "impulse", "impact", "suspend",
                   "swing", "collapse", "shaking"
Text   = movement: anything you write, e.g. "waves", "isolation", "tracing"

feeling / level / dynamic / movement are all optional:
  leave it out -> stays as it was,  "none" -> removes dynamic or movement

Where on stage:   at="top left", "top", "top right", "left", "centre", "right",
                  "bottom left", "bottom", "bottom right"   (bottom = audience)
                  or exact spot: at=(x, y)   x from -5.4 to 5.4, y from -2.4 to 2.4
                  e.g. self.move("cluster", at="top left")
Own spots:        self.move([(-4, 2), (0, 0), (4, 2)], who=[1, 2, 3])

Circles:          self.circle_around()                    whole group turns like a wheel
                  self.circle_around(around=3, turns=0.5) around dancer 3, half a turn
                  self.circle_on_spot(who=[1, 2])         small loop on own spot
                  self.circle_pairs()                     1+2, 3+4 ... circle each other at once
                  self.circle_pairs([(1, 2), (3, 4, 5)])  choose pairs (or trios) yourself
"""
from choreography import Choreography


class MyPiece(Choreography):
    DANCERS = 9
    BPM = 120
    SHOW_MOVEMENT = True

    def construct(self):
        self.start("line")
        self.hold(4)

        self.move("circle", feeling="joy", dynamic="sustained", movement="waves")

        self.move("random", seed=7, style="one by one",
                  feeling="anxiety", dynamic="impulse", movement="isolation")
        self.change(dynamic="shaking")
        self.move("cluster", counts=4, level="floor", dynamic="collapse", movement="none")

        self.move("triangle", style="arc", feeling="calm", level="standing", dynamic="swing")

        self.solo(3, feeling="joy", level="air", dynamic="suspend", movement="head leads")
        self.hold(4)

        self.move("pairs", keep_order=True, dynamic="impact", movement="tracing")
        self.change(who=[2, 4, 6, 8], level="floor")

        self.move("flower", feeling="joy", level="standing", dynamic="none", movement="none")
        self.hold(8)
