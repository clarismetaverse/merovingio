"""Human-readable outputs from the stored histories."""
from pathlib import Path
import json

CASES={'full':'Memoria completa','frozen':'Memoria congelata','static_elements':'Elementi fermi',
       'identity_only':'Sole appartenenze','shuffled':'Associazioni ruotate',
       'bound_angles':'Solo angoli delle rette osservate','other_diagonal':'Diagonale BD'}
LABELS={'v8192':'Vettori 8192','graded':'Simbolico graduato','exact':'Simbolico esatto'}


def viewer(contract,trace):
    template=Path(__file__).with_name('viewer.html').read_text(encoding='utf-8')
    data={'contract':contract,'trace':trace,'cases':CASES,'labels':LABELS}
    return template.replace('__DATA__',json.dumps(data,ensure_ascii=False,separators=(',',':')))


def render(contract,result):
    summary=result['summary']
    def tab(method='v8192',case='full',stage=-1,probe='fixed'):
        return {key:v['avg'] for key,v in summary[case][method]['stages'][stage][probe].items()}
    out=['# Panoptikon v0.10 · La stessa figura dopo sei esperienze','',
         '[Vista interattiva da scaricare](explore.html) · [Protocollo](../README.md) · '
         '[Dati di ingresso](contract.json) · [Traccia](trace.json) · [Risultati completi](results.json)','',
         'Le rette p e q vengono riportate all’incrocio di partenza dopo ogni episodio. '
         'Il loro angolo acuto è di circa 47,73°, osservato come 47,7°. Il primo stato contiene già l’esperienza '
         'del solo incrocio. Non viene fornito un obiettivo. La soglia di apertura è 0,40. '
         'Le medie vettoriali sono su 16 codifiche per dimensione.','',
         '## Quanto spazio conserva la domanda locale?', '',
         'La quota è il punteggio di una domanda diviso per la somma di tutti i punteggi. '
         'Un calo di quota può dipendere interamente dalla comparsa di altre domande. La prima colonna numerica '
         'permette di controllare il punteggio locale prima della normalizzazione.', '',
         '| Dopo | Locale grezzo, vettori | Quota locale, vettori | Graduato | Esatto | Domande aperte, vettori |',
         '|---|---:|---:|---:|---:|---:|']
    for i,stage in enumerate(contract['stages']):
        v=tab(stage=i)
        other=[tab(m,stage=i)['local_share'] for m in ('graded','exact')]
        out.append(f"| {stage} | {v['local']:.3f} | {v['local_share']:.2%} | {other[0]:.2%} | "
                   f"{other[1]:.2%} | {v['opened']:.2f} |")
    out+=['','## Risposta finale, a parità di angolo','',
          'Le colonne riportano punteggi grezzi. Con x e y si assegnano due identità mai incontrate alla stessa '
          'geometria. Cambiare coerentemente i nomi in tutta la storia conserverebbe invece la continuità.', '',
          '| Metodo | Scambio su p,q | Scambio su x,y | Diagonale su p,q | Diagonale su x,y |',
          '|---|---:|---:|---:|---:|']
    for m,label in LABELS.items():
        a,b=tab(m),tab(m,probe='fresh')
        out.append(f"| {label} | {a['exchange']:.3f} | {b['exchange']:.3f} | {a['diagonal']:.3f} | {b['diagonal']:.3f} |")
    out+=['','## Controlli sulla causa del richiamo','',
          'Vettori a 8192 dimensioni, stato finale. Le associazioni ruotate conservano per costruzione la somma '
          'dei punteggi e il numero di aperture. La domanda locale resta fissa. Il controllo sui proprietari '
          'è esplorativo ed è stato aggiunto dopo la prima lettura.', '',
          '| Condizione | Aperte su p,q | Quota locale | Scambio su p,q | Diagonale su p,q | Diagonale su x,y |',
          '|---|---:|---:|---:|---:|---:|']
    for case,label in CASES.items():
        a,b=tab(case=case),tab(case=case,probe='fresh')
        out.append(f"| {label} | {a['opened']:.2f} | {a['local_share']:.2%} | {a['exchange']:.3f} | "
                   f"{a['diagonal']:.3f} | {b['diagonal']:.3f} |")
    out+=['', 'L’angolo tra AC e i lati u e v misura circa 47,55°. Quello tra AC e i lati p e q misura '
          'circa 27,30°. Il confronto di gruppo permette a p e q di richiamare l’angolo di altri membri. '
          'Se il confronto angolare si limita alle rispettive appartenenze o se la storia usa BD, '
          'il supporto in più quasi scompare. La selezione per somiglianza angolare non certifica alcuna diagonale '
          'nel disegno attuale.','',
          '## Lettura dei ruoli dagli elementi','',
          'Per ogni elemento si interrogano tutte le coppie gruppo–ruolo note. La soglia di decodifica è 0,10. '
          'Il riferimento è il registro delle appartenenze inserite. Qui si misura la fedeltà della memoria.','',
          '| Metodo | Ruoli ricordati | Falsi richiami tra ruoli estranei |',
          '|---|---:|---:|']
    for m,label in [('v512','Vettori 512'),('v2048','Vettori 2048'),*LABELS.items()]:
        values=summary['full'][m]['stages'][-1]['roles']
        out.append(f"| {label} | {values['recall']['avg']:.2%} | {values['false_rate']['avg']:.2%} |")
    out+=['','## Sensibilità delle aperture','',
          'Media del numero di aperture finali sulle rette note con 8192 dimensioni. Il peso residuo va '
          'alla somiglianza angolare. Le differenze vicino al confine di decisione dipendono anche '
          'dalle fluttuazioni della codifica.', '',
          '| Peso delle appartenenze | Soglia 0,30 | 0,40 | 0,50 |','|---|---:|---:|---:|']
    for weight in contract['weights']:
        data=[v for v in summary['full']['v8192']['sensitivity'] if v['alpha']['avg']==weight]
        out.append(f"| {weight:.2f} | "+' | '.join(f"{r['opened']['avg']:.2f}" for r in data)+' |')
    out+=['','## Controllo su altre inclinazioni','',
          'Richiamo grezzo della diagonale su due identità nuove. Ogni riga è una lettura indipendente della '
          'stessa memoria finale. Le inclinazioni speculari condividono l’angolo acuto per definizione.', '',
          '| Pendenza di q | Angolo acuto | AC vettori | AC graduato | AC esatto | BD vettori |',
          '|---:|---:|---:|---:|---:|---:|']
    for i,f in enumerate(contract['figures']):
        values=[summary[case][m]['slopes'][i]['fresh']['diagonal']['avg'] for case,m in
                [('full','v8192'),('full','graded'),('full','exact'),('other_diagonal','v8192')]]
        out.append(f"| {f['s']/100:+.2f} | {f['acute']:.1f}° | "+' | '.join(f"{x:.3f}" for x in values)+' |')
    out+=['','## La preferenza si inverte?', '',
          'Controllo esplorativo scelto dopo avere osservato le altre inclinazioni. Si confrontano due storie '
          'della stessa lunghezza su identità nuove. Cambia soltanto la diagonale dell’ultimo episodio. '
          'Ogni cella indica il punteggio della domanda sulla diagonale dopo AC meno quello dopo BD. '
          'Un valore negativo favorisce la storia con BD. La colonna finale è la differenza tra le prime due.', '',
          '| Metodo | A 47,7° | A 35,0° | Differenza |','|---|---:|---:|---:|']
    for m,label in LABELS.items():
        differences=[]
        for s in (-110,-70):
            i=next(i for i,f in enumerate(contract['figures']) if f['s']==s)
            a,b=(summary[case][m]['slopes'][i]['fresh']['diagonal']['avg'] for case in ('full','other_diagonal'))
            differences.append(a-b)
        a,b=differences
        out.append(f"| {label} | {a:+.3f} | {b:+.3f} | {a-b:+.3f} |")
    out+=['','La diagonale più evocata cambia con l’angolo nella lettura vettoriale e in quella simbolica '
          'graduata. Il confronto esatto non trova coincidenze al decimo di grado in queste due prove. '
          'La regola angolare è assegnata e ogni memoria ha visto una sola diagonale. Non è una scelta '
          'fra due diagonali in una memoria che le conosce entrambe.','',
          '## Che cosa possiamo concludere','',
          'L’arricchimento dei ruoli cambia le domande accessibili. Lo stesso effetto si ottiene con un indice '
          'simbolico graduato. Il richiamo della diagonale su identità nuove deriva soprattutto '
          'dalla vicinanza fra angoli. La coppia di rette da sola non determina come proseguire la costruzione.', '',
          'Gli episodi, le domande associate, i pesi e la regola di apertura sono predisposti. Non vi è una risposta '
          'ottima indipendente. La ridistribuzione dell’attenzione non dimostra un miglioramento della capacità '
          'di risolvere problemi o la scoperta spontanea delle domande.']
    return '\n'.join(out)+'\n'
