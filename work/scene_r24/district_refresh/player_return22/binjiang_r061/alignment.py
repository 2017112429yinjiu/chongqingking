"""Plan and grades of the river-side deck and the separate loading street, in ENU."""
import json
from functools import lru_cache
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
MAP = json.loads((HERE / 'map-registration.json').read_bytes())
TRACK = sorted(tuple(p['en']) for p in MAP['historical_track'])
RIVER = sorted(tuple(p) for p in MAP['ways']['59146737']['en'])
WEST, EAST = -42., 259.
SERVICE_WEST, SERVICE_EAST = 58., 214.
SOUTH, NORTH = -6.25, 2.32


def interp(x, pairs):
    return float(np.interp(x, [p[0] for p in pairs], [p[1] for p in pairs]))


def ease(x):
    t = max(0., min(1., x))
    return t*t*(3.-2.*t)


def centre(e):
    if e >= TRACK[0][0]:
        return interp(e, TRACK)
    gap = TRACK[0][1] - interp(TRACK[0][0], RIVER)
    return interp(e, RIVER) + gap * ease((e+26.)/(TRACK[0][0]+26.))


def en(e, lateral=0.):
    return e, centre(e) + lateral


class Grades:
    def __init__(self, parent):
        self.parent = parent

    def existing(self,e,t):
        return self.parent.section(*en(min(249.8,max(-249.8,e)),t))

    def upper(self,e,t):
        # Game vertical datum, tied to the traversable west street. Absolute survey
        # heights are unavailable. The rising east reach keeps the lower street open.
        level = interp(e,[(-42.,2.25),(-26.,2.10),(-8.,2.35),(38.,3.74),(84.,3.92),
                          (118.,3.63),(142.,3.66),(164.,4.23),(192.,6.15),(218.,7.55),(259.,9.05)])
        crossfall = -.012*abs(t+1.75)
        tie = ease((e+40.)/18.)
        roadbed = self.existing(e,t)[0] + .010
        return (1.-tie)*roadbed + tie*(level+crossfall) if tie < 1. else level+crossfall

    @lru_cache(maxsize=4096)
    def lower_crown(self,e):
        checks = [self.existing(e,t) for t in (-4.8,-3.,-1.5,0.,1.4,2.75)]
        return max(max(soil, ramp) for soil,_,ramp in checks) + .095

    def lower(self,e,t):
        base=self.lower_crown(e)
        natural,bank,ramp=self.existing(e,t)
        u=base+(t-2.75)*.010
        if t>2.75:
            u=max(u+.05, natural+.095, ramp+.10)
        if t < -4.8:
            at_edge=max(natural,bank,ramp)+.065
            blend=ease((-t-4.8)/2.5)
            u=max(natural+.045, u+(at_edge-u)*blend)
        # The loading street meets bare ground to the river side of an older,
        # higher lane. Its optical river skin is not wheel support. Start just
        # beneath the measured physical surface and run into it tangentially.
        end = ease((e-SERVICE_WEST)/15.) * ease((SERVICE_EAST-e)/15.)
        if end == 1.:
            return u
        threshold = max(natural, ramp) - .012
        return threshold + (u - threshold) * end
