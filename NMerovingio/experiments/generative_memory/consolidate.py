"""Post-episode consolidation, separated from attention and candidate formation."""
from __future__ import annotations

from dataclasses import asdict
import json

from ..vector_blends.memory import packet
from ..vector_blends.workspace import World, segment, angle
from .memory import ElementMemory, digest


def certify(world: World, memory: ElementMemory, bridge: str) -> dict | None:
    """Small, explicit SAS witness check for this fixture, outside the cognitive loop.

    Accept the input's incidence, betweenness from the local straight angle and
    given equalities as premises. Never use a projected question as a premise.
    """
    if memory.context != digest(asdict(world)):
        raise ValueError('episode belongs to another workspace')
    link = memory.groups[bridge]
    source, target = [memory.groups[k] for k in link['children']]
    c, d = source['center'], target['center']
    a, b = source['outer']
    if (not target['straight'] or set(target['outer']) != {a, b}
            or source['toward'] != d or target['toward'] != c):
        return None
    # Recheck the incidence witness against the unchanged source geometry.
    from .explore import Move, neighborhood, open_arm
    graph = neighborhood(world)
    if any(p not in list(open_arm(world, graph, Move(p['center'], p['toward'])))
           for p in (source, target)):
        return None
    premise_pairs = [(segment(a, c), segment(b, c)), (angle(a, c, d), angle(d, c, b))]
    if any(world.measure(*pair) != 'equal' for pair in premise_pairs):
        return None
    base = [segment(a, d), segment(d, b)]
    if any(world.measure(*pair) not in (None, 'equal') for pair in (base, target['parts'])):
        return None
    return {'kind': 'local_SAS_witness', 'bridge': bridge, 'premises': [list(p) for p in premise_pairs],
            'common_side': segment(c, d), 'triangle': [a, b, c],
            'equal_by_SAS': [base, target['parts']],
            'right_by_equal_adjacent_angles_on_line': target['whole']}


def consolidate(world, memory, bridge):
    witness = certify(world, memory, bridge)
    if witness is None:
        return None
    arm = witness['common_side']
    # Preserve the question and its subsequent resolution as distinct events.
    bindings = [('median', arm), ('altitude', arm)]
    for left, right in witness['equal_by_SAS']:
        bindings += [('equal_pair_member', left), ('equal_pair_member', right)]
    memory.record(digest(witness), witness, bindings, 'externally_verified', 'local_SAS_check')
    return witness


def transferable_cue(memory, element, via_vector=False):
    """Project a segment onto roles and observed support, stripping episode IDs.

    Hide conclusions, second openings and projected relations. Include only
    memberships available before exploration. Missing evidence stays absent.
    """
    components = {}
    if via_vector:
        # Probe all addresses. Threshold fixed before the grid, no oracle role count.
        addresses = {(r['group'], r['role']) for r in memory.recall(element) if r['score'] > .15}
    else:
        addresses = {(m.group, m.role) for m in memory.records if m.element == element}
    for key, role in sorted(addresses):
        group = memory.groups[key]
        if role == 'divider' and group.get('kind') == 'angular_pair' and not group['straight']:
            components['divider'] = 'angular_pair'
        if role == 'common' and group.get('kind') == 'blend':
            cue = group['observed_cue']['slots']
            sides = cue['segments']['slots']
            components['common'] = 'triangle_pair'
            for key, slot in [('first', 'outer_sides'), ('second', 'shared_sides')]:
                measure = sides[key]['slots'].get('measure')
                if measure is not None:
                    components[slot] = measure
            for key in ('measure', 'left_site', 'right_site'):
                if key in cue['angles']['slots']:
                    components['angle_' + key] = cue['angles']['slots'][key]
    return components


def export_experience(before: dict, after: ElementMemory, witness: dict) -> dict:
    """Reinforce the pre-outcome roles of a segment only after a checked episode."""
    if before['context'] != after.context or not any(
            m.group == digest(witness) and m.role == 'altitude' and m.status == 'externally_verified'
            for m in after.records):
        raise ValueError('missing checked outcome for this episode')
    source = ElementMemory.load(before)
    roles = transferable_cue(source, witness['common_side'])
    if not roles:
        raise ValueError('missing source roles')
    # Read the consolidated vector after a serialization round-trip. Neither the
    # witness nor its new object IDs become features of the next problem.
    restored = ElementMemory.load(json.loads(json.dumps(after.snapshot())))
    address = digest(witness)
    access = next(item['score'] for item in restored.recall(witness['common_side'])
                  if item['group'] == address and item['role'] == 'altitude')
    return {'roles': roles, 'decoded_roles': transferable_cue(source, witness['common_side'], True),
            'consolidated_access_score': access, 'accessed': access > .15,
            'outcome': 'altitude', 'source_witness': digest(witness),
            'source_context': after.context}


def signed_code(encoder, fields, signed=True):
    """Signed bipolar binding. A missing field contributes zero votes."""
    vsa = encoder.vsa
    terms = []
    for role, value in fields.items():
        atom = vsa.atom('feature:' + ('equal' if signed and value == 'unequal' else value))
        if signed and value == 'unequal':
            atom ^= vsa.mask
        terms.append(vsa.bind(vsa.atom('semantic_role:' + role), atom))
    return vsa.bundle(terms) if terms else None


def rank_new_episode(encoder, experience, options, mode):
    """Retrieve by reusable role descriptions. No source or target coordinates."""
    reference = experience['decoded_roles' if mode.startswith('vector') else 'roles']
    target = encoder.vector(packet('element_roles', **reference))
    signed = signed_code(encoder, reference, signed=mode == 'vector_signed')
    rows = []
    for label, fields in options:
        if mode.startswith('vector') and not experience['accessed']:
            score = 0.
        elif mode in ('vector_flat', 'vector_signed'):
            code = signed_code(encoder, fields, signed=mode == 'vector_signed')
            score = encoder.vsa.similarity(signed, code) if code is not None and signed is not None else 0.
        elif mode in ('vector', 'vector_evidence'):
            score = encoder.vsa.similarity(target, encoder.vector(packet('element_roles', **fields)))
            if mode == 'vector_evidence':
                # Signed agreement of observed fields. Unknown gives no vote.
                # Unlike a hard block, this leaves all alternative groups available.
                shared = set(fields) & set(reference)
                votes = [1 if reference[k] == fields[k] else -1 for k in shared]
                score = .5*score + .5*sum(votes)/max(1, len(reference))
        elif mode == 'symbolic':
            shared = set(reference) & set(fields)
            score = sum(1 if reference[k] == fields[k] else -1 for k in shared)/len(reference)
        elif mode == 'given_support':
            score = sum(value == 'equal' for key, value in fields.items()
                        if key in ('outer_sides', 'angle_measure'))
        elif mode == 'frozen':
            score = 0.  # No successful prior episode to query.
        else:
            raise ValueError('unknown transfer condition')
        rows.append({'candidate': label, 'score': score})
    return sorted(rows, key=lambda row: -row['score'])
