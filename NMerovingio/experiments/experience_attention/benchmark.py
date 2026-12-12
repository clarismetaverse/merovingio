"""Compare histories while holding the probe fixed and keeping read operations pure."""
from __future__ import annotations

import argparse
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean, pstdev

from ..generative_memory.memory import digest
from .episodes import PRIMARY, SLOPES, QUESTIONS, KEYS, STAGES, curriculum, query, diagram
from .memory import Experience, MODES, ACCESS, ALPHA

ROOT=Path(__file__).parent
DIMS=(512,2048,8192)
SEEDS=tuple(range(16))
CUTOFFS=(.3,.4,.5)
WEIGHTS=(.25,.5,.75)


def engines():
    yield 'exact','exact',8192,0
    yield 'graded','graded',8192,0
    for d in DIMS:
        for seed in SEEDS:
            yield f'v{d}','vector',d,seed


def metrics(rows):
    shares=[r['share'] for r in rows.values()]
    return {'opened':sum(v['open'] for v in rows.values()),
            'local_share':shares[0],'nonlocal_share':sum(shares[1:]),
            'triangle_share':shares[1],'exchange_share':shares[4],
            'diagonal_share':shares[5],
            'local':rows['local']['support'],'diagonal':rows['diagonal']['support'],
            'exchange':rows['exchange']['support'],
            'no_support':int(sum(shares)==0)}


def role_metrics(m):
    # All learned group-role addresses for all encountered elements.
    positive,negative=[],[]
    for name in sorted(m.active):
        for addr,score in m.role_scores(name).items():
            (positive if tuple(addr.split('/')) in m.active[name] else negative).append(score)
    return {'roles':len(positive),'other_roles':len(negative),
            'recall':mean(v>=.10 for v in positive) if positive else None,
            'false_rate':mean(v>=.10 for v in negative) if negative else None}


def aggregate(rows):
    out={}
    for k in rows[0]:
        vals=[r[k] for r in rows if r[k] is not None]
        out[k]={'avg':mean(vals),'sd':pstdev(vals)} if vals else None
    return out


def run(method,dim,seed,mode,events,probes,detailed=False):
    model=Experience(method,mode,dim,seed)
    stages,trace,slopes=[],[],[]
    for i,event in enumerate(events):
        model.learn(event)
        before=model.fingerprint()
        fixed=model.read(probes[PRIMARY,False])
        fresh=model.read(probes[PRIMARY,True])
        stages.append({'fixed':metrics(fixed),'fresh':metrics(fresh),'roles':role_metrics(model)})
        if detailed:
            trace.append({'stage':i,'input_sha256':digest(asdict(probes[PRIMARY,False])),
                          'memory_sha256':before,'fixed':fixed,'fresh':fresh,
                          'roles':{el:model.role_scores(el) for el in model.active},
                          'delta':model.changes[-1] if len(model.changes)>i else None})
        if i==len(events)-1:
            for s in SLOPES:
                slopes.append([metrics(model.read(probes[s,f])) for f in (False,True)])
            sensitivity=[{'alpha':a, 'cutoff':k,
                          'opened':sum(row['support']>=k for row in model.read(probes[PRIMARY,False],a).values()),
                          'fresh_opened':sum(row['support']>=k for row in model.read(probes[PRIMARY,True],a).values())}
                         for a in WEIGHTS for k in CUTOFFS]
        assert model.fingerprint()==before
    return {'stages':stages, 'slopes':slopes, 'sensitivity':sensitivity},trace


def build():
    probes={(s,f):query(s,f) for s in SLOPES for f in (False,True)}
    contract={'questions':QUESTIONS,'stages':STAGES,'goal':None,'probe':asdict(probes[PRIMARY,False]),
              'primary_figure':diagram(),'figures':[diagram(s) for s in SLOPES],
              'events':{diag:[asdict(e) for e in curriculum(diag)] for diag in ('AC','BD')},
              'access':ACCESS,'weight':ALPHA,'dimension':DIMS,'seeds':SEEDS,
              'controls':MODES,'cutoffs':CUTOFFS,'weights':WEIGHTS}
    cases={mode:('AC',mode) for mode in MODES}
    cases.update({'other_diagonal':('BD','full')})
    output,summary,trace={},{},{}
    for case,(diag,mode) in cases.items():
        events=curriculum(diag)
        output[case],summary[case],trace[case]={},{},{}
        for label,method,dim,seed in engines():
            detail=dim==8192 and seed==0
            raw,record=run(method,dim,seed,mode,events,probes,detail)
            output[case].setdefault(label,[]).append(raw)
            if detail:
                trace[case][label]=record
        for label,rows in output[case].items():
            summary[case][label]={
                'stages':[{k:aggregate([r['stages'][i][k] for r in rows])
                           for k in ('fixed','fresh','roles')} for i in range(len(events))],
                'slopes':[{k:aggregate([r['slopes'][i][j] for r in rows])
                           for j,k in enumerate(('fixed','fresh'))} for i in range(len(SLOPES))],
                'sensitivity':[aggregate([r['sensitivity'][i] for r in rows])
                               for i in range(len(WEIGHTS)*len(CUTOFFS))]}
        print('Completed',case,flush=True)
    sources=[ROOT/name for name in ('episodes.py','memory.py','benchmark.py','report.py','viewer.html')]
    sources+=[ROOT.parent/path for path in ('line_sweep/geometry.py','line_sweep/model.py',
              'generative_memory/memory.py','vector_blends/memory.py','vector_composition/core.py')]
    return contract,trace,{'contract_sha256':digest(contract),
       'sources':{p.relative_to(ROOT.parent).as_posix():sha256(p.read_bytes()).hexdigest() for p in sources},
       'summary':summary, 'runs':output}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    out=parser.parse_args().output
    from .report import render,viewer
    contract,trace,result=build()
    out.mkdir(parents=True,exist_ok=True)
    for name,obj in [('contract',contract),('trace',trace),('results',result)]:
        (out/f'{name}.json').write_text(json.dumps(obj,ensure_ascii=False,allow_nan=False,
             indent=None if name=='results' else 2,separators=(',',':'))+'\n',encoding='utf-8',newline='\n')
    (out/'REPORT.md').write_text(render(contract,result),encoding='utf-8',newline='\n')
    (out/'explore.html').write_text(viewer(contract,trace),encoding='utf-8',newline='\n')


if __name__=='__main__':
    main()
