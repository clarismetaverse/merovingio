"""No geometry names, target predicates or candidate actions in the learner."""
from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from math import sqrt

from NMerovingio.experiments.vector_composition.core import BinaryVSA


@dataclass(frozen=True)
class Field:
    focus: tuple
    # (primitive ID of a kind, unordered collection of incident point IDs)
    objects: tuple


def encode(field, order=None):
    """Project every object onto the roles currently attended to, with multiplicity."""
    if len(set(field.focus)) != len(field.focus):
        raise ValueError('distinct focal points required')
    slots = dict(zip(field.focus, ['v'] + ['e']*(len(field.focus)-1)))
    packet = Counter()
    for kind, points in field.objects:
        roles = sorted(slots[p] for p in set(points) if p in slots)
        if order is None:
            if roles:
                packet[kind, ''.join(roles)] += 1
        else:
            for n in range(1, min(len(roles), order)+1):
                for sub in combinations(roles,n):
                    packet[kind, ''.join(sub)] += 1
    return packet


class Space:
    """One running sum of normalized observations, with no list of goals."""
    def __init__(self, method='symbolic', dim=8192, seed=0, order=None):
        self.method, self.order = method, order
        self.vsa = BinaryVSA(dim,seed)
        self.s = Counter()
        self.seen = set()
        self.products = {}

    def product(self,a,b):
        if self.method!='vector':
            return float(a==b)
        if (a,b) not in self.products:
            def atom(key):
                return self.vsa.bind(self.vsa.atom('kind/'+str(key[0])),
                                     self.vsa.atom('slot/'+key[1]))
            self.products[a,b]=self.vsa.similarity(atom(a),atom(b))
        return self.products[a,b]

    def dot(self,x,y):
        return sum(m*n*self.product(a,b) for a,m in x.items() for b,n in y.items())

    def norm(self,x):
        return sqrt(max(0.,self.dot(x,x)))

    def learn(self,field):
        row=encode(field,self.order)
        if self.method=='exact':
            self.seen.add(tuple(sorted(row.items())))
        length=self.norm(row)
        if length:
            self.s.update({k:v/length for k,v in row.items()})

    def read(self,field):
        row=encode(field,self.order)
        if self.method=='exact':
            return float(tuple(sorted(row.items())) in self.seen)
        denom=self.norm(self.s)*self.norm(row)
        return self.dot(self.s,row)/denom if denom else 0.

    def direction(self):
        """Unlabelled projections, including only atoms actually encountered."""
        norm=self.norm(self.s)
        return {str(k[0])+'/'+k[1]:self.dot(self.s,{k:1})/norm for k in sorted(self.s)} if norm else {}
