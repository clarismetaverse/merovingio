"""Construct experience from the v0.9 lines. No changes to the test crossing."""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations

from ..line_sweep.geometry import Line, make_scene, meet, minus, relative, evaluate
from ..line_sweep.model import tick

QUESTIONS = {
    'local': 'Confrontare i settori opposti in O',
    'triangle': 'Chiudere due raggi con una terza retta',
    'transfer': 'Cercare un altro incrocio sulla stessa retta',
    'strip': 'Accostare due tagli della stessa fascia',
    'exchange': 'Scambiare i ruoli di supporti e trasversali',
    'diagonal': 'Rileggere un raggio come diagonale di due triangoli',
}
STAGES = ('Incrocio', 'Triangolo', 'Parallele', 'Due tagli', 'Parallelogramma', 'Diagonale')
KEYS = tuple(QUESTIONS)
SLOPES = (-150,-135,-125,-110,-100,-90,-80,-70,-60,-50,-40, 100,110,125,135,150)
PRIMARY = -110


@dataclass(frozen=True)
class Crossing:
    elements: tuple[str, str]
    acute: int


@dataclass(frozen=True)
class Episode:
    key: str
    members: tuple[tuple[str,str], ...]
    contacts: tuple[Crossing,...]


def acute(a, b):
    value = relative(a.direction, b.direction)
    return tick(min(value,180-value))


def query(s=PRIMARY, fresh=False):
    lines, cuts, names = make_scene(s,0,2)
    if not cuts:
        raise ValueError('test crossing must be in the observation window')
    return Crossing(('x','y') if fresh else ('p','q'), acute(*(lines[k] for k in names)))


def episode(key, lines, roles, pairs):
    members = tuple(sorted(roles.items()))
    contacts = []
    for a,b in pairs:
        assert meet(lines[a],lines[b]) is not None
        contacts.append(Crossing((a,b),acute(lines[a],lines[b])))
    return Episode(key,members,tuple(contacts))


def curriculum(diagonal='AC'):
    """Only newly annotated groups are committed. Every angle comes from the figure."""
    if diagonal not in ('AC','BD'):
        raise ValueError('unknown diagonal')
    def lines(s,t,count):
        scene,_,names=make_scene(s,t,count)
        return {k:scene[n] for k,n in zip('pquv',names)}
    start=lines(PRIMARY,0,2)
    triangle={**start,'u':lines(0,0,3)['u']}
    strip=lines(0,20,4)
    cell=lines(0,0,4)
    raw,_,names=make_scene(0,0)
    a,b,c,d=evaluate(raw,names)['vertices']
    x,y=(a,c) if diagonal=='AC' else (b,d)
    final={**cell,'h':Line(x,minus(y,x))}
    cuts=[(p,t) for p in 'pq' for t in 'uv']
    return (
        episode('local',start,dict.fromkeys('pq','arm'),[('p','q')]),
        episode('triangle',triangle,dict.fromkeys('pqu','boundary'),combinations('pqu',2)),
        episode('transfer',cell,{'p':'support','q':'support','u':'cut'},[('p','u'),('q','u')]),
        episode('strip',strip,{'p':'support','q':'support','u':'cut','v':'cut'},cuts),
        episode('exchange',cell,dict.fromkeys('pquv','support_and_cut'),cuts),
        episode('diagonal',final,{**dict.fromkeys('pquv','side'),'h':'shared_side'},
                [(k,'h') for k in 'pquv']),
    )


def diagram(s=PRIMARY):
    lines,cuts,names=make_scene(s,0,2)
    point,=cuts.values()
    return {'s':s,'o':float(point[0]),'acute':query(s).acute/10,
            'directions':[[str(a) for a in lines[key].direction] for key in names],
            'origins':[[str(a) for a in lines[key].origin] for key in names]}
