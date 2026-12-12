"""Exhaustive two-edge proposals. Compare homologous cues without circle training."""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import asdict,replace
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean

from .patterns import Memory, proposals, triangle_lessons
from .scenes import CASES, PREMISES, scene

ROOT=Path(__file__).parent
DIMS=(512,2048,8192)
SEEDS=tuple(range(16))
VARIANTS=24


def measures(ranking,expected):
    best=ranking[0][0]
    first=[p.actions for s,p in ranking if abs(best-s)<1e-10]
    if not expected:
        return {'ties':len(first)}
    target,=[s for s,p in ranking if p.actions==expected]
    return {'ties':len(first),'rank':1+sum(s>target+1e-10 for s,_ in ranking),
            'included':int(expected in first),'unique':int(first==[expected]),
            'credit':int(expected in first)/len(first),
            'margin':target-max(s for s,p in ranking if p.actions!=expected)}


def engines(lessons):
    all_packets=[p for _,p in lessons]
    scalene=all_packets[len(all_packets)//2:]
    for mode in ('positive','dense','scalene','no_arm_mark'):
        training=scalene if mode=='scalene' else all_packets
        if mode=='no_arm_mark':
            training=[replace(p,features=tuple((k,'unknown' if k=='equal_new' else v)
                                               for k,v in p.features)) for p in all_packets]
        for kind in ('exact','graded','vector'):
            for d in DIMS if kind=='vector' else (None,):
                if mode!='positive' and d not in (8192,None):
                    continue
                for seed in SEEDS if kind=='vector' else (0,):
                    m=Memory(kind,d or 8192,seed,'dense' if mode=='dense' else 'positive')
                    m.observe(training)
                    yield mode+'/'+(f'v{d}' if d else kind),seed,m.rank
    def count(ps):
        return sorted(((sum(v=='yes' for _,v in p.features)/len(p.features),p) for p in ps),
                      key=lambda x:-x[0])
    def blank(ps):
        return [(0.,p) for p in ps]
    yield 'count',0,count
    yield 'empty',0,blank


def named(t,actions):
    key={v:k for k,v in t.labels.items()}
    def label(e):
        a,b=[key[k] for k in e]
        if 'O' in (a,b):
            return 'O'+(b if a=='O' else a)
        return ''.join(sorted((a,b)))
    return sorted(label(e) for e in actions)


def signature(ps,expected):
    return Counter((p.features,p.actions==expected) for p in ps)


def build():
    lessons=triangle_lessons()
    suite=list(engines(lessons))
    results={}
    for case in CASES:
        results[case]={}
        for premise in PREMISES:
            t=scene(case,premise)
            packets=proposals(t.visible)
            reference=signature(packets,t.expected)
            # Scores use only the feature multiset. Verify the sufficient statistic
            # before reusing one ranking across isomorphic presentations.
            for i in range(1,VARIANTS):
                other=scene(case,premise,i)
                assert signature(proposals(other.visible),other.expected)==reference
            raw={}
            names={}
            for key,seed,rank in suite:
                ranking=rank(packets)
                raw.setdefault(key,[]).append(measures(ranking,t.expected))
                if seed==0:
                    names[key]=[{'segments':named(t,p.actions),'score':round(s,9),
                                 'first':bool(abs(s-ranking[0][0])<1e-10)}
                                for s,p in ranking]
            summary={k:{field:mean(row[field] for row in rows) for field in rows[0]} for k,rows in raw.items()}
            labels={'positions':{k:t.positions[v] for k,v in t.labels.items()},
                    'strokes':[[{v:k for k,v in t.labels.items()}[n] for n in stroke]
                               for stroke in t.visible.strokes],
                    'expected':named(t,t.expected)}
            results[case][premise]={'observations':asdict(t.visible),'evaluator':labels,
                'features':[{'segments':named(t,p.actions),'cues':[k for k,v in p.features if v=='yes']}
                            for p in packets], 'candidates':len(packets),'runs':raw,
                'summary':summary,'rankings':names}
        print(case,flush=True)
    sources=[ROOT/k for k in ('scenes.py','patterns.py','benchmark.py','report.py','viewer.html')]
    sources.append(ROOT.parent/'vector_composition'/'core.py')
    return {'dimensions':DIMS,'seeds':SEEDS,'variants':VARIANTS,
            'sources':{p.relative_to(ROOT.parent).as_posix():sha256(p.read_bytes()).hexdigest() for p in sources},
            'training':[{'scene':asdict(w),'removed':asdict(p)} for w,p in lessons],
            'cases':results}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    out=parser.parse_args().output
    from .report import render,viewer
    result=build()
    out.mkdir(exist_ok=True,parents=True)
    (out/'results.json').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'),allow_nan=False)
                                   +'\n',encoding='utf-8',newline='\n')
    (out/'REPORT.md').write_text(render(result),encoding='utf-8',newline='\n')
    (out/'explore.html').write_text(viewer(result),encoding='utf-8',newline='\n')


if __name__=='__main__':
    main()
