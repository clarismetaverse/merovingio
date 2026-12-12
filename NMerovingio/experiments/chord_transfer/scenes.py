"""Geometry and hidden evaluation information belong to the experiment, never the scorer."""
from __future__ import annotations

from dataclasses import dataclass
from math import cos,sin,pi,sqrt
from random import Random

from .patterns import Workspace, edge

CASES=('lines','centre','circle','extra','second_chord','bare','false_hub','off_centre','two_marks')
PREMISES=('midpoint','right')


@dataclass(frozen=True)
class Test:
    visible: Workspace
    labels: dict
    positions: dict
    expected: tuple
    origin: tuple
    radius: float


def scene(case='circle',premise='midpoint',variant=0):
    if case not in CASES or premise not in PREMISES:
        raise ValueError('unknown scene')
    rng=Random(1700+variant)
    h=.38 if not variant else rng.uniform(.14,.81)
    dx=sqrt(1-h*h)
    coords={'O':(0.,0.),'A':(-dx,-h),'B':(dx,-h),'M':(0.,-h),
            'C':(0.,1.),'D':(0.,-1.)}
    strokes=[('A','M','B'),('C','O','M','D')]
    rim=list('ABCD')
    if case=='extra':
        coords.update({'P':(-.8,.6),'Q':(.8,.6),'X':(.26,.32)})
        rim+=['P','Q']
    if case=='false_hub':
        coords['X']=(0.,.31)
        strokes=[('A','M','B'),('C','X','O','M','D')]
    if case in ('second_chord','two_marks'):
        coords.update({'P':(-.8,.6),'Q':(.8,.6),'N':(0.,.6)})
        strokes=[('A','M','B'),('C','N','O','M','D'),('P','N','Q')]
        rim+=['P','Q']
    if case=='bare':
        coords={k:coords[k] for k in 'OABCD'}
        strokes=[('A','B')]
    if case=='off_centre':
        # The perpendicular still bisects the chord. Hide the centre as a landmark
        # and mark a different point of the same axis. No radial marks are supplied.
        coords.pop('O')
        coords['X']=(0.,.31)
        strokes=[('A','M','B'),('C','X','M','D')]
    keys=list(coords)
    ids=[f'node{variant}_{i}' for i in range(len(keys))]
    rng.shuffle(ids)
    labels=dict(zip(keys,ids))
    angle=0 if not variant else rng.uniform(-pi,pi)
    radius=1 if not variant else rng.uniform(.2,7)
    origin=(0.,0.) if not variant else (rng.uniform(-5,5),rng.uniform(-5,5))
    def transform(x,y):
        if variant%2:
            x=-x
        return (origin[0]+radius*(x*cos(angle)-y*sin(angle)),
                origin[1]+radius*(x*sin(angle)+y*cos(angle)))
    positions={labels[k]:transform(*p) for k,p in coords.items()}
    def seg(a,b):
        return edge(labels[a],labels[b])
    hub='X' if case in ('false_hub','off_centre') else 'O'
    equal=[]
    if case=='centre':
        # A marked midpoint of the diameter, without a metric bridge to A and B.
        equal.append(tuple(sorted(seg('O',k) for k in 'CD')))
    elif case not in ('lines','off_centre'):
        # General common-distance relation, INCLUDING every marked point of the rim.
        equal.append(tuple(sorted(seg(hub,k) for k in rim)))
    right=[]
    if case!='bare':
        if premise=='midpoint':
            equal.append(tuple(sorted([seg('A','M'),seg('M','B')])))
        else:
            for a in ('A','B'):
                for x in strokes[1]:
                    if x!='M':
                        right.append((labels['M'],labels[x],labels[a]))
        if case=='two_marks':
            if premise=='midpoint':
                equal.append(tuple(sorted([seg('P','N'),seg('N','Q')])))
            else:
                right.extend((labels['N'],labels[x],labels[a]) for a in ('P','Q')
                             for x in strokes[1] if x!='N')
    paths=[]
    for stroke in strokes:
        path=tuple(labels[k] for k in stroke)
        paths.append(path if rng.randrange(2) else path[::-1])
    rng.shuffle(paths)
    visible=Workspace(tuple(sorted(ids)),tuple(paths),tuple(equal),tuple(right))
    expected=tuple(sorted((seg('O','A'),seg('O','B')))) if 'O' in labels else ()
    return Test(visible,labels,positions,expected,origin,radius)
