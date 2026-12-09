from dataclasses import replace
from math import atan2, hypot, pi
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from core import BinaryVSA, Edge, Workspace, compose_alignment, encode_instance, extract_groups, rank_groups
from benchmark import corruption_control, prepare_case, scene, tied_best


@pytest.mark.parametrize('count', [1, 2, 3, 6, 9])
def test_bit_sliced_majority_agrees_with_independent_scalar_count(count):
    vsa = BinaryVSA(128, 9)
    vectors = [vsa.atom(str(i)) for i in range(count)]
    expected = 0
    ties = vsa.atom('majority_tie_break')
    for bit in range(128):
        votes = sum((vector >> bit) & 1 for vector in vectors)
        value = votes > count/2 or (votes == count/2 and (ties >> bit) & 1)
        expected |= int(bool(value)) << bit
    assert vsa.bundle(vectors) == expected
    assert vsa.bundle(reversed(vectors)) == expected


def test_known_xor_binding_roundtrip_and_similarity():
    vsa = BinaryVSA()
    role, value = vsa.atom('role'), vsa.atom('value')
    assert vsa.bind(role, vsa.bind(role, value)) == value
    assert vsa.similarity(value, value) == 1
    assert vsa.similarity(value, value ^ vsa.mask) == -1


@pytest.mark.parametrize('dimension', [0, 7, 129])
def test_reject_invalid_dimensions(dimension):
    with pytest.raises(ValueError):
        BinaryVSA(dimension)


def test_topology_produces_parts_with_correct_local_origins():
    _, source, groups, targets, _ = prepare_case('isosceles')
    target = next(g for g in groups if g.id in targets)
    assert source.center == 'C' and source.interior == ('D',)
    assert target.center == 'D' and target.interior == ('C',)
    for group in (source, target):
        assert len(group.parts) == 2
        assert all(part[1] == group.center for part in group.parts)
        assert group.parts[0][-1] == group.parts[1][0] == group.interior[0]
        assert group.generator_events == ('construction_0',)


@pytest.mark.parametrize('seed', [0, 7, 31])
def test_vector_ranking_and_opening_survive_renaming_and_reflection(seed):
    vsa = BinaryVSA(8192, seed)
    for case in ('isosceles', 'renamed_rotated_reflected'):
        _, source, groups, targets, _ = prepare_case(case)
        assert tied_best(rank_groups(source, groups, vsa)) == targets
        vocab = {v for group in groups for v in group.features.values()}
        vector = vsa.encode(source.features)
        for role, expected in source.features.items():
            assert vsa.open_role(vector, role, vocab)[0]['filler'] == expected


@pytest.mark.parametrize('angle,reflection,scale', [(0, False, 1), (.9, True, 3), (3.3, False, .1)])
def test_generic_sector_extraction_is_rigid_transform_invariant(angle, reflection, scale):
    original = scene()
    transformed = original.transformed(angle=angle, reflect=reflection, scale=scale)
    def signatures(workspace):
        return sorted((g.center, tuple(sorted(g.boundaries)), tuple(sorted(g.interior)),
                       tuple(sorted(g.features.items()))) for g in extract_groups(workspace))
    assert signatures(original) == signatures(transformed)


def test_role_swap_is_detected_but_unbound_bag_is_identical():
    _, source, groups, targets, _ = prepare_case('isosceles')
    swapped = corruption_control(source)
    vsa = BinaryVSA(4096, 3)
    assert vsa.encode(source.features, False) == vsa.encode(swapped.features, False)
    assert vsa.encode(source.features) != vsa.encode(swapped.features)
    assert tied_best(rank_groups(source, groups, vsa)) == targets
    assert tied_best(rank_groups(source, groups, vsa, bind_roles=False)) == targets | {swapped.id}


def test_genealogy_ablation_records_ties_without_using_gold_labels():
    _, source, groups, targets, _ = prepare_case('isosceles')
    top = tied_best(rank_groups(source, groups, BinaryVSA(), use_genealogy=False))
    assert targets < top
    assert len(top) == 3


def test_altered_lineage_changes_context_but_not_structural_similarity():
    vsa = BinaryVSA(4096, 1)
    _, source, groups, targets, _ = prepare_case('isosceles')
    original = next(row for row in rank_groups(source, groups, vsa) if row['group_id'] in targets)
    _, source, groups, targets, _ = prepare_case('alternative_target_event')
    changed = next(row for row in rank_groups(source, groups, vsa) if row['group_id'] in targets)
    assert original['structural_similarity'] == changed['structural_similarity']
    assert original['genealogy_similarity'] > changed['genealogy_similarity']


@pytest.mark.parametrize('kind', ['scalene', 'arbitrary_cevian'])
def test_structural_analogy_does_not_assert_false_metric_relations(kind):
    workspace, source, groups, targets, _ = prepare_case(kind)
    vsa = BinaryVSA()
    target = next(g for g in groups if g.id in targets)
    assert tied_best(rank_groups(source, groups, vsa)) == targets
    # Independent geometric oracle used only in evaluation: D is not a midpoint.
    a, d, b = [workspace.points[name] for name in ('A', 'D', 'B')]
    assert abs(hypot(a[0]-d[0], a[1]-d[1]) - hypot(b[0]-d[0], b[1]-d[1])) > .1
    result = compose_alignment(source, target, vsa)
    assert result['certified_relations'] == []
    assert result['projected_questions'] == []


def test_scalene_fixture_actually_constructs_an_angle_bisector():
    workspace = scene('scalene')
    c, a, b, d = [workspace.points[name] for name in ('C', 'A', 'B', 'D')]
    def direction(point):
        return atan2(point[1]-c[1], point[0]-c[0])
    def difference(left, right):
        return abs((left-right+pi) % (2*pi)-pi)
    assert difference(direction(a), direction(d)) == pytest.approx(difference(direction(d), direction(b)))


def test_removed_construction_does_not_leave_phantom_partitions():
    _, _, groups, targets, metadata = prepare_case('construction_removed')
    assert metadata['source_is_retained_memory']
    assert not targets
    assert all(not g.interior for g in groups if g.center == 'D')


def test_nested_composition_can_reopen_distinct_instances():
    _, source, groups, targets, _ = prepare_case('isosceles')
    target = next(g for g in groups if g.id in targets)
    vsa = BinaryVSA(8192, 8)
    assert vsa.encode(source.features) == vsa.encode(target.features)
    assert encode_instance(source, vsa) != encode_instance(target, vsa)
    result = compose_alignment(source, target, vsa)
    for role, scores in result['child_recovery_similarities'].items():
        assert max(scores, key=scores.get) == role
    assert result['role_maps']['center'] == {'source': 'C', 'target': 'D'}
    assert result['role_maps']['partitioner'] == {'source': [['C', 'D']], 'target': [['D', 'C']]}


def test_projection_creates_a_question_without_changing_geometry():
    _, source, groups, targets, _ = prepare_case('isosceles')
    target = next(g for g in groups if g.id in targets)
    before = dict(target.features)
    result = compose_alignment(source, target, BinaryVSA(), [
        {'predicate': 'equal_measure', 'role': 'parts', 'provenance': 'construction'}])
    assert result['projected_questions'][0]['status'] == 'question_not_fact'
    assert result['projected_questions'][0]['target_members'] == target.references()['parts']
    assert target.features == before
    assert result['certified_relations'] == []


@pytest.mark.parametrize('workspace', [
    Workspace({'A': (0, 0)}, [Edge('A', 'B', 'x')]),
    Workspace({'A': (0, 0)}, [Edge('A', 'A', 'x')]),
    Workspace({'A': (0, 0), 'B': (0, 0)}, [Edge('A', 'B', 'x')]),
    Workspace({'A': (float('nan'), 0)}, []),
])
def test_invalid_geometric_inputs_are_rejected(workspace):
    with pytest.raises(ValueError):
        extract_groups(workspace)
