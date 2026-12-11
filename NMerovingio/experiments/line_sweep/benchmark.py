"""Exhaustive inclination grid, paired baselines, competition and negative controls."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from math import atan, degrees
from pathlib import Path
from random import Random
from statistics import mean, pstdev

from .geometry import diagonal, evaluate, make_scene, meet, observe, relative
from .model import (THRESHOLD, RESOLUTION, WIDTH, Vector, Symbolic, readings, compose,
                    compare, perturb, credit, Reading)

STEPS = tuple(range(-24, 25))
DIMS = (512, 2048, 8192)
SEEDS = tuple(range(16))
EXTRAS = (-18, -9, -3, -1, 1, 3, 9, 18)
SIGMAS = (0., .25, 1., 3.)
CUTOFFS = (.6, THRESHOLD, .8)
ROOT = Path(__file__).parent


def motors():
    yield 'exact', Symbolic()
    yield 'graded', Symbolic(True)
    for d in DIMS:
        for seed in SEEDS:
            yield f'v{d}/{seed}', Vector(d,seed)
    for seed in SEEDS:
        yield f'unbound/{seed}', Vector(DIMS[-1],seed,False)


def candidates(contacts):
    return tuple(compose(readings(contacts)))


def ordered(cell, names):
    return cell if set(cell[0].carriers) == set(names[:2]) else cell[::-1]


def angle(s):
    return round(degrees(atan(s/100)), 5)


def grid():
    for s in STEPS:
        for t in STEPS:
            lines, cuts, names = make_scene(s,t)
            observed = observe(lines,cuts)
            cell, = candidates(observed)
            truth = evaluate(lines,names)
            assert truth['pairs'] == [s==0, t==0] and len(cuts) == 4
            yield (s,t), ordered(cell,names), truth, lines, names


def perimeter(engine, cell):
    x,y,z = compare(engine,cell)
    return [round(v,6) for v in (x,y,z)]


def statistics(scores, reference, labels):
    yes = [i for i, truth in enumerate(labels) if truth]
    no = [i for i, truth in enumerate(labels) if not truth]
    return {'mae':mean(abs(v-r) for v,r in zip(scores, reference)),
            'cutoffs':{str(k):{
                'active':sum(x >= k for x in scores),
                'agreed':sum((x>=k)==(y>=k) for x,y in zip(scores,reference)),
                'certified_active':sum(scores[i]>=k for i in yes),
                'uncertified_active':sum(scores[i]>=k for i in no)}
                for k in CUTOFFS}}


def competition():
    """The same exact structures, observations and noise for every method."""
    for sigma in SIGMAS:
        rows = []
        for j,extra in enumerate(EXTRAS):
            for v in range(32):
                variant = 1+v+32*j
                lines,cuts,names = make_scene(0,0,extra=extra,variant=variant)
                observed = perturb(observe(lines,cuts),sigma,Random(17100+variant))
                cells = candidates(observed)
                assert len(cells)==3
                target, = [i for i,cell in enumerate(cells)
                           if set(cell[0].carriers+cell[0].cuts)==set(names[:4])]
                assert evaluate(lines,names)['both']
                rows.append((extra, variant, cells, target))
        yield sigma, rows


def compete(engine, rows):
    performance = []
    for extra, variant, cells, target in rows:
        scores = [compare(engine, cell)[2] for cell in cells]
        hit, ties = credit(scores,target)
        performance.append((hit,ties>1, max(scores)>=THRESHOLD,
                            scores[target]>=THRESHOLD, extra, variant))
    return {'top1':mean(p[0] for p in performance),
            'ties':mean(p[1] for p in performance),
            'any_active':mean(p[2] for p in performance),
            'target_active':mean(p[3] for p in performance),
            'close_top1':mean(p[0] for p in performance if abs(p[4])<=3),
            'far_top1':mean(p[0] for p in performance if abs(p[4])>3),
            'paired_credit':[round(p[0],6) for p in performance]}


def packet_test(engine):
    """Memory control only. A second packet swaps which cut owns each angle."""
    scores = []
    for left in range(0,1800,75):
        for delta in (10,30,60,120,240):
            angles = left,(left+delta)%1800
            good = Reading(('a','b'), ('x','y'), angles,angles)
            swapped = Reading(('a','b'), ('x','y'), angles,angles[::-1])
            a,b = engine.score(good),engine.score(swapped)
            scores.append((credit([a,b],0)[0], b>=THRESHOLD))
    return {'top1': mean(x for x,_ in scores), 'swap_active':mean(y for _,y in scores)}


def summarize(series, metrics):
    return {m:{'mean':mean(row[m] for row in series), 'sd':pstdev(row[m] for row in series)}
            for m in metrics}


def intersections():
    # Wider rotation of q before the two other lines appear. Include the
    # intersection even if it is beyond the visible window, only for the reader.
    records = []
    for s in range(-150,151):
        lines,cuts,n = make_scene(s,0,2)
        p,q = (lines[k] for k in n)
        z = meet(p,q)
        alpha = relative(p.direction,q.direction)
        records.append({'s':s,'offset':angle(s),'z':None if z is None else float(z[0]),
                        'local':bool(cuts),'sectors':[alpha,180-alpha]*2 if cuts else []})
    return records


def one_cut():
    rows = []
    methods = {'exact':Symbolic(),'graded':Symbolic(True),'v8192':Vector(8192,0)}
    for s in STEPS:
        lines, cuts, names = make_scene(s,0,3)
        group, = readings(observe(lines,cuts))
        rows.append({'s':s, 'ticks':[group.left[0],group.right[0]],
                     'truth':meet(lines[names[0]],lines[names[1]]) is None,
                     **{k:e.score(group) for k,e in methods.items()}})
    return rows


def trace(s,t,count=4,extra=None):
    lines,cuts,n = make_scene(s,t,count,extra)
    observed = observe(lines,cuts)
    groups = list(readings(observed))
    cells = list(compose(groups))
    methods = {'exact':Symbolic(),'graded':Symbolic(True),'vector':Vector(8192,0)}
    def info(r):
        return {'support':r.carriers,'cuts':r.cuts, 'ticks':[r.left,r.right],
                'scores':{k:e.score(r) for k,e in methods.items()}}
    result = {'slopes':[s,t],'names':n,'contacts':[[a,b,*v] for (a,b),v in observed.items()],
              'readings':[info(r) for r in groups],
              'compositions':[{'groups':[groups.index(r) for r in cell],
                               'scores':{k:perimeter(e,cell) for k,e in methods.items()}} for cell in cells]}
    if count==4:
        result['evaluator_only']=evaluate(lines,n)
        result['diagonal_after_scoring']=diagonal(lines,n)
    return result


def build():
    full = list(grid())
    cells = [x[1] for x in full]
    labels = [x[2]['both'] for x in full]
    reference = [compare(Symbolic(True),cell)[2] for cell in cells]
    competitions = list(competition())
    raw, aggregate = {}, {}
    view = []
    for (s,t),cell,truth,lines,names in full:
        data = {'st':[s,t], 'points':[[float(x),float(y)] for x,y in truth['vertices']],
                'truth':truth['pairs'], 'angles':[[r.left,r.right] for r in cell],
                'diagonal':diagonal(lines,names)}
        view.append(data)
    for identifier, engine in motors():
        scores = [compare(engine,c) for c in cells]
        combined = [p[2] for p in scores]
        raw[identifier] = {'grid':statistics(combined,reference,labels),
                           'packet':packet_test(engine),
                           'competition':{str(sigma):compete(engine,rows) for sigma,rows in competitions}}
        if identifier in ('exact','graded','v8192/0'):
            for rec, score in zip(view,scores):
                rec[identifier.split('/')[0]] = [round(x,6) for x in score]
        if identifier.endswith('/15'):
            print('Completed',identifier,flush=True)
    for key in ('exact','graded',*(f'v{d}' for d in DIMS),'unbound'):
        series = [r for k,r in raw.items() if k.split('/')[0]==key]
        item = {'grid':summarize([r['grid'] for r in series],['mae']),
                'packet':summarize([r['packet'] for r in series], ['top1','swap_active']),
                'competition':{}}
        for cutoff in CUTOFFS:
            item['grid'][str(cutoff)] = summarize([r['grid']['cutoffs'][str(cutoff)] for r in series],
                                                 ['active','agreed','certified_active','uncertified_active'])
        for sigma,_ in competitions:
            item['competition'][str(sigma)] = summarize([r['competition'][str(sigma)] for r in series],
                ['top1','ties','any_active','target_active','close_top1','far_top1'])
        aggregate[key]=item
    traces = {'single_cut':trace(-12,0,3),'strip':trace(0,12),'almost':trace(0,3),
              'double':trace(0,0),'competitor':trace(0,0,extra=3)}
    summary = {'size':len(cells),'certified':sum(labels),'threshold':THRESHOLD,'width':WIDTH,
               'ticks_per_degree':RESOLUTION,'dimensions':DIMS,'seeds':SEEDS,
               'trials_per_noise':len(competitions[0][1]),'noise':SIGMAS,
               'pairs_in_order':[[e,v] for e,v,*_ in competitions[0][1]],
               'sources':{p.name:sha256(p.read_bytes()).hexdigest() for p in
                    [ROOT/name for name in ('geometry.py','model.py','benchmark.py','report.py','viewer.html')]
                    +[ROOT.parent/'vector_composition'/'core.py']},
               'aggregate':aggregate,'runs':raw}
    return summary, traces, {'grid':view,'intersections':intersections(),'one':one_cut(),'steps':STEPS,
        'threshold':THRESHOLD,'angles':[angle(k) for k in STEPS]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    out = parser.parse_args().output
    from .report import render, viewer
    summary,traces,view = build()
    out.mkdir(parents=True,exist_ok=True)
    for name,obj in [('results',summary),('traces',traces),('sweep',view)]:
        (out/f'{name}.json').write_text(json.dumps(obj, ensure_ascii=False, default=str,
            indent=2 if name=='traces' else None,separators=(',',':'))+'\n', encoding='utf-8', newline='\n')
    (out/'REPORT.md').write_text(render(summary,view), encoding='utf-8', newline='\n')
    (out/'explore.html').write_text(viewer(view), encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
