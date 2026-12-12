"""Open directions. Run from repository root with python -m."""
import csv
import json
from pathlib import Path
from statistics import mean, pstdev
from .fields import catalog, history, suite
from .memory import Space, encode

HERE = Path(__file__).parent
CONTROLS = ('inscribed','matched','split','detached','frozen')
MODES = {'whole':None,'parts':3,'pairs':2,'contacts':1}
DIMS = (512,2048,8192)
N = 24


def train(control, method, order, dim=8192, seed=0):
    m = Space(method,dim,seed,order)
    for i, f in enumerate(history(control)):
        # Equal exposure across controls, skipping the purely extrafocal mark.
        if i != 3 and (i < 2 or control != 'frozen'):
            m.learn(f)
        yield m


def contrast(scores):
    return scores['joint']-scores['split']


def run(control,method,mode,dim=8192,seed=0):
    probes = suite()
    rows = []
    for m in train(control,method,MODES[mode],dim,seed):
        scores = {k:m.read(f) for k,f in probes.items()}
        scores['gap'] = contrast(scores)
        rows.append(scores)
    return rows


def summarize(rows):
    changes = [r[2]['gap']-r[1]['gap'] for r in rows]
    return dict(trace=[{k:mean(r[i][k] for r in rows) for k in rows[0][i]}
                       for i in range(len(rows[0]))],
                sd=pstdev(changes),positive=sum(x>1e-10 for x in changes),
                after_positive=sum(r[2]['gap']>1e-10 for r in rows))


def sweep():
    data = {}
    raw = []
    for control in CONTROLS:
        data[control] = {}
        for mode in MODES:
            models = data[control][mode] = {}
            for name in ['symbolic','exact',*DIMS]:
                if name == 'exact' and mode != 'whole':
                    continue
                rows = []
                for seed in range(N if isinstance(name,int) else 1):
                    trace = run(control,'vector',mode,name,seed) if isinstance(name,int) else run(control,name,mode)
                    rows.append(trace)
                    raw.append([control,mode,name,seed,trace[1]['gap'],trace[2]['gap'],
                                trace[2]['gap']-trace[1]['gap']])
                models[str(name)] = summarize(rows)
    return data,raw


def scan():
    # Collapse equivalent stimuli before ranking, using the original object contacts.
    unique = {}
    for masks,f in catalog():
        unique.setdefault(tuple(sorted(encode(f).items())),(masks,f))
    result = []
    for mode in ('whole','parts'):
        samples = []
        for seed in range(-1,N):
            stream = train('inscribed','symbolic' if seed<0 else 'vector',MODES[mode],8192,seed)
            next(stream)
            def read(m):
                return [m.read(f) for _,f in unique.values()]
            before = read(next(stream))
            after = read(next(stream))
            samples.append([b-a for a,b in zip(before,after)])
        for (masks,_), values in zip(unique.values(),zip(*samples)):
            result.append([mode,' '.join(map(str,masks)) or '-',values[0],mean(values[1:]),
                           pstdev(values[1:]),sum(x>0 for x in values[1:])])
    return result


def write_csv(path,header,rows):
    with path.open('w',encoding='utf8',newline='') as out:
        w = csv.writer(out,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)


def main():
    out = HERE/'results'
    out.mkdir(exist_ok=True)
    data,raw = sweep()
    scan_rows = scan()
    write_csv(out/'seeds.csv','history mode method seed before after delta',raw)
    write_csv(out/'catalog.csv','mode masks symbolic_delta vector_delta sd positive',scan_rows)
    payload = json.dumps(data,ensure_ascii=False,indent=2)
    (out/'traces.json').write_text(payload+'\n',encoding='utf8')
    template = (HERE/'viewer.html').read_text(encoding='utf8')
    (out/'explore.html').write_text(template.replace('__DATA__',json.dumps(data)),encoding='utf8')
    report = ['# Merovingio v0.12 · Risultati','',
              'Scarto = curva comune meno tre curve distinte. Δ = scarto dopo meno scarto prima. '
              'Le figure di prova sono aperte. Le medie vettoriali usano 24 semi. '
              'La deviazione standard misura solo la variabilità della codifica.','',
              '| Storia | Codifica | Metodo | Prima | Dopo | Δ | σ Δ | Dopo > 0 |',
              '|---|---|---|---:|---:|---:|---:|---:|']
    for control,modes in data.items():
        for mode,models in modes.items():
            for name,r in models.items():
                a,b = [t['gap'] for t in r['trace'][1:3]]
                n = N if name.isdigit() else 1
                report.append(f"| {control} | {mode} | {name} | {a:.5f} | {b:.5f} | {b-a:.5f} | {r['sd']:.5f} | {r['after_positive']}/{n} |")
    report += ['','## Variazione per sonda dopo la sola iscrizione','',
               '| Sonda | Intero simbolico | Intero 8192 | Parti simbolico | Parti 8192 |',
               '|---|---:|---:|---:|---:|']
    for key in suite():
        line = [key]
        for mode in ('whole','parts'):
            for method in ('symbolic','8192'):
                t = data['inscribed'][mode][method]['trace']
                line.append(f"{t[2][key]-t[1][key]:+.5f}")
        report.append('| '+' | '.join(line)+' |')
    report += ['','## Esplorazione combinatoria','']
    for mode in ('whole','parts'):
        rows = [r for r in scan_rows if r[0]==mode and '7' not in r[1]]
        report.append(f"- {mode} · Senza la tripla osservata, Δ positivo in {sum(r[2]>0 for r in rows)}/{len(rows)} casi simbolici e {sum(r[3]>0 for r in rows)}/{len(rows)} casi vettoriali in media. In {sum(r[5]==N for r in rows)} casi cresce per tutti i semi.")
    report += ['','[Protocollo, legenda e limiti](../README.md)']
    (out/'REPORT.md').write_text('\n'.join(report)+'\n',encoding='utf8')


if __name__ == '__main__':
    main()
