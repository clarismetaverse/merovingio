"""Rational constructions and a separate geometric evaluator, never used to score."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations
from math import atan2, degrees
from random import Random

Point = tuple[F, F]


def add(p, q):
    return p[0]+q[0], p[1]+q[1]


def minus(p, q):
    return p[0]-q[0], p[1]-q[1]


def scale(k, p):
    return k*p[0], k*p[1]


def cross(p, q):
    return p[0]*q[1]-p[1]*q[0]


@dataclass(frozen=True)
class Line:
    origin: Point
    direction: Point


def meet(a, b):
    denom = cross(a.direction, b.direction)
    if denom == 0:
        return None
    t = cross(minus(b.origin, a.origin), b.direction)/denom
    return add(a.origin, scale(t, a.direction))


def make_scene(s, t, count=4, extra=None, variant=0):
    """s,t in hundredths of slope. The last line can compete for two cuts."""
    if count not in (2, 3, 4) or (count > 2 and abs(s) > 24) or abs(t) > 24:
        raise ValueError('outside the construction domain')
    origin = F(0), F(0)
    b = F(4), F(0)
    d = F(13, 20), F(12, 5)
    v = add(d, scale(F(t, 100), (d[1], -d[0])))
    carriers = [Line(origin, (F(1), F(0))), Line(d, (F(1), F(s, 100))),
                Line(origin, d), Line(b, v)][:count]
    if extra is not None:
        if count != 4:
            raise ValueError('a competitor requires the full scene')
        carriers.append(Line((F(0), F(-3, 2)), (F(1), F(extra, 100))))
    # The visible input is the set of contacts in a finite patch. In particular,
    # nonintersection inside the patch is never labelled as parallelism.
    cuts = {}
    for i, j in combinations(range(len(carriers)), 2):
        pt = meet(carriers[i], carriers[j])
        if pt is not None and -2 <= pt[0] <= 7 and -3 <= pt[1] <= 5:
            cuts[i, j] = pt
    # Similarities move the patch with the scene. The model receives opaque IDs.
    names = [f'r{i}' for i in range(len(carriers))]
    rng = Random(variant)
    if variant:
        rng.shuffle(names)
    a, b = (1, 0) if not variant else (rng.randint(1, 8), rng.randint(-7, 7))
    def transform(pt):
        x, y = pt
        if variant % 2:
            x = -x
        return a*x-b*y, a*y+b*x
    lines = {names[i]: Line(transform(line.origin),
                            scale(-1 if variant and rng.randrange(2) else 1, transform(line.direction)))
             for i, line in enumerate(carriers)}
    return lines, {tuple(sorted((names[i], names[j]))): transform(p) for (i,j), p in cuts.items()}, names


def relative(t, u):
    """Directed angle of two unoriented lines in degrees modulo 180."""
    return round(degrees(atan2(float(cross(t, u)), float(t[0]*u[0]+t[1]*u[1]))) % 180, 9) % 180


def observe(lines, cuts):
    """Read only local contact, point identity and orientation at a crossing."""
    ids = {p: i for i, p in enumerate(sorted(set(cuts.values())))}
    return {(a, b): (ids[p], relative(lines[a].direction, lines[b].direction))
            for pair, p in cuts.items() for a, b in (pair, pair[::-1])}


def evaluate(lines, names):
    """Independent exact test on the generating carriers, without learned scores."""
    p, q, u, v = (lines[k] for k in names[:4])
    a, b, c, d = (meet(x, y) for x,y in ((p,u), (p,v), (q,v), (q,u)))
    closed = len({a,b,c,d}) == 4 and None not in (a,b,c,d)
    checks = [cross(x.direction, y.direction) == 0 for x,y in ((p,q), (u,v))]
    midpoint = closed and add(a,c) == add(b,d)
    if closed:
        assert midpoint == all(checks)
    return {'pairs': checks, 'both': closed and all(checks), 'midpoint': midpoint,
            'vertices': (a,b,c,d)}


def diagonal(lines, names):
    """Interior angles BAC, DCA and DAC, BCA, only after the comparison."""
    p, q, u, v = (lines[k] for k in names[:4])
    a, b, c, d = meet(p,u), meet(p,v), meet(q,v), meet(q,u)
    def inside(x, o, y):
        i, j = minus(x,o), minus(y,o)
        return round(degrees(atan2(abs(float(cross(i,j))),float(i[0]*j[0]+i[1]*j[1]))),9)
    return [(inside(b,a,c),inside(d,c,a)),(inside(d,a,c),inside(b,c,a))]
