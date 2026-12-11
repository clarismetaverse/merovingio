"""Reports generated from the same raw results as the paired tests."""
import json
from pathlib import Path

from .model import THRESHOLD


def viewer(view):
    template = Path(__file__).with_name('viewer.html').read_text(encoding='utf-8')
    return template.replace('__DATA__',json.dumps(view,separators=(',',':'),ensure_ascii=False))


NAMES = {'exact':'Simbolico esatto','graded':'Simbolico graduato','v512':'Vettori 512',
         'v2048':'Vettori 2048','v8192':'Vettori 8192','unbound':'Vettori 8192 senza ruoli'}


def render(result, view):
    agg = result['aggregate']
    n = result['size']
    def frequency(row):
        return f"{row['mean']:.2%}"
    def cell(s,t):
        i,j = (view['steps'].index(k) for k in (s,t))
        return view['grid'][i*len(view['steps'])+j]
    out = ['# Panoptikon v0.9 · Quando emerge il parallelogramma?', '',
           '[Esperimento interattivo da scaricare](explore.html) · [Protocollo](../README.md) · '
           '[Tracce](traces.json) · [Risultati completi](results.json) · [Figure](sweep.json)', '',
           '## Una costruzione in due rotazioni', '',
           'Due rette incidenti diventano parallele. Una prima trasversale rende confrontabili gli angoli ai due incroci. '
           'Se si aggiunge una seconda trasversale, i ruoli si possono scambiare. Il punteggio congiunto è il minore '
           'dei due punteggi. La soglia di richiamo è 0,70. La colonna finale è calcolata a parte con frazioni esatte.', '',
           'Scarti orientati fra le direzioni, in gradi. Per questa tabella i vettori usano il seed 0.', '',
           '| Prima coppia | Seconda coppia | Vettori 8192 | Simb. graduato | Simb. esatto | Due coppie parallele |',
           '|---:|---:|---:|---:|---:|---|']
    for s,t in ((-24,20),(-6,20),(0,20),(0,12),(0,7),(0,6),(0,1),(0,0),(0,-1),(0,-7)):
        row = cell(s,t)
        angles = [view['angles'][view['steps'].index(i)] for i in (s,t)]
        out.append(f"| {angles[0]:+.2f}° | {-angles[1]:+.2f}° | {row['v8192'][2]:.3f} | "
                   f"{row['graded'][2]:.3f} | {row['exact'][2]:.3f} | {'Sì' if all(row['truth']) else 'No'} |")
    out += ['', '## Intera griglia', '',
            f"Tra le {n} configurazioni, {result['certified']} soddisfa entrambe le condizioni esatte. "
            'Per i vettori le celle riportano medie su 16 codifiche. Le attivazioni ulteriori indicano '
            'somiglianza con lo schema anche dove il controllo darebbe risposta negativa. '
            'L’accordo è con il simbolico graduato a soglia 0,70. Lo scarto è la differenza assoluta media di punteggio rispetto allo stesso riferimento.', '',
            '| Metodo | Attive a 0,60 | A 0,70 | A 0,80 | Attive senza conferma a 0,70 | Accordo | Scarto |',
            '|---|---:|---:|---:|---:|---:|---:|']
    for key,label in NAMES.items():
        g = agg[key]['grid']
        row = g[str(THRESHOLD)]
        counts = ' | '.join(f"{g[str(k)]['active']['mean']:.1f}" for k in (.6,.7,.8))
        out.append(f"| {label} | {counts} | {row['uncertified_active']['mean']:.1f} | "
                   f"{row['agreed']['mean']/n:.2%} | {g['mae']['mean']:.4f} |")
    out += ['', '## Una sola scelta fra tre figure', '',
            'Con una quinta retta compaiono tre gruppi di quattro rette e un unico parallelogramma. '
            'Ogni metodo riceve le stesse osservazioni. Si sceglie il punteggio maggiore anche se è sotto soglia. '
            'In parità il credito è ripartito in parti uguali. Una scelta casuale vale 33,33%. '
            'Ogni colonna usa 256 prove abbinate. Il rumore è la deviazione standard in gradi per incrocio.', '',
            '| Metodo | 0° | 0,25° | 1° | 3° | Parità a 1° | Bersaglio sopra soglia a 1° |',
            '|---|---:|---:|---:|---:|---:|---:|']
    for key,label in NAMES.items():
        c = agg[key]['competition']
        top = ' | '.join(frequency(c[str(k)]['top1']) for k in result['noise'])
        out.append(f"| {label} | {top} | {frequency(c['1.0']['ties'])} | {frequency(c['1.0']['target_active'])} |")
    out += ['', 'Si può manifestare un richiamo forte per più gruppi contemporaneamente. '
            'Superare la soglia e prevalere sui concorrenti sono due risultati distinti.', '',
            '### Quanto pesa la somiglianza del concorrente?', '',
            'A 1° di rumore, separiamo le prove in cui la quinta retta devia dalla prima di circa 0,57° o 1,72° '
            'da quelle con deviazione di circa 5,14° o 10,20°. La dispersione indica la deviazione standard '
            'fra codifiche sul totale delle prove a 1°, in punti percentuali. Le letture simboliche sono deterministiche '
            'a osservazioni fissate.', '',
            '| Metodo | Vicina | Lontana | Dispersione |', '|---|---:|---:|---:|']
    for key,label in NAMES.items():
        row = agg[key]['competition']['1.0']
        out.append(f"| {label} | {frequency(row['close_top1'])} | {frequency(row['far_top1'])} | "
                   f"{row['top1']['sd']*100:.2f} |")
    out += ['', '## A quale trasversale appartiene l’angolo?', '',
            'Prova separata di memoria su 120 pacchetti sintetici. Il candidato alternativo scambia i due angoli '
            'lasciandone invariato l’insieme. I pacchetti scambiati non sono necessariamente realizzabili come figura.', '',
            '| Metodo | Preferenza per il binding originale | Scambio ancora sopra soglia |', '|---|---:|---:|']
    for key,label in NAMES.items():
        row = agg[key]['packet']
        out.append(f"| {label} | {frequency(row['top1'])} | {frequency(row['swap_active'])} |")
    out += ['', '## Interpretazione', '',
            'Il confronto graduato permette di anticipare il doppio parallelismo e tollera misure imprecise. '
            'La stessa gradualità può essere espressa sui simboli con una funzione della distanza angolare. '
            'Il test non stabilisce un vantaggio esclusivo dei vettori. Togliendo il legame con la trasversale '
            'si perde la capacità di distinguere lo scambio dei due valori nella prova di memoria.', '',
            'La grammatica che compone due letture reciproche è stata programmata. Nessun metodo riceve '
            'il nome della figura o l’esito geometrico. La griglia descrive configurazioni della stessa famiglia, '
            'senza apprendimento lungo la traiettoria. La prova non misura la scoperta autonoma di una nuova regola.']
    return '\n'.join(out)+'\n'
