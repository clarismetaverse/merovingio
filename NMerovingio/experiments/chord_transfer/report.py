"""Generate the report and offline interactive comparison."""
import json
from pathlib import Path

TITLES={'lines':'Soli incroci','centre':'O punto medio di CD','circle':'Raggi uguali',
        'extra':'Tre punti extra','second_chord':'Due corde, una marcata',
        'two_marks':'Due corde marcate','bare':'Senza diametro',
        'false_hub':'Centro dichiarato errato','off_centre':'Centro assente'}
MODES={'positive/v8192':'Vettori 8192','positive/graded':'Simbolico graduato',
       'positive/exact':'Simbolico esatto','count':'Conteggio senza esperienza',
       'dense/v8192':'Prima regola vettoriale','scalene/graded':'Soli scaleni, graduato',
       'empty':'Nessun criterio'}


def render(result):
    rows=['# Panoptikon v0.11 · La costruzione di III.3','',
          '[Protocollo](../README.md) · [Esplora la figura](explore.html) · [Risultati completi](results.json)','',
          'Il sistema seleziona una coppia di segmenti mancanti fra tutte quelle possibili. '
          'Si valuta se OA e OB sono la sola coppia al primo posto. Le due direzioni di III.3 sono eseguite separatamente. '
          'Le percentuali vettoriali misurano la stabilità su 16 codifiche della stessa struttura. '
          'Il simbolico e il conteggio sono deterministici. Uno zero può indicare una parità.','']
    for premise,title in [('midpoint','AM = MB'),('right','CD perpendicolare ad AB')]:
        rows+=['## Premessa · '+title,'','| Caso | Coppie | Vettori 512 | 2048 | 8192 | Graduato | Esatto | Conteggio |',
               '|---|---:|---:|---:|---:|---:|---:|---:|']
        for k,name in TITLES.items():
            if k=='off_centre':
                continue
            r=result['cases'][k][premise]
            vals=[r['summary'][key]['unique'] for key in ('positive/v512','positive/v2048','positive/v8192',
                  'positive/graded','positive/exact','count')]
            rows.append(f"| {name} | {r['candidates']} | "+' | '.join(f"{v:.2%}" for v in vals)+' |')
        rows+=['','### Prime proposte nella figura con raggi uguali','',
               '| Metodo | Prime coppie, seed 0 | Posizione media di OA e OB | Credito con parità |',
               '|---|---|---:|---:|']
        base=result['cases']['circle'][premise]
        for k,label in MODES.items():
            tops=[' + '.join(p['segments']) for p in base['rankings'][k] if p['first']]
            row=base['summary'][k]
            rows.append(f"| {label} | "+('Tutte' if len(tops)==base['candidates'] else ' / '.join(tops))
                        +f" | {row['rank']:.2f} | {row['credit']:.2%} |")
        rows+=['','La posizione conta le coppie strettamente migliori più uno. '
               'Il credito vale 1/k se OA e OB sono fra i k primi ex aequo. '
               'La prova senza diametro omette anche la premessa e compare identica in entrambe le tabelle.','']
    rows+=['## Come leggere il risultato','',
           'La prima regola premiava anche la coincidenza di informazioni assenti e fallisce nel caso standard. '
           'Dopo la prova pilota abbiamo cambiato la rappresentazione e la regola per valorizzare solo relazioni presenti. '
           'È un risultato esplorativo sulla stessa famiglia di figure.','',
           'Con le sole incidenze tre vertici possono completare il triangolo sulla corda. '
           'Marcare O come punto medio di CD non basta ai descrittori attuali. '
           'L’uguaglianza di tutte le distanze dal centro ai punti della circonferenza distingue O. '
           'Il conteggio degli indizi senza memoria ottiene anch’esso la scelta desiderata.','',
           'Con due corde marcate ci sono due completamenti equivalenti. Lo zero nella colonna delle scelte uniche '
           'non implica che la proposta sia sbagliata. Se la classe di distanze uguali è associata artificialmente '
           'a X, il sistema può seguire X. Se il centro non è disponibile, OA e OB non sono candidabili e non si '
           'assegna un punteggio. Il programma non ha una regola di astensione.','',
           'Le 24 trasformazioni di ogni caso conservano lo stesso insieme di descrittori e lo stesso bersaglio '
           'a meno dei nomi. Non sono repliche indipendenti. Il bersaglio misurato è la costruzione di Euclide, '
           'senza escludere procedimenti alternativi.']
    return '\n'.join(rows)+'\n'


def viewer(result):
    data={'titles':TITLES,'methods':MODES,'cases':{}}
    for k,c in result['cases'].items():
        data['cases'][k]={}
        for direction,r in c.items():
            data['cases'][k][direction]={'figure':r['evaluator'],'size':r['candidates'],
                'methods':{m:{'top':[p['segments'] for p in r['rankings'][m] if p['first']],
                              'unique':r['summary'][m].get('unique')} for m in MODES if m!='empty'}}
    data['methods']={k:v for k,v in MODES.items() if k!='empty'}
    return Path(__file__).with_name('viewer.html').read_text(encoding='utf-8').replace(
        '__DATA__',json.dumps(data,ensure_ascii=False,separators=(',',':')))
