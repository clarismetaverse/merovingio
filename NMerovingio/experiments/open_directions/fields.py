"""Build the stimulus stream separately from the learner. IDs never cross episodes."""
from itertools import combinations_with_replacement
from random import Random
from .memory import Field


def field(mask=(), closed=False, spokes=0, salt=0, kind=1):
    # Bits indicate contact with the vertex, first and second outer point.
    rng=Random(salt)
    pts=[f'{salt}_{i}' for i in range(8)]
    rng.shuffle(pts)
    v,a,b,o=pts[:4]
    objects=[(0,(v,a)),(0,(v,b))]
    if closed:
        objects.append((0,(a,b)))
    objects.extend((kind,tuple(p for i,p in enumerate((v,a,b)) if code & (1<<i)))
                   for code in mask)
    if spokes:
        objects.append((2,(o,)))
        objects.extend((0,(p,o)) for p in (v,a,b)[:spokes])
    rng.shuffle(objects)
    return Field((v,a,b),tuple(objects))


def history(control='inscribed'):
    if control not in ('inscribed','split','detached','frozen','matched'):
        raise ValueError(control)
    forms={'inscribed':(7,), 'split':(3,5,6,0), 'detached':(0,),
           'frozen':(), 'matched':(7,1,2,4)}
    ring=forms[control]
    initial=field(salt=11)
    closed=field(closed=True,salt=11)
    joint=field(ring,True,salt=11)
    o=field(ring,True,3,11)
    marked=Field(joint.focus,joint.objects+((2,(next(points[0] for k,points in o.objects if k==2),)),))
    # Retain the same marked points throughout the trajectory.
    return (initial,closed,joint,marked,o,field(ring,salt=11),initial)


def suite(salt=101):
    return {'open':field(salt=salt),'closed':field(closed=True,salt=salt+1),
            'bare_ring':field((7,),salt=salt+2),
            'joint':field((7,1,2,4),salt=salt+3),
            'split':field((3,5,6,0),salt=salt+4),
            'partial':field((3,),salt=salt+5),
            'ends':field((6,),salt=salt+9),
            'single':field((1,),salt=salt+10),
            'double':field((3,5),salt=salt+11),
            'other_kind':field((7,),salt=salt+6,kind=3),
            'spokes':field(spokes=3,salt=salt+7),
            'new_vertex':Field((str(salt)+'o',str(salt)+'a',str(salt)+'b'),
                ((0,(str(salt)+'o',str(salt)+'a')),(0,(str(salt)+'o',str(salt)+'b')),
                 (1,(str(salt)+'a',str(salt)+'b')),(2,(str(salt)+'o',))))}


def catalog():
    """Every multiset of up to four nonempty incidences on three points."""
    for size in range(5):
        for i,masks in enumerate(combinations_with_replacement(range(1,8),size)):
            yield masks,field(masks,salt=10000+size*1000+i)
