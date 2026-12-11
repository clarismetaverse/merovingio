"""Check perceptual inputs, signed projections, memory controls and the paired design."""
from collections import Counter
from math import comb, isclose

import pytest

from NMerovingio.experiments.attention_thresholds.attention import (
    Attention, Matcher, NAMES, ROUNDS, THRESHOLD,
)
from NMerovingio.experiments.attention_thresholds.benchmark import (
    CONTROL, MODES, mask_scores, measure, probe, profile, reverse_probe, schedules,
)
from NMerovingio.experiments.attention_thresholds.protocol import (
    FEATURES, LESSONS, STAGES, PRIOR, contract, fixture,
)
from NMerovingio.experiments.generative_memory.memory import digest


def test_all_masks_once_and_no_target():
    data = contract()
    masks = data['masks']
    assert len(set(masks)) == len(masks) == 2**len(FEATURES) == 512
    assert Counter(map(len, masks)) == {k: comb(9, k) for k in range(10)}
    assert data['goals'] == []
    for scene in data['scenes'].values():
        assert digest(scene['world']) == scene['sha256']
        assert set(scene['cues']) == set(FEATURES)
        assert not {'base_match', 'base_angles_match', 'foot_angles_match'} & set(scene['cues'])


def test_premises_do_not_leak_from_coordinates():
    for variant in (0, 1, 7, 31):
        assert fixture(variant=variant)['cues'] == dict.fromkeys(FEATURES, 1)
        assert 'side_match' not in fixture('bisector_side_hidden', variant)['cues']
        assert 'apex_match' not in fixture('bisector_angle_hidden', variant)['cues']


@pytest.mark.parametrize('scene', list(CONTROL))
def test_foil_changes_only_one_sign_and_is_blind_when_masked(scene):
    data = contract()
    cue, _ = CONTROL[scene]
    original = data['scenes']['bisector_complete']['cues']
    assert data['scenes'][scene]['cues'] == {**original, cue: -1}
    hidden = [i for i, mask in enumerate(data['masks']) if cue not in mask]
    assert len(hidden) == 256
    matcher = Matcher(512, 3)
    plan = {'learned': schedules(matcher, 'learned')}
    assert mask_scores(matcher, data, plan, scene, hidden) == mask_scores(
        matcher, data, plan, 'bisector_complete', hidden)


def test_projection_matches_direct_bipolar_sum():
    matcher = Matcher(64, 11)
    visible = {'arms': 1, 'connector': 1, 'side_match': -1, 'straight': 1}
    def coordinate(role, i):
        return 2*((matcher.atom(role) >> i) & 1)-1
    for pattern in PRIOR.values():
        dot = 0
        for bit in range(64):
            sample = sum(sign*coordinate(role, bit) for role, sign in visible.items())
            memory = sum(coordinate(role, bit) for role in pattern)
            dot += sample*memory
        expected = max(0, min(1, dot/(64*len(pattern))))
        assert isclose(matcher.project(visible, pattern), expected, abs_tol=1e-14)


def test_symbolic_signed_evidence_unknown_and_conflict():
    matcher = Matcher(symbolic=True)
    pattern = PRIOR['opposition']
    cues = {'arms': 1, 'base_parts': 1, 'straight': 1}
    assert matcher.project(cues, pattern) == 2/3
    assert matcher.project({**cues, 'side_match': -1}, pattern) == 1/3
    assert matcher.project({**cues, 'side_match': 1}, pattern) == 1.
    with pytest.raises(ValueError):
        Attention(matcher).read({'side_match': 0})


@pytest.mark.parametrize('mode', MODES)
def test_replay_is_idempotent_and_empty_scene_is_silent(mode):
    model = Attention(Matcher(512), mode)
    for group in LESSONS:
        for lesson in group:
            model.observe(lesson)
        snapshot = model.snapshot()
        for lesson in group:
            model.observe(lesson)
        assert model.read({}) == (0.,)*len(NAMES)
        row = model.read({'connector': 1}, trace=True)
        assert len(row['rounds']) == ROUNDS+1
        assert model.snapshot() == snapshot
        if mode == 'no_recurrence':
            assert all(x == row['rounds'][0] for x in row['rounds'])
    assert len(model.seen) == (0 if mode == 'frozen' else 7)


def test_controls_keep_the_same_inputs_but_change_associations():
    matcher = Matcher(symbolic=True)
    assert len(set(schedules(matcher, 'frozen'))) == 1
    assert len({schedules(matcher, m)[0] for m in MODES}) == 1
    lesson, = LESSONS[1]
    expected = {'learned': set(lesson.openings), 'uniform': set(NAMES),
                'shuffled': {'apex_partition', 'base_partition'}}
    for mode, names in expected.items():
        model = Attention(matcher, mode)
        model.observe(lesson)
        assert set(model.episodes) == names
        assert all(bank == [lesson.observations] for bank in model.episodes.values())


def test_same_observations_across_stages_and_synchronous_updates():
    data, matcher = contract(), Matcher(symbolic=True)
    history = probe(matcher, data)
    assert [r['stage'] for r in history] == list(STAGES)
    assert all(r['observed'] == history[0]['observed'] for r in history)
    assert all(r['response']['direct'] == history[0]['response']['direct'] for r in history)
    assert history[0]['without_foot_sectors']['questions'] == []
    assert history[1]['without_foot_sectors']['questions'] == ['SAS', 'opposition']
    assert history[0]['response']['questions'] == ['perpendicular']
    drive, one = history[1]['response']['rounds'][:2]
    for i, j in [('SAS', 'opposition'), ('opposition', 'SAS')]:
        assert isclose(one[i], drive[i]+(1-drive[i])*.35*drive[j])
    assert history[-1]['without_foot_sectors']['questions'] == list(NAMES)


def test_reverse_probe_distinguishes_the_mark_only_after_its_lesson():
    rows = reverse_probe(Matcher(symbolic=True))
    assert rows[1]['with_mark'] == rows[1]['without_mark']
    assert rows[2]['without_mark'] < rows[2]['with_mark'] < THRESHOLD


def test_k50_requires_a_sustained_majority():
    scores = [0., 1., 0., .7, .7, 1., 1., 1., 1., 1.]
    result = profile(scores, range(10), .7)
    assert result['min_k'] == 1
    assert result['k50'] == 3
    assert profile(scores[:-1]+[0.], range(10), .7)['k50'] is None
    assert profile([0.]*10, range(10), .7)['min_k'] is None


def test_full_symbolic_run_matches_direct_reads_and_paired_counts():
    data = contract()
    before = digest(data)
    matcher = Matcher(symbolic=True)
    results, foils, decisions, timing = measure(data, matcher, 'symbolic', None, None)
    assert digest(data) == before
    assert all(r['masks'] == 256 for r in foils)
    assert all(r['contrast'] == 0 for r in timing if r['mode'] == 'frozen')
    assert all(r['activation_curve'][0] == 0 for r in results)
    model = Attention(matcher)
    for group in LESSONS:
        for lesson in group:
            model.observe(lesson)
    for i, mask in enumerate(data['masks']):
        scores = model.read(dict.fromkeys(mask, 1))
        assert tuple(decisions[k][i] for k in NAMES) == tuple(s >= THRESHOLD for s in scores)
    for name in NAMES:
        j = NAMES.index(name)
        for row in foils:
            if row['space'] != name or row['stage'] != STAGES[-1] or row['mode'] != 'learned':
                continue
            cue = CONTROL[row['scene']][0]
            paired = [mask for mask in data['masks'] if cue in mask]
            hits = sum(model.read({**dict.fromkeys(mask, 1), cue: -1})[j] >= THRESHOLD for mask in paired)
            assert row['contradicted'] == hits/256
