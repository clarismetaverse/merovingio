"""Tests for memory updates, fixed probes, transfer and causal controls."""
from dataclasses import asdict,replace
from math import isclose

import pytest

from NMerovingio.experiments.experience_attention.episodes import (
    query,curriculum,KEYS,SLOPES,diagram,Crossing,
)
from NMerovingio.experiments.experience_attention.memory import (
    Experience,METHODS,gain,
)
from NMerovingio.experiments.experience_attention.benchmark import metrics,role_metrics


def trained(method='vector',mode='full',diag='AC',seed=0):
    m=Experience(method,mode,seed=seed)
    for e in curriculum(diag):
        m.learn(e)
    return m


def test_identical_crossing_different_ids_and_supplement():
    assert query()==Crossing(('p','q'),477)
    assert query(fresh=True)==Crossing(('x','y'),477)
    assert query(-110).acute==query(110).acute
    assert {q for q in asdict(query())}=={'acute','elements'}
    for s in SLOPES:
        assert -2<=diagram(s)['o']<=7
    with pytest.raises(ValueError):
        query(0)


def test_histories_change_only_the_last_angle_packet():
    a,b=curriculum(),curriculum('BD')
    assert tuple(e.key for e in a)==KEYS
    assert a[:-1]==b[:-1] and a[-1].members==b[-1].members
    assert [c.acute for c in a[-1].contacts]==[273,273,475,475]
    assert [c.acute for c in b[-1].contacts]==[356,356,695,695]
    assert all(c.elements[0] in ('u','v') for c in a[-1].contacts if c.acute==475)


@pytest.mark.parametrize('method',METHODS)
def test_read_only_probe_replay_and_reconstruction(method):
    m=Experience(method)
    probe=query()
    for i,e in enumerate(curriculum()):
        m.learn(e)
        before=m.fingerprint()
        fixed=m.read(probe)
        m.read(query(fresh=True))
        m.learn(e)
        assert before==m.fingerprint()
        assert fixed==m.read(probe)==m.read(query())
        assert all(not fixed[k]['open'] for k in KEYS[i+1:])
        assert isclose(sum(row['share'] for row in fixed.values()),1.)
        assert set(m.changes[-1]['updates'])=={n for n,_ in e.members}
    assert trained(method).fingerprint()==m.fingerprint()
    with pytest.raises(ValueError):
        m.learn(curriculum('BD')[-1])


def test_revectorize_every_participating_element_after_each_event():
    m=Experience()
    for e in curriculum():
        previous=m.vectors.copy()
        m.learn(e)
        for k,r in e.members:
            assert m.vectors[k]==m.memory.vector(k)
            assert m.vectors[k]!=previous.get(k,m.memory.identity(k))
            assert (e.key,r) in m.active[k]
            assert m.changes[-1]['updates'][k]['changed_bits']>0
    assert len(set(delta['updates']['p']['fingerprint'] for delta in m.changes))==6
    assert role_metrics(m)['recall']==1 and role_metrics(m)['false_rate']==0
    assert gain(1)==.5 and gain(2)==.375


def test_vector_read_uses_active_vector_not_ledger_for_the_match():
    m=trained()
    assert m.membership('p','exchange')>.9
    m.vectors['p']=m.memory.identity('p')
    m._strength.clear()
    assert m.membership('p','exchange')==0
    assert len(m.active['p'])==6


@pytest.mark.parametrize('method',METHODS)
def test_controls_isolate_access_to_elements_and_angular_bank(method):
    full=trained(method)
    static=trained(method,'static_elements')
    frozen=trained(method,'frozen')
    by_id=trained(method,'identity_only')
    assert len(frozen.events)==1 and len(static.events)==len(full.events)==6
    assert len(static.active['p'])==1 and len(full.active['p'])==6
    assert full.read(query())['exchange']['member']>.9
    assert static.read(query())['exchange']['member']==0
    assert full.read(query(fresh=True))==static.read(query(fresh=True))
    assert metrics(by_id.read(query(fresh=True)))['no_support']==1
    assert metrics(frozen.read(query()))['opened']==1


@pytest.mark.parametrize('method',METHODS)
def test_rotated_associations_preserve_mass(method):
    a=trained(method).read(query())
    b=trained(method,'shuffled').read(query())
    assert a['local']==b['local'] or isclose(a['local']['share'],b['local']['share'])
    assert sorted(x['support'] for x in a.values())==sorted(x['support'] for x in b.values())
    assert b['transfer']['support']==a['triangle']['support']
    assert metrics(a)['opened']==metrics(b)['opened']


@pytest.mark.parametrize('method',['graded','vector'])
def test_group_level_match_differs_from_owner_level_and_transfers(method):
    original=trained(method)
    restricted=trained(method,'bound_angles')
    alternative=trained(method,diag='BD')
    def score(m,s):
        return m.read(query(s,True))['diagonal']['support']
    assert score(original,-110)>.45>score(alternative,-110)
    assert score(alternative,-70)>.45>score(original,-70)
    assert restricted.read(query())['diagonal']['angle']<.05
    assert score(restricted,-110)==0
    assert original.read(query())['diagonal']['member']==restricted.read(query())['diagonal']['member']


def test_consistent_renaming_in_symbolic_history_preserves_scores():
    renamed=Experience('graded')
    for e in curriculum():
        renamed.learn(replace(e,members=tuple(('z'+name,r) for name,r in e.members),
                    contacts=tuple(Crossing(tuple('z'+n for n in c.elements),c.acute) for c in e.contacts)))
    assert renamed.read(Crossing(('zp','zq'),477))==trained('graded').read(query())


@pytest.mark.parametrize('method',METHODS)
def test_normalized_share_and_raw_score_are_distinct(method):
    m=trained(method)
    at_start=trained(method,'frozen').read(query())['local']
    at_end=m.read(query())['local']
    assert at_start['share']==1 and at_end['share']<.26
    assert at_end['support']>.95
    assert m.read(query(),0)['local']['support']==1
    with pytest.raises(ValueError):
        m.read(query(),1.1)
