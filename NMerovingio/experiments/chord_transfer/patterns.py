"""No coordinates, object types, labels, or test-dependent actions in this module."""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations

from ..vector_composition.core import BinaryVSA


def edge(x,y):
    return tuple(sorted((x,y)))


def links(points):
    return frozenset(edge(x,y) for x,y in combinations(points,2))


@dataclass(frozen=True)
class Workspace:
    points: tuple[str,...]
    strokes: tuple[tuple[str,...], ...]
    equal: tuple[tuple[tuple[str,str],...], ...] = ()
    right: tuple[tuple[str,str,str], ...] = ()

    @property
    def drawn(self):
        return frozenset(e for stroke in self.strokes for e in links(stroke))


@dataclass(frozen=True)
class Packet:
    actions: tuple[tuple[str,str],...]
    features: tuple[tuple[str,str],...]


def proposals(w):
    # All unordered pairs of absent straight segments, even disjoint ones.
    missing=sorted(links(w.points)-w.drawn)
    return tuple(describe(w,pair) for pair in combinations(missing,2))


def describe(w,pair):
    """Generic relational cues for completing two edges in any straight-line graph."""
    vertices=set(pair[0]+pair[1])
    common=set(pair[0]) & set(pair[1])
    rest=vertices-common
    drawn=w.drawn
    equal=any(set(pair)<=set(g) for g in w.equal)
    base=len(rest)==2 and edge(*rest) in drawn
    pivots=[]
    if common:
        hub,=common
        a,b=sorted(rest)
        for stroke in w.strokes:
            if a not in stroke or b not in stroke:
                continue
            lo,hi=sorted([stroke.index(a),stroke.index(b)])
            for f in stroke[lo+1:hi]:
                if edge(hub,f) in drawn:
                    pivots.append(f)
    split=any(any({edge(a,f),edge(b,f)}<=set(g) for g in w.equal) for f in pivots)
    orth=any((f,hub,a) in w.right or (f,hub,b) in w.right for f in pivots)
    closed=sum(any(edge(x,z) in drawn and edge(y,z) in drawn for z in w.points if z not in (x,y))
               for x,y in pair)
    features={'joint':bool(common),'opposite_link':base,'two_paths':closed==2,
              'interior_link':bool(pivots),'equal_new':equal,'equal_parts':split,'orthogonal':orth}
    return Packet(tuple(sorted(pair)),tuple((name,'yes' if v else 'unknown') for name,v in features.items()))


def triangle_lessons():
    """Only complete divided triangles. Remove every pair of drawn elementary edges."""
    lessons=[]
    for i,(iso,mark) in enumerate(((True,'halves'),(True,'right'),(True,'none'),
                                   (False,'halves'),(False,'right'),(False,'none'))):
        x,y,z,f=[f'e{i}_{name}' for name in 'xyzf']
        segments=sorted((edge(x,y),edge(x,z),edge(y,f),edge(f,z),edge(x,f)))
        equal=[]
        if iso:
            equal.append((edge(x,y),edge(x,z)))
        if mark=='halves':
            equal.append((edge(y,f),edge(z,f)))
        right=((f,x,y),(f,x,z)) if mark=='right' else ()
        for removed in combinations(segments,2):
            kept=set(segments)-set(removed)
            strokes=[]
            if {edge(y,f),edge(f,z)}<=kept:
                strokes.append((y,f,z))
                kept-={edge(y,f),edge(f,z)}
            strokes.extend(sorted(kept))
            # A segment bisection mark or a right angle requires the drawn
            # pieces. The equal reach of the two arms is a prior constraint.
            visible_equal=[g for g in equal if g==(edge(x,y),edge(x,z)) or
                           all(e not in removed for e in g)]
            visible_right=tuple((p,a,b) for p,a,b in right if
                                edge(p,a) not in removed and edge(p,b) not in removed)
            w=Workspace((x,y,z,f),tuple(strokes),tuple(visible_equal),visible_right)
            lessons.append((w,describe(w,removed)))
    return tuple(lessons)


class Memory:
    """Compare with a bank of masked triangle completions. Scores are not probabilities."""
    def __init__(self,kind='graded',dimension=8192,seed=0,rule='positive'):
        if kind not in ('exact','graded','vector'):
            raise ValueError('unknown scorer')
        if rule not in ('positive','dense'):
            raise ValueError('unknown matching rule')
        self.kind,self.rule=kind,rule
        self.vsa=BinaryVSA(dimension,seed)
        self.bank=[]
        self._codes={}
        self._cache={}

    def observe(self,packets):
        for packet in packets:
            row=self.pattern(packet)
            if row:
                self.bank.append(row)
        self._cache.clear()

    def pattern(self,packet):
        if self.rule=='dense':
            return packet.features
        return tuple((k,v) for k,v in packet.features if v=='yes')

    def code(self,pattern):
        if pattern not in self._codes:
            self._codes[pattern]=self.vsa.encode(dict(pattern))
        return self._codes[pattern]

    def score(self,packet):
        f=self.pattern(packet)
        if f not in self._cache:
            if self.rule=='positive':
                if self.kind=='exact':
                    values=[float(set(row)<=set(f)) for row in self.bank]
                elif self.kind=='graded':
                    values=[len(set(f)&set(row))/len(row) if row else 0. for row in self.bank]
                else:
                    # Projection on the bipolar sum of each positive memory.
                    # Summing the pairwise Gram terms is exactly distributive.
                    def bit(k):
                        return self.vsa.bind(self.vsa.atom('role:'+k[0]),self.vsa.atom('value:'+k[1]))
                    votes={k:sum(self.vsa.similarity(bit(k),bit(x)) for x in f)
                           for k in {v for row in self.bank for v in row}}
                    values=[sum(votes[k] for k in row)/len(row) if row else 0. for row in self.bank]
            elif self.kind=='vector':
                v=self.code(f)
                values=[self.vsa.similarity(v,self.code(row)) for row in self.bank]
            elif self.kind=='graded':
                values=[sum(a==b for a,b in zip(f,row,strict=True))/len(f) for row in self.bank]
            else:
                values=[float(f==row) for row in self.bank]
            self._cache[f]=sum(values)/len(values) if values else 0.
        return self._cache[f]

    def rank(self,packets):
        return sorted(((self.score(p),p) for p in packets), key=lambda x:-x[0])
