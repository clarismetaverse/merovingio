"""Tests of observation boundaries, geometry, composition and paired conditions."""
from dataclasses import replace
from math import isclose, atan, degrees
from random import Random

import pytest

from NMerovingio.experiments.line_sweep.benchmark import (
    candidates, ordered, intersections, one_cut, packet_test, compete, trace, STEPS, EXTRAS,
)
from NMerovingio.experiments.line_sweep.geometry import (
    make_scene, evaluate, diagonal, observe, meet, cross,
)
from NMerovingio.experiments.line_sweep.model import (
    Vector, Symbolic, readings, compare, credit, perturb, distance, tick, Reading, THRESHOLD,
)


def test_one_intersection_and_far_closure():
    rows = intersections()
    assert len(rows)==301
    assert sum(r['z'] is None for r in rows)==1
    assert rows[149]['z']>7 and rows[151]['z'] < -2
    for row in rows:
        angles = row['sectors']
        if angles:
            assert angles[:2] == angles[2:] and isclose(sum(angles[:2]),180)
        assert not row['local'] or -2<=row['z']<=7


def test_cut_required_before_first_comparison():
    lines,cuts,_ = make_scene(125,0,2)
    assert len(cuts)==1 and not list(readings(observe(lines,cuts)))
    rows = one_cut()
    assert [r['s'] for r in rows if r['truth']] == [0]
    assert [r['s'] for r in rows if r['exact']] == [0]
    assert rows[25]['graded'] >= THRESHOLD and rows[25]['v8192'] >= THRESHOLD
    for r in rows:
        assert abs(abs(degrees(atan(r['s']/100)))-distance(*r['ticks'])/10)<.101


def test_no_two_cuts_at_a_single_point():
    contacts = {(a,b):(1,30) for a in 'abcd' for b in 'abcd' if a!=b}
    assert not list(readings(contacts))


def test_cell_requires_both_reciprocal_bindings():
    lines,cuts,names = make_scene(0,0)
    contacts = observe(lines,cuts)
    groups = list(readings(contacts))
    assert len(groups)==6
    (r,q), = candidates(contacts)
    assert r.reversed_roles(q) and set(r.carriers+r.cuts)==set(names)
    a,b = next(iter(cuts))
    del contacts[a,b]
    del contacts[b,a]
    assert not candidates(contacts)
    assert list(readings(contacts))


@pytest.mark.parametrize('s,t',[(0,0),(-24,24),(12,0),(0,9),(1,-1)])
def test_exact_check_and_diagonal_under_transformations(s,t):
    for v in range(10):
        lines,cuts,names = make_scene(s,t,variant=v)
        obs = observe(lines,cuts)
        (cell,) = candidates(obs)
        pair = ordered(cell,names)
        scores = compare(Symbolic(),pair)
        truth = evaluate(lines,names)
        assert truth['pairs']==[s==0,t==0]
        assert truth['both']==truth['midpoint']==(s==t==0)
        assert list(scores[:2])==truth['pairs']
        assert scores[2] == truth['both']
        endpoints = diagonal(lines,names)
        assert [abs(a-b)<1e-7 for a,b in endpoints]==truth['pairs']
        assert all(0<a<180 and 0<b<180 for a,b in endpoints)
        assert candidates(obs)==(cell,)


def test_almost_parallel_activates_without_exact_certification():
    record=trace(0,3)
    assert record['evaluator_only']['pairs']==[True,False]
    scores=record['compositions'][0]['scores']
    assert scores['vector'][2]>THRESHOLD and scores['graded'][2]>THRESHOLD
    assert not scores['exact'][2]
    assert trace(0,0)['evaluator_only']['both']


def test_direction_period_and_intersection_consistency():
    assert tick(180)==tick(0)==tick(-180)
    assert distance(1799,1)==2
    lines,cuts,_=make_scene(5,-3)
    for (a,b),pt in cuts.items():
        assert meet(lines[a],lines[b])==meet(lines[b],lines[a])==pt
    before=observe(lines,cuts)
    noisy=perturb(before,1,Random(9))
    assert noisy==perturb(before,1,Random(9))
    assert before==observe(lines,cuts)
    for (a,b),(pid,value) in noisy.items():
        assert noisy[b,a][0]==pid
        # Reversing the order of two unoriented lines gives the supplement.
        assert isclose(value+noisy[b,a][1],180)


def test_wrapped_vector_codes_and_role_binding():
    m=Vector(8192,0)
    assert m.vsa.similarity(m.angle(1799),m.angle(0))>.95
    assert abs(m.vsa.similarity(m.angle(0),m.angle(120)))<.05
    assert packet_test(m)['top1']==1
    assert packet_test(Vector(8192,0,False))['top1']==.5
    assert packet_test(Symbolic())['top1']==1


def test_vector_score_matches_explicit_cosine():
    m=Vector(128,5)
    r=Reading(('a','b'), ('x','y'), (1732,128), (30,175))
    def explicit(values):
        packet=m.packet(r.cuts,values)
        return [sum(2*((v>>i)&1)-1 for v in packet) for i in range(128)]
    a,b=explicit(r.left),explicit(r.right)
    expected=sum(x*y for x,y in zip(a,b))/(sum(x*x for x in a)*sum(y*y for y in b))**.5
    assert isclose(m.score(r),expected,abs_tol=1e-14)
    assert isclose(m.score(r),m.score(replace(r,left=r.right,right=r.left)),abs_tol=1e-14)


def test_three_competing_cells_unique_true_one():
    rows=[]
    for extra in EXTRAS:
        for index in range(5):
            lines,cuts,names=make_scene(0,0,extra=extra,variant=index)
            cells=candidates(observe(lines,cuts))
            assert len(cells)==3
            true=[]
            for k,cell in enumerate(cells):
                ids=cell[0].carriers+cell[0].cuts
                if all(cross(lines[a].direction,lines[b].direction)==0 for a,b in (ids[:2],ids[2:])):
                    true.append(k)
                    assert set(ids)==set(names[:4])
            target,=true
            rows.append((extra,index,cells,target))
    for engine in [Symbolic(),Symbolic(True),Vector(8192,0)]:
        assert compete(engine,rows)['top1']==1


def test_ties_do_not_depend_on_order():
    assert [credit([1,1,1],i) for i in range(3)]==[(1/3,3)]*3
    assert credit([0,.7,.7],2)==(.5,2)
    assert credit([0,.7,.7],0)==(0.,2)


def test_diagonal_interior_angles_and_no_double_counting():
    lines,cuts,n=make_scene(0,0)
    pairs=diagonal(lines,n)
    assert pairs[0][0]<30 and 45<pairs[1][0]<50
    assert isclose(sum(a for a,b in pairs),degrees(atan(2.4/.65)),abs_tol=1e-7)
    assert len(observe(lines,cuts))==8


def test_full_axis_in_both_directions():
    model=Vector(2048,12)
    def run(sequence):
        scores={}
        for t in sequence:
            lines,cuts,names=make_scene(0,t)
            cell,=candidates(observe(lines,cuts))
            scores[t]=compare(model,ordered(cell,names))
            assert (scores[t][0] > .999999)
            assert evaluate(lines,names)['both']==(t==0)
        return scores
    assert run(STEPS)==run(reversed(STEPS))
