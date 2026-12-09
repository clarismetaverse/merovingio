from dataclasses import replace
from math import hypot

import pytest

from NMerovingio.experiments.vector_blends.engine import VectorBlendMemory, attention_band, top_set
from NMerovingio.experiments.vector_blends.memory import BlendVectors, Packet, compose, generic_spaces, packet
from NMerovingio.experiments.vector_blends.scenes import CASES, make_case
from NMerovingio.experiments.vector_blends.workspace import Alignment, TriangleView, World, angle, segment, triangle_views


def canonical(world, annotations):
    n = annotations['point_names']
    return Alignment(TriangleView(n['C'], n['A'], n['D']), TriangleView(n['C'], n['B'], n['D']),
                     'included', 'included')


def test_permutation_and_binding_are_invertible_before_superposition():
    encoder = BlendVectors(2048, 4)
    v = encoder.vector('segment')
    assert encoder.permute(encoder.permute(v), inverse=True) == v
    assert encoder.vsa.bind(encoder.vsa.bind(v, 42), 42) == v


def test_nested_roles_are_not_an_unordered_bag():
    encoder = BlendVectors()
    a = packet('outer', first=packet('inner', second='segment'))
    b = packet('outer', second=packet('inner', first='segment'))
    assert encoder.vector(a) != encoder.vector(b)
    assert encoder.vector(packet('pair', left='angle', right='segment')) != encoder.vector(
        packet('pair', left='segment', right='angle'))


@pytest.mark.parametrize('seed', [0, 7, 19])
def test_open_all_seed_memory_children_by_vector_cleanup(seed):
    memory = VectorBlendMemory(8192, seed)
    encoder = memory.encoder
    for parent in list(encoder.bank):
        if isinstance(parent, Packet):
            for role, expected in parent.slots:
                actual, stats = encoder.open(encoder.vector(parent), role)
                assert actual == expected
                assert stats['ties'] == 1


def test_compose_SAS_from_reopened_angle_segment_and_opposition_spaces():
    memory = VectorBlendMemory()
    sas = memory.spaces['SAS']
    children = {role: memory.encoder.open(memory.encoder.vector(sas), role)[0]
                for role in ('segments', 'angles', 'oppositions')}
    recomposed = packet('relational_blend', **children)
    assert memory.encoder.vector(recomposed) == memory.encoder.vector(sas)
    common = packet('identity_links', **{'left.side2=right.side2': 'same_object'})
    specialized = compose(children['segments'], children['angles'], common)
    assert memory.recall(specialized)[0] == ('SAS_shared_side', 1.)


def test_triangle_grouping_and_oppositions_preserve_incidence():
    world, ann = make_case('bisector_complete')
    assert len(triangle_views(world)) == 12
    candidate = canonical(world, ann)
    n = ann['point_names']
    assert candidate.left.angles()['included'] == angle(n['A'], n['C'], n['D'])
    assert candidate.left.sides()['closing'] == segment(n['A'], n['D'])
    oppositions = generic_spaces()['SAS'].fields()['oppositions'].fields()
    assert {site: node.fields()['side'] for site, node in oppositions.items()} == {
        'included': 'closing', 'first_tip': 'side2', 'second_tip': 'side1'}


@pytest.mark.parametrize('seed', [0, 7, 19])
@pytest.mark.parametrize('case', ['bisector_complete', 'distinct_equal_sides', 'nonincluded_angle'])
def test_complete_evidence_retrieves_correct_blend_and_binding(case, seed):
    memory = VectorBlendMemory(8192, seed)
    for variant in (0, 3):
        world, ann = make_case(case, variant)
        best = top_set(memory.attend(world))
        assert best
        for item in best:
            assert item['memory'] == ann['expected_memory']
            assert item['alignment'].left.center in ann['acceptable_centers']
            assert item['alignment'].right.center in ann['acceptable_centers']


def test_partial_evidence_activates_SAS_without_fabricating_angle_fact():
    memory = VectorBlendMemory(8192, 0)
    world, ann = make_case('bisector_angle_hidden')
    candidate = canonical(world, ann)
    assert 'measure' not in candidate.cue(world).fields()['angles'].fields()
    rows = memory.attend(world)
    nearby = attention_band(rows, 8192)
    assert 'SAS_shared_side' in {row['memory'] for row in nearby}
    assert 'SSA_shared_nonincluded_control' in {row['memory'] for row in nearby}
    assert memory.recall(candidate.cue(world))[0][1] < 1
    assert world.measure(candidate.left.angles()['included'], candidate.right.angles()['included']) is None


@pytest.mark.parametrize('case', ['bisector_complete', 'distinct_equal_sides'])
def test_shared_object_and_two_equal_objects_remain_distinct_when_reopened(case):
    world, _ = make_case(case)
    memory = VectorBlendMemory(8192, 1)
    selected = memory.attend(world)[0]
    result = memory.explore(world, selected)
    reopened = result['reopened_second_sides']
    assert reopened['left'] == selected['alignment'].left.sides()['side2']
    assert reopened['right'] == selected['alignment'].right.sides()['side2']
    assert (reopened['left'] == reopened['right']) == (case == 'bisector_complete')
    assert not result['decoding_errors']


def test_opposition_opening_generates_base_question_without_certifying_it():
    world, ann = make_case('bisector_complete')
    memory = VectorBlendMemory()
    before = list(world.evidence)
    result = memory.explore(world, memory.attend(world)[0])
    n = ann['point_names']
    expected = {segment(n['A'], n['D']), segment(n['B'], n['D'])}
    assert any({q['left'], q['right']} == expected and q['via'] == 'opened_angle_side_oppositions'
               for q in result['questions'])
    assert all(q['status'] == 'question_not_fact' for q in result['questions'])
    assert result['certified_relations'] == []
    assert world.evidence == before


def test_scalene_counterevidence_is_retained_and_never_promoted_to_fact():
    world, ann = make_case('scalene_bisector')
    candidate = canonical(world, ann)
    assert candidate.cue(world).fields()['segments'].fields()['first'].fields()['measure'] == 'unequal'
    memory = VectorBlendMemory()
    result = memory.explore(world, {'alignment': candidate, 'memory': 'SAS_shared_side', 'score': .5})
    assert any(q['existing_counterevidence'] == 'unequal' for q in result['questions'])
    assert result['certified_relations'] == []
    # Evaluation-only geometric check; the ranker never receives this computation.
    n = ann['point_names']
    a, d, b = [world.geometry.points[n[key]] for key in ('A', 'D', 'B')]
    assert abs(hypot(a[0]-d[0], a[1]-d[1])-hypot(b[0]-d[0], b[1]-d[1])) > .1


def test_missing_metric_evidence_cannot_be_read_from_exact_coordinates():
    world, ann = make_case('bisector_complete')
    candidate = canonical(world, ann)
    without_evidence = World(world.geometry, [])
    cue = candidate.cue(without_evidence)
    assert 'measure' not in cue.fields()['angles'].fields()
    assert 'measure' not in cue.fields()['segments'].fields()['first'].fields()
    # The shared segment's equality comes only from object identity.
    assert cue.fields()['segments'].fields()['second'].fields()['measure'] == 'equal'


def test_metric_evidence_conflicts_are_rejected():
    world, _ = make_case('bisector_complete')
    original = world.evidence[0]
    world.evidence.append(replace(original, relation='unequal'))
    with pytest.raises(ValueError):
        world.measure(original.left, original.right)


def test_memory_retrieval_is_unchanged_after_episodic_opening():
    world, _ = make_case('bisector_complete')
    memory = VectorBlendMemory()
    before = dict(memory.encoder.bank)
    memory.explore(world, memory.attend(world)[0])
    assert memory.encoder.bank == before
