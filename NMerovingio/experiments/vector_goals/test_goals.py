from dataclasses import replace
from math import hypot

import pytest

from NMerovingio.experiments.vector_blends.engine import top_set
from NMerovingio.experiments.vector_blends.memory import memory_digest
from NMerovingio.experiments.vector_blends.scenes import make_case
from NMerovingio.experiments.vector_blends.workspace import angle, segment
from NMerovingio.experiments.vector_goals.attention import Goal, GoalAttention, focus_key, partitions, workspace_digest
from NMerovingio.experiments.vector_goals.protocol import expected_parts, goals, is_target


def test_partition_grammar_extracts_base_apex_and_straight_angle_without_goals():
    world, ann = make_case('bisector_complete')
    found = partitions(world)
    expected = expected_parts(ann['point_names'])
    assert len(found) == 3
    assert {frozenset(part.parts) for part in found} == set(expected.values())
    assert len([part for part in found if part.straight]) == 1
    assert all(part.events == ('partition',) for part in found)
    assert sorted(len(part.tasks()) for part in found) == [1, 1, 2]


@pytest.mark.parametrize('seed', [0, 7, 15])
@pytest.mark.parametrize('variant', [0, 3, 7])
def test_three_goals_switch_focus_but_preserve_source_SAS_binding(seed, variant):
    world, ann = make_case('bisector_complete', variant)
    model = GoalAttention(8192, seed)
    before_world = workspace_digest(world)
    before_memory = memory_digest(model.memory.spaces)
    pool = model.prepare(world, ('partition',))
    signatures, focuses = set(), set()
    for goal in goals(ann['point_names']):
        best = top_set(model.rank(pool, goal))
        assert best
        assert all(is_target(row, goal, expected_parts(ann['point_names'])[goal.label]) for row in best)
        assert all(row['memory'] == 'SAS_shared_side' for row in best)
        assert all(row['alignment'].left.center == ann['point_names']['C']
                   and row['alignment'].right.center == ann['point_names']['C'] for row in best)
        signatures.add((best[0]['memory'], best[0]['alignment']))
        focuses.add(focus_key(best[0]['partition']))
    assert len(signatures) == 1
    assert len(focuses) == 3
    assert workspace_digest(world) == before_world
    assert memory_digest(model.memory.spaces) == before_memory


def test_without_goal_keeps_all_three_foci_tied_and_does_not_read_labels():
    world, ann = make_case('bisector_complete')
    model = GoalAttention()
    pool = model.prepare(world, ('partition',))
    top_sets = []
    for goal in goals(ann['point_names']):
        best = top_set(model.rank(pool, goal, 'without_goal'))
        top_sets.append({(row['alignment'], row['memory'], row['task']) for row in best})
        assert len({focus_key(row['partition']) for row in best}) == 3
    assert top_sets[0] == top_sets[1] == top_sets[2]


def test_goal_only_finds_address_but_does_not_choose_memory_or_binding():
    world, ann = make_case('bisector_complete')
    model = GoalAttention()
    pool = model.prepare(world, ('partition',))
    goal = goals(ann['point_names'])[0]
    best = top_set(model.rank(pool, goal, 'goal_only'))
    assert all(is_target(row, goal, expected_parts(ann['point_names'])[goal.label]) for row in best)
    assert {row['memory'] for row in best} == set(model.memory.spaces)
    assert len({row['alignment'] for row in best}) > 1


def test_goal_label_is_metadata_and_permuting_it_does_not_change_attention():
    world, ann = make_case('bisector_complete')
    model = GoalAttention()
    pool = model.prepare(world, ('partition',))
    for goal in goals(ann['point_names']):
        other = replace(goal, label='arbitrary_unseen_label')
        first, second = model.rank(pool, goal), model.rank(pool, other)
        assert [(r['score'], r['alignment'], r['task']) for r in first] == [
            (r['score'], r['alignment'], r['task']) for r in second]


def test_apex_is_reactivation_but_base_and_perpendicular_remain_questions():
    world, ann = make_case('bisector_complete')
    model = GoalAttention()
    pool = model.prepare(world, ('partition',))
    outcomes = {}
    for goal in goals(ann['point_names']):
        outcome = model.describe(model.rank(pool, goal)[0], goal, world)
        assert outcome['goal_addressed']
        assert outcome['certified_relations'] == []
        outcomes[goal.label] = outcome
    assert outcomes['divisione_angolo_vertice']['goal_status'] == 'given_reactivation'
    assert outcomes['divisione_base']['goal_status'] == 'question_not_fact'
    assert outcomes['perpendicolarita']['goal_status'] == 'unverified_perpendicularity'


def test_median_workspace_keeps_angular_relations_unknown_despite_goal_change():
    world, ann = make_case('median_transfer')
    model = GoalAttention()
    pool = model.prepare(world, ('partition',))
    before = workspace_digest(world)
    for goal in goals(ann['point_names']):
        row = model.rank(pool, goal)[0]
        assert row['relation_status'] == ('given_reactivation' if goal.label == 'divisione_base' else 'question_not_fact')
    assert workspace_digest(world) == before


def test_false_metric_goal_on_scalene_can_be_attended_to_without_becoming_true():
    world, ann = make_case('scalene_bisector')
    model = GoalAttention()
    pool = model.prepare(world, ('partition',))
    goal = goals(ann['point_names'])[0]
    result = model.describe(model.rank(pool, goal)[0], goal, world)
    assert result['goal_addressed']
    assert result['focused_relation']['status'] == 'question_not_fact'
    assert not result['certified_relations']
    # Evaluation-only geometry: equal partition of this base would be false.
    n = ann['point_names']
    a, d, b = [world.geometry.points[n[key]] for key in ('A', 'D', 'B')]
    assert abs(hypot(a[0]-d[0], a[1]-d[1])-hypot(b[0]-d[0], b[1]-d[1])) > .1


def test_unknown_goal_is_not_reported_as_addressed_by_nearest_candidate():
    world, _ = make_case('bisector_complete')
    model = GoalAttention()
    pool = model.prepare(world, ('partition',))
    goal = Goal('unseen', 'equal_partition', segment('not_in_scene_1', 'not_in_scene_2'))
    result = model.describe(model.rank(pool, goal)[0], goal, world)
    assert not result['goal_addressed']
    assert result['goal_status'] == 'unaddressed_goal'


def test_goal_declaration_does_not_contain_the_expected_parts():
    _, ann = make_case('bisector_complete')
    for goal in goals(ann['point_names']):
        fields = goal.cue().fields()
        assert set(fields) <= {'operation', 'object', 'reference'}
        assert all(part not in fields.values() for part in expected_parts(ann['point_names'])[goal.label])


@pytest.mark.parametrize('weight', [.25, .5, .75])
def test_attention_switch_is_not_specific_to_one_goal_weight(weight):
    world, ann = make_case('bisector_complete', 2)
    model = GoalAttention()
    pool = model.prepare(world, ('partition',))
    for goal in goals(ann['point_names']):
        assert all(is_target(row, goal, expected_parts(ann['point_names'])[goal.label])
                   for row in top_set(model.rank(pool, goal, goal_weight=weight)))
