"""Paso 3. Corre el cálculo de cortes y respaldo de todas las casas hasta la hora de la descarga (trabajo/cache/meta.json) y guarda trabajo/RS_now.pkl."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fr_rutas as rutas
from fr_pipeline import *
import json
meta=json.load(open(os.path.join(rutas.CACHE,'meta.json')))
W1=meta['AHORA']
print('W1 =',rd.hbd(W1))
RS=correr(W1)
quitar_estimados(RS)    # sin los cortes estimados que no están en curso
ev=rd.eventos_de_red(RS)
cuts=[(R,c) for R in RS for c in R['cortes']]
FALL=('Sin respaldo','Retardo de transferencia','Caída durante el respaldo')
fall=[c for R,c in cuts if c['veredicto'] in FALL]
print('casas',len(RS),'eventos',len(ev),'cortes',len(cuts),'fallos',len(fall),f'{100*len(fall)/len(cuts):.2f} %')
import collections
print(collections.Counter(c['veredicto'] for R,c in cuts))
print('abiertos:',[(R['sys']['casa'],rd.hbd(c['a'])) for R,c in cuts if c['abierto']])
pickle.dump(dict(RS=RS,W1=W1),open(rutas.trabajo('RS_now.pkl'),'wb'))
