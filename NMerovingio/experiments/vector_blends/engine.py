"""Vector-only attention over proposed role bindings and remembered blends."""

from __future__ import annotations

from dataclasses import asdict
from math import sqrt

from .memory import BlendVectors, Packet, generic_spaces, packet
from .workspace import Alignment, World, alignments


class VectorBlendMemory:
    def __init__(self, dimensions: int = 8192, seed: int = 0):
        self.encoder = BlendVectors(dimensions, seed)
        self.spaces = generic_spaces()
        for value in self.spaces.values():
            self.encoder.remember(value)
        self.score_cache: dict[Packet, list[tuple[str, float]]] = {}

    def recall(self, cue: Packet) -> list[tuple[str, float]]:
        if cue not in self.score_cache:
            vector = self.encoder.vector(cue)
            self.score_cache[cue] = sorted(
                ((name, self.encoder.vsa.similarity(vector, self.encoder.vector(space)))
                 for name, space in self.spaces.items()), key=lambda pair: -pair[1])
        return self.score_cache[cue]

    def attend(self, world: World) -> list[dict]:
        rows = []
        for proposal in alignments(world):
            cue = proposal.cue(world)
            for name, score in self.recall(cue):
                rows.append({'alignment': proposal, 'memory': name, 'score': score})
        # Ties are retained, never silently interpreted as a unique discovery.
        return sorted(rows, key=lambda row: -row['score'])

    def explore(self, world: World, selected: dict) -> dict:
        """Open remembered relations and propose questions through their role maps.

        No remembered theorem label dispatches a proof rule. Decoded slots guide
        the questions; failed decoding is reported without a symbolic fallback.
        """
        alignment: Alignment = selected['alignment']
        memory = self.spaces[selected['memory']]
        vector = self.encoder.vector(memory)
        openings = {}
        errors = []

        def read(path: tuple[str, ...], allowed: set[str]) -> str | None:
            value, trace = self.encoder.open_path(vector, path)
            openings['/'.join(path)] = trace
            if not isinstance(value, str) or value not in allowed or any(step['ties'] != 1 for step in trace):
                errors.append('/'.join(path))
                return None
            return value

        left_site = read(('angles', 'left_site'), {'included', 'first_tip', 'second_tip'})
        right_site = read(('angles', 'right_site'), {'included', 'first_tip', 'second_tip'})
        angle_relation = read(('angles', 'measure'), {'equal'})
        questions = []

        def ask(left: str, right: str, relation: str | None, via: str) -> None:
            known = world.measure(left, right)
            if relation is None or known == relation:
                return
            key = (frozenset((left, right)), relation)
            if any((frozenset((q['left'], q['right'])), q['proposed_relation']) == key for q in questions):
                return
            questions.append({'left': left, 'right': right, 'proposed_relation': relation,
                              'status': 'question_not_fact', 'via': via,
                              'existing_counterevidence': known})

        for child, side in (('first', 'side1'), ('second', 'side2')):
            relation = read(('segments', child, 'measure'), {'equal'})
            ask(alignment.left.sides()[side], alignment.right.sides()[side], relation,
                'opened_segment_correspondence')
        if left_site and right_site:
            ask(alignment.left.angles()[left_site], alignment.right.angles()[right_site], angle_relation,
                'opened_angle_correspondence')
            left_opposite = read(('oppositions', left_site, 'side'), {'side1', 'side2', 'closing'})
            right_opposite = read(('oppositions', right_site, 'side'), {'side1', 'side2', 'closing'})
            if left_opposite and right_opposite:
                ask(alignment.left.sides()[left_opposite], alignment.right.sides()[right_opposite],
                    angle_relation, 'opened_angle_side_oppositions')

        episode = packet('instantiated_blend', generic=memory,
                         left=alignment.left.instance(), right=alignment.right.instance())
        # Isolate current episodic cleanup from the fixed generic retrieval bank.
        episodic = BlendVectors(self.encoder.vsa.dimensions, self.encoder.vsa.seed)
        for space in self.spaces.values():
            episodic.remember(space)
        episodic.remember(episode)
        episode_vector = episodic.vector(episode)
        identity_openings = {}
        recovered = {}
        for role in ('left', 'right'):
            value, trace = episodic.open_path(episode_vector, (role, 'segments', 'side2'))
            recovered[role] = value if isinstance(value, str) else value.data()
            identity_openings[role] = trace
        # Provenance remains inspectable; it is not an extra hidden ranking score.
        return {'selected_memory': selected['memory'], 'attention_score': selected['score'],
                'binding_hypothesis': asdict(alignment), 'cue': alignment.cue(world).data(),
                'openings': openings, 'decoding_errors': errors,
                'questions': questions, 'certified_relations': [],
                'episode': episode.data(), 'episode_vector_hex': format(episode_vector, 'x'),
                'reopened_second_sides': recovered, 'identity_openings': identity_openings,
                'evidence': [asdict(item) for item in world.evidence],
                'construction_history': [asdict(edge) for edge in world.geometry.edges]}


def top_set(rows: list[dict]) -> list[dict]:
    return [row for row in rows if abs(row['score']-rows[0]['score']) < 1e-12] if rows else []


def attention_band(rows: list[dict], dimensions: int) -> list[dict]:
    """Keep nearby activations; heuristic 2/sqrt(D), not a confidence interval."""
    return [row for row in rows if rows[0]['score']-row['score'] <= 2/sqrt(dimensions)] if rows else []
