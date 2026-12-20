"""Twist 3 (our group's rule, approved by the instructor): tidal fords.

Ford cells flood at high tide. The tide follows its own cycle (`period` steps), and during the
high-tide phases no move may enter a ford cell, including a drift into one. The tide shares the
time phase with the wind, so the state's clock becomes lcm(4, 6) = 12 and the planner has to time
its river crossings against both cycles. The twist only forbids moves, so it never makes a cell
cheaper and every heuristic stays admissible and consistent. It also adds a 'wait' action, so a
van next to a flooded ford can wait for low tide instead of being trapped.
"""
from .base import Twist


class TidalFords(Twist):
    name = "tidal_fords"
    static = True
    allows_wait = True         # the van may wait for the tide to fall

    def __init__(self, period=6, high_tide_phases=(3, 4, 5)):
        self.period = int(period)
        self.high = set(int(p) for p in high_tide_phases)

    def bind(self, world):
        super().bind(world)
        from ..instance import TERRAINS
        self.ford = TERRAINS.index("ford")
        return self

    def apply(self, move, state=None, problem=None):
        if move.t % self.period in self.high:
            for cell in move.cells:
                if self.world.terrain_at(cell) == self.ford:
                    return False
        return True

    def describe(self):
        return f"tidal fords: period {self.period}, flooded in phases {sorted(self.high)}"
