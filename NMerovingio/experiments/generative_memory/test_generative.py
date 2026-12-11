from dataclasses import asdict
import json

import pytest

from NMerovingio.experiments.vector_blends.engine import VectorBlendMemory
from NMerovingio.experiments.vector_blends.workspace import World, angle
from NMerovingio.experiments.vector_composition.core import Workspace
from NMerovingio.experiments.generative_memory.consolidate import consolidate, export_experience, signed_code
from NMerovingio.experiments.generative_memory.explore import Move, explore, neighborhood, open_arm, start
from NMerovingio.experiments.generative_memory.memory import ElementMemory, digest
from NMerovingio.experiments.generative_memory.scenes import episode, transfer


def run_case(case='bisector_complete', variant=0, seed=4):
    model = VectorBlendMemory(8192, seed)
    world, names = episode(case, variant, 2)
    result = explore(world, model, 5, 2, trace=True)
    view = result['results']['vector']
    return model, world, names, result, ElementMemory.load(view['snapshot'])


@pytest.mark.parametrize('variant', [0, 3, 5, 7])
def test_second_group_is_formed_only_on_opening_and_provenance_is_preserved(variant):
    _, world, n, result, mem = run_case(variant=variant)
    initial = result['initial']['groups']
    assert len([p for p in initial.values() if p.get('kind') == 'angular_pair']) == 1
    assert all(p.get('kind') != 'shared_partition' for p in initial.values())
    first = result['first']
    assert first['center'] == n['C'] and first['toward'] == n['D']
    assert result['candidate_count'] == 17
    view = result['results']['vector']
    assert view['steps'][0]['move'] == {'center': n['D'], 'toward': n['C']}
    second = view['formed'][0]
    assert second['arm'] == first['arm'] and second['event'] == first['event']
    assert not first['straight'] and second['straight']
    link = view['bridge']['structure']
    assert [mem.groups[k] for k in link['children']] == [first, second]
    assert link['reopened_roles'] == link['shared_roles']
    assert 'whole' not in link['shared_roles']
    assert view['bridge']['question']['status'] == 'question_not_fact'
    assert set(second['parts']) == {angle(n['A'],n['D'],n['C']), angle(n['C'],n['D'],n['B'])}
    assert world.measure(*second['parts']) is None


def test_new_pair_cannot_be_formed_if_the_other_endpoint_has_no_boundary_rays():
    w, n = episode('bisector_complete', 1)
    edges = [e for e in w.geometry.edges if e.event != 'base']
    world = World(Workspace(w.geometry.points, edges), w.evidence)
    data = explore(world, VectorBlendMemory(), 4, 20, trace=True)
    assert not any(outcome['bridge'] for outcome in data['results'].values())
    assert not list(open_arm(world, neighborhood(world), Move(n['D'], n['C'])))


def test_same_element_changes_without_replacing_identity_and_can_be_reloaded():
    _, world, _, data, memory = run_case()
    arm = data['first']['arm']
    outcome = data['results']['vector']
    obj = memory.identity(arm)
    before = memory.vector(arm)
    assert len({outcome['identity'], outcome['after_first'], outcome['after_exploration']}) == 3
    assert not any(r.status == 'externally_verified' for r in memory.records)
    witness = consolidate(world, memory, outcome['bridge']['group'])
    assert witness and memory.identity(arm) == obj and memory.vector(arm) != before
    assert {'median','altitude'} == {m.role for m in memory.records if m.element == arm and
                                    m.status == 'externally_verified'}
    after = memory.vector(arm)
    consolidate(world, memory, outcome['bridge']['group'])
    restored = ElementMemory.load(json.loads(json.dumps(memory.snapshot())))
    assert after == restored.vector(arm)
    assert restored.snapshot() == memory.snapshot()
    assert len({(r['group'],r['role']) for r in restored.recall(arm)[:6]}) == 6
    assert {r['role'] for r in restored.recall(arm)[:6]} == {'median','altitude','bridge','divider','common'}


def test_rollback_removes_provisional_bindings_but_not_observed_group_or_witness():
    _, world, _, data, memory = run_case()
    view = data['results']['vector']
    consolidate(world, memory, view['bridge']['group'])
    memory.rollback_hypotheses()
    assert {r.status for r in memory.records} == {'observed','externally_verified'}
    assert view['bridge']['group'] in memory.groups
    assert not any(p.get('status') == 'question_not_fact' for p in memory.groups.values())
    assert 'median' in {r.role for r in memory.records}


@pytest.mark.parametrize('case', ['scalene_bisector','kite','bisector_side_hidden'])
def test_local_checker_cannot_promote_an_analogy_with_insufficient_premises(case):
    _, world, _, data, memory = run_case(case)
    view = data['results']['vector']
    assert view['bridge']['question']
    assert view['formed'][0]['straight'] == (case != 'kite')
    before = digest(memory.snapshot())
    assert consolidate(world, memory, view['bridge']['group']) is None
    assert digest(memory.snapshot()) == before
    if case == 'kite':
        assert view['bridge']['structure']['shared_roles']['whole'] == 'angle'


def test_epistemic_state_does_not_leak_between_workspaces_or_mutate_input():
    model, world, _, data, memory = run_case()
    original = digest(asdict(world))
    group = data['results']['vector']['bridge']['group']
    other, _ = episode('scalene_bisector', 0, 2)
    assert memory.identity('CD') != start(other,model)[4].identity('CD')
    with pytest.raises(ValueError):
        consolidate(other,memory,group)
    consolidate(world,memory,group)
    assert original == digest(asdict(world))


def test_frozen_condition_keeps_a_ledger_without_changing_the_element_code():
    _, _, _, data, _ = run_case()
    view = data['results']['frozen']
    assert view['identity'] == view['after_first'] == view['after_exploration']
    assert view['snapshot']['records']
    assert data['results']['symbolic']['moves'] == data['results']['direct']['moves'] == 1


def test_new_experience_uses_only_pre_outcome_roles_and_no_point_ids():
    model, world, n, data, memory = run_case()
    group = data['results']['vector']['bridge']['group']
    before = ElementMemory.load(memory.snapshot())
    witness = consolidate(world,memory,group)
    with pytest.raises(ValueError):
        export_experience(data['initial'], before, witness)
    learned = export_experience(data['initial'],memory,witness)
    assert learned['accessed'] and learned['roles'] == learned['decoded_roles']
    assert not any(token in json.dumps(learned['decoded_roles']) for token in [*n.values(), 'altitude','median'])
    trial = transfer(model,learned,2,'ambiguous')
    assert trial['results']['vector_signed']['top_count'] == 2
    assert trial['results']['vector_signed']['includes_target']
    assert trial['results']['symbolic']['top_count'] == 2


def test_signed_role_binding_preserves_unknown_and_opposite_values():
    encoder = VectorBlendMemory().encoder
    x = signed_code(encoder, {'outer_sides':'equal'})
    opposite = signed_code(encoder, {'outer_sides':'unequal'})
    assert encoder.vsa.similarity(x, opposite) == -1
    assert signed_code(encoder, {}) is None
