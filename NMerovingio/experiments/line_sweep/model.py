"""Enumerate transversal readings, compose reciprocal bindings and score them."""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from math import sqrt
from random import Random

from ..vector_composition.core import BinaryVSA

WIDTH = 12  # degrees, divides 180
RESOLUTION = 10  # ticks per degree
PERIOD = 180 * RESOLUTION
WINDOW = WIDTH * RESOLUTION
THRESHOLD = .70


def tick(angle):
    return round(angle*RESOLUTION) % PERIOD


def distance(a, b):
    return min((a-b) % PERIOD, (b-a) % PERIOD)


def perturb(contacts, sigma, rng):
    """One local error per physical crossing. Reverse readings stay coherent."""
    out = {}
    for a, b in sorted(contacts):
        if a >= b:
            continue
        point, angle = contacts[a,b]
        x = (angle + rng.gauss(0, sigma)) % 180
        out[a,b] = point, x
        out[b,a] = point, (-x) % 180
    return out


@dataclass(frozen=True)
class Reading:
    carriers: tuple[str, str]
    cuts: tuple[str, ...]
    left: tuple[int, ...]
    right: tuple[int, ...]

    def reversed_roles(self, other):
        return self.carriers == other.cuts and self.cuts == other.carriers


def readings(contacts):
    """All pairs of carriers observed through distinct cuts, without point labels."""
    lines = sorted({a for a, _ in contacts})
    for a, b in combinations(lines, 2):
        cuts = [t for t in lines if (t,a) in contacts and (t,b) in contacts
                and contacts[t,a][0] != contacts[t,b][0]]
        for k in (1, 2):
            for subset in combinations(cuts, k):
                if len({contacts[t,x][0] for t in subset for x in (a,b)}) != 2*k:
                    continue
                def packet(line):
                    return tuple(tick(contacts[t,line][1]) for t in subset)
                yield Reading((a,b), subset, packet(a), packet(b))


def compose(groups):
    """Reciprocal role exchange must refer to the same four physical identities."""
    index = {(r.carriers, r.cuts): r for r in groups if len(r.cuts) == 2}
    for (a, b), first in index.items():
        if a < b and (b, a) in index:
            yield first, index[b,a]


class Symbolic:
    """Role-keyed equality, or its graded counterpart with the same angular kernel."""
    def __init__(self, graded=False):
        self.graded = graded

    def score(self, r):
        diffs = [distance(a,b) for a,b in zip(r.left, r.right, strict=True)]
        return sum(max(0., 1-d/WINDOW) if self.graded else float(d == 0)
                   for d in diffs)/len(diffs)


class Vector:
    """Signed superpositions of angular codes bound to the identity of each cut.

    Each bipolar coordinate uses an independently shifted circular partition.
    Values in one bin share a bit, different bins have independent random bits.
    The expected dot product of two single codes is a triangular kernel.
    """
    def __init__(self, dimensions=2048, seed=0, bind=True):
        self.vsa = BinaryVSA(dimensions, seed)
        self.bind = bind
        rng = Random(f'shifts/{seed}/{dimensions}')
        masks = [0]*WINDOW
        for bit in range(dimensions):
            masks[rng.randrange(WINDOW)] |= 1 << bit
        # prefix[x] covers all coordinates with an offset strictly below x.
        self.prefix = [0]
        for mask in masks:
            self.prefix.append(self.prefix[-1] | mask)
        self.bins = [self.vsa.atom('angle/'+str(i)) for i in range(PERIOD//WINDOW)]

    def angle(self, x):
        i, offset = divmod(x, WINDOW)
        early = self.prefix[WINDOW-offset]
        return (self.bins[i] & early) | (self.bins[(i+1) % len(self.bins)] & ~early)

    def packet(self, cuts, angles):
        return tuple(self.vsa.bind(self.vsa.atom('cut/'+t), self.angle(x))
                     if self.bind else self.angle(x) for t,x in zip(cuts, angles, strict=True))

    def score(self, r):
        left = self.packet(r.cuts, r.left)
        right = self.packet(r.cuts, r.right)
        sim = self.vsa.similarity
        if len(left) == 1:
            return sim(left[0],right[0])
        # Exact dot and norms of the two sums, evaluated via bipolar Gram products.
        norm = sqrt((2+2*sim(*left))*(2+2*sim(*right)))
        dot = sum(sim(a,b) for a in left for b in right)
        return min(1., max(-1., dot/norm)) if norm else 0.


def compare(engine, cell):
    x, y = (engine.score(r) for r in cell)
    return x, y, min(x,y)


def credit(scores, target):
    """One available proposal. Split ties evenly instead of relying on ID order."""
    best = max(scores)
    winners = [i for i,x in enumerate(scores) if abs(x-best) < 1e-12]
    return (1/len(winners) if target in winners else 0.), len(winners)
