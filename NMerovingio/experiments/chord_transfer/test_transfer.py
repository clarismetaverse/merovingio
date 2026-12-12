"""Check proposal freedom, blind scoring, controls and reproducibility."""
from dataclasses import replace
from math import comb,dist,isclose

import pytest

from NMerovingio.experiments.chord_transfer.benchmark import (
    engines, measures, named, signature,
)
from NMerovingio.experiments.chord_transfer.patterns import (
    Memory,edge,links,proposals,triangle_lessons,
)
from NMerovingio.experiments.chord_transfer.scenes import CASES,PREMISES,scene


def test_only_triangle_examples_with_all_missing_pairs():
    lessons=triangle_lessons()
    assert len(lessons)==60
    for i in range(6):
        group=lessons[10*i:10*i+10]
        assert len({p.actions for _,p in group})==10
        for w,p in group:
            assert len(w.points)==4
            assert all(x.startswith(f'e{i}_') for x in w.points)
            assert not set(p.actions)&w.drawn
            assert p in proposals(w)
            assert all(edge(f,a) in w.drawn and edge(f,b) in w.drawn for f,a,b in w.right)


@pytest.mark.parametrize('case',CASES)
def test_complete_search_and_opaque_ids(case):
    for premise in PREMISES:
        t=scene(case,premise)
        assert set(vars(t.visible))=={'points','strokes','equal','right'}
        assert all(x.startswith('node') for x in t.visible.points)
        missing=links(t.visible.points)-t.visible.drawn
        proposals0=proposals(t.visible)
        assert len({p.actions for p in proposals0})==comb(len(missing),2)
        assert set(t.expected)<=missing
        assert any(len(set(p.actions[0]+p.actions[1]))==4 for p in proposals0)
        assert all(set(p.actions)<=missing for p in proposals0)
        for i in (1,9,23):
            other=scene(case,premise,i)
            assert signature(proposals0,t.expected)==signature(proposals(other.visible),other.expected)


@pytest.mark.parametrize('premise',PREMISES)
def test_only_one_direction_given_and_no_goal(premise):
    t=scene('circle',premise)
    w=t.visible
    assert len(w.equal[0])==4
    assert set(w.equal[0])=={edge(t.labels['O'],t.labels[k]) for k in 'ABCD'}
    assert bool(w.right)==(premise=='right')
    assert (len(w.equal)==2)==(premise=='midpoint')
    assert len(proposals(w))==15
    for group in w.equal:
        values=[dist(t.positions[x],t.positions[y]) for x,y in group]
        assert all(isclose(v,values[0]) for v in values)


@pytest.mark.parametrize('kind',['exact','graded','vector'])
def test_ties_and_unique_selection(kind):
    model=Memory(kind)
    model.observe(p for w,p in triangle_lessons())
    for direction in PREMISES:
        for case in ('lines','centre','circle','extra','second_chord','two_marks','false_hub'):
            t=scene(case,direction)
            ps=proposals(t.visible)
            rank=model.rank(ps)
            stats=measures(rank,t.expected)
            assert stats==measures(model.rank(reversed(ps)),t.expected)
            if case in ('lines','centre'):
                assert not stats['unique']
                if kind!='vector':
                    assert stats['credit']==1/3
            if case in ('circle','extra'):
                assert stats['unique']
            if case=='two_marks':
                assert not stats['unique']
            if case=='false_hub':
                assert stats['credit']==0
            if case=='second_chord' and kind!='vector':
                assert stats['unique']


def test_empty_memory_and_control_without_a_centre():
    t=scene()
    assert measures(Memory().rank(proposals(t.visible)),t.expected)['credit']==1/15
    t=scene('off_centre')
    assert not t.expected
    assert 'O' not in t.labels
    assert set(measures(Memory().rank(proposals(t.visible)),t.expected))=={'ties'}


def test_identity_invariance_and_posthoc_evaluation():
    t=scene()
    m=Memory('vector')
    m.observe(p for w,p in triangle_lessons())
    rank=m.rank(proposals(t.visible))
    altered=replace(t,labels={},positions={},expected=rank[-1][1].actions)
    assert m.rank(proposals(altered.visible))==rank
    assert not measures(rank,altered.expected)['unique']
    assert named(t,rank[0][1].actions)==['OA','OB']


def test_masked_training_and_count():
    t=scene()
    selected={k:measures(fn(proposals(t.visible)),t.expected)
              for k,i,fn in engines(triangle_lessons()) if i==0}
    assert selected['count']['unique']==1
    assert selected['positive/graded']['unique']==1
    assert selected['no_arm_mark/graded']['credit']==1/3
    assert selected['scalene/graded']['credit']==1/3
    assert selected['dense/v8192']['rank']==15


def test_vector_projection_agrees_with_explicit_bipolar_sum():
    m=Memory('vector',128,1)
    training=[p for _,p in triangle_lessons()]
    m.observe(training)
    def vector(f):
        codes=[m.vsa.encode({k:v}) for k,v in f]
        return [sum(2*((x>>i)&1)-1 for x in codes) for i in range(128)]
    for p in proposals(scene().visible):
        v=vector(m.pattern(p))
        expected=sum(sum(a*b for a,b in zip(v,vector(row)))/(128*len(row))
                     for row in m.bank)/len(m.bank)
        assert isclose(expected,m.score(p),abs_tol=1e-12)
