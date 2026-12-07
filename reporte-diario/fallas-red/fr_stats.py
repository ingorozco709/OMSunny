"""Estadísticas del informe: eventos de red (cortes de las casas que empiezan con menos de 3 min de diferencia en una ciudad), clasificación del informe del 25-nov y cifras de apoyo."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fr_rutas as rutas
from fr_feat import *
import collections, statistics as st
FALL=('Sin respaldo','Retardo de transferencia','Caída durante el respaldo')
def cargar(path='RS_now.pkl'):
    P=pickle.load(open(rutas.trabajo(path),'rb')); return P['RS'],P['W1']
lab={}
for r in OLD:
    k=(r[0],r[1].upper())
    if r[2].startswith('Por fases') and 'sin corte' not in r[2]: lab[k]='F'
    elif r[2].startswith('Otras señales: regreso'): lab[k]='R'
    elif r[2].startswith('Otras señales: neutro'): lab[k]='N'
    elif 'sin corte' in r[2]: lab[k]='S'
def estadisticas(RS):
    ev=rd.eventos_de_red(RS)
    cuts=[(R,c) for R in RS for c in R['cortes']]
    out=dict(casas=len(RS),eventos_corte=len(ev),cortes=len(cuts))
    isf=lambda c:c['veredicto'] in FALL
    out['fallos']=sum(1 for R,c in cuts if isf(c))
    clase={}
    for e in ev:
        k=(fo(e['ini']),e['ciudad'])
        e['clase']=lab.get(k,'G')
        if e['clase']=='S': e['clase']='G'   # no debería ocurrir
    por=collections.defaultdict(lambda:[0,0,0])
    for e in ev:
        cl=e['clase']
        por[cl][0]+=1
        for R,c in e['m']:
            por[cl][1]+=1; por[cl][2]+=isf(c)
    out['por_clase']={k:tuple(v) for k,v in por.items()}
    # menos de 10 s
    c10=[c for R,c in cuts if c['dur']<10]
    out['lt10']=(len(c10),sum(isf(c) for c in c10))
    # repetidos: el corte empieza a <=60 s del fin del anterior de la misma casa
    rep=[];
    for R in RS:
        cs=sorted(R['cortes'],key=lambda c:c['a'])
        for i,c in enumerate(cs):
            if i>0 and cs[i-1]['b'] is not None and c['a']-cs[i-1]['b']<=60000: rep.append(c)
    out['rep']=(len(rep),sum(isf(c) for c in rep))
    vol=[(R,c) for R,c in cuts if c['volver']>0]
    out['volver']=(len(vol),)
    for marca in ('DEYE','LIVOLTEK'):
        xs=[c['volver'] for R,c in vol if R['sys']['marca']==marca]
        out['volver_'+marca]=(len(xs),st.median(xs) if xs else None)
    out['marcas']=collections.Counter(R['sys']['marca'] for R,c in cuts)
    # 3-oct
    e3=[e for e in ev if fo(e['ini'])=='3 oct 10:07' and e['ciudad']=='CALI']
    if e3:
        e=e3[0]; out['oct3']=(len(e['m']),sum(isf(c) for R,c in e['m']),round(max(c['dur'] for R,c in e['m'])/3600,2))
    out['veredictos']=collections.Counter(c['veredicto'] for R,c in cuts)
    return out,ev
if __name__=='__main__':
    RS,W1=cargar('RS_now.pkl')
    out,ev=estadisticas(RS)
    print(f'{len(RS)} casas, hasta {rd.hbd(W1)}')
    for k,v in out.items(): print('  ',k,v)
