"""Persistent role memories and their matched symbolic and vector readouts."""
from __future__ import annotations

from dataclasses import asdict
from hashlib import sha256
from math import comb

from ..generative_memory.memory import ElementMemory, digest
from ..vector_blends.memory import BlendVectors
from ..line_sweep.model import Vector, WINDOW
from .episodes import KEYS, Crossing, Episode

MODES = ('full','frozen','static_elements','identity_only','shuffled','bound_angles')
METHODS = ('vector','graded','exact')
ALPHA = .5
ACCESS = .4


def gain(n):
    """Expected projection of majority of 2n+1 independent bipolar components."""
    return comb(2*n,n)/(4**n)


class Experience:
    def __init__(self, method='vector', mode='full', dim=8192, seed=0):
        if method not in METHODS or mode not in MODES:
            raise ValueError('unknown method or control')
        self.method, self.mode = method,mode
        self.events = {}
        self.memory = ElementMemory(BlendVectors(dim,seed),'line-history')
        self.angles = Vector(dim,seed) if method=='vector' else None
        self.active = {}
        self.vectors = {}
        self.changes = []
        self._strength = {}
        self._dist = {}

    def learn(self, event: Episode):
        if event.key in self.events:
            if self.events[event.key]!=event:
                raise ValueError('changing a registered episode requires a new history')
            return
        if self.mode=='frozen' and self.events:
            return
        if event.key not in KEYS or not event.members or not event.contacts:
            raise ValueError('missing episode data')
        self.events[event.key]=event
        # The group name is an opaque key. Question wording and probe angle are absent.
        bindings = [(role,name) for name,role in event.members]
        self.memory.record(event.key,asdict(event),bindings,'observed','event/'+event.key)
        updates = {}
        if self.mode!='static_elements' or len(self.events)==1:
            for name,role in event.members:
                self.active.setdefault(name,set()).add((event.key,role))
                if self.method=='vector':
                    old=self.vectors.get(name,self.memory.identity(name))
                    current=self.memory.vector(name)
                    self.vectors[name]=current
                    updates[name]={'changed_bits':(old^current).bit_count(),
                                   'fingerprint':sha256(current.to_bytes(
                                       self.memory.vsa.dimensions//8,'little')).hexdigest()}
                else:
                    updates[name]={'size':len(self.active[name]),'added':[event.key,role]}
        self.changes.append({'episode':event.key,'updates':updates})
        self._strength.clear()

    def membership(self, name, key):
        """Project the CURRENT element onto every role of an experienced group."""
        cache_key=(name,key)
        if cache_key in self._strength:
            return self._strength[cache_key]
        if name not in self.active:
            return 0.
        roles = sorted({role for _,role in self.events[key].members})
        if self.method == 'vector':
            vsa=self.memory.vsa
            scores=[vsa.similarity(self.vectors[name],self.memory.probe(key,r)) for r in roles]
            best=max(scores)
            # Absolute read threshold suppresses cross-talk. Correct for load
            # using number of memberships, without looking up which ones match.
            value=min(1.,best/gain(len(self.active[name]))) if best >= .10 else 0.
        else:
            value=float(any((key,r) in self.active[name] for r in roles))
        self._strength[cache_key]=value
        return value

    def affinity(self, a, b):
        if self.mode=='identity_only':
            return 0.
        if self.method=='exact':
            return float(a==b)
        if self.method=='graded':
            return max(0.,1-abs(a-b)/WINDOW)
        if (a,b) not in self._dist:
            vec=self.angles
            self._dist[a,b]=max(0.,vec.vsa.similarity(vec.angle(a),vec.angle(b)))
        return self._dist[a,b]

    def read(self, probe: Crossing, alpha=ALPHA):
        if not 0<=alpha<=1:
            raise ValueError('weight outside unit interval')
        rows={}
        for key in KEYS:
            if key not in self.events:
                rows[key]={'member':0.,'angle':0.,'support':0.}
                continue
            member=sum(self.membership(name,key) for name in probe.elements)/2
            contacts=self.events[key].contacts
            if self.mode=='bound_angles':
                # Strict autobiographical recall, preserving the owner's identity.
                angle=sum(max((self.affinity(probe.acute,c.acute) for c in contacts
                               if element in c.elements),default=0.)
                          for element in probe.elements)/2
            else:
                angle=max(self.affinity(probe.acute,c.acute) for c in contacts)
            rows[key]={'member':member,'angle':angle,'support':alpha*member+(1-alpha)*angle}
        if self.mode=='shuffled':
            # Leave the initial crossing alone. Rotate experienced associations,
            # preserving the total support and the available vocabulary.
            keys=[k for k in KEYS[1:] if k in self.events]
            for k,old in zip(keys, [rows[x] for x in keys[-1:]+keys[:-1]]):
                rows[k]=old
        total=sum(v['support'] for v in rows.values())
        for row in rows.values():
            row['share']=row['support']/total if total else 0.
            row['open']=row['support'] >= ACCESS
        return rows

    def role_scores(self,name):
        """Recover individual roles across all groups, even if name never held them."""
        values={}
        for key,episode in self.events.items():
            for role in sorted({r for _,r in episode.members}):
                if self.method=='vector' and name in self.vectors:
                    value=self.memory.vsa.similarity(self.vectors[name],self.memory.probe(key,role))
                else:
                    value=float((key,role) in self.active.get(name,()))
                values[key+'/'+role]=value
        return values

    def fingerprint(self):
        return digest({'events':[asdict(e) for e in self.events.values()],
                       'active':{k:sorted(v) for k,v in self.active.items()},
                       'changes':self.changes})
