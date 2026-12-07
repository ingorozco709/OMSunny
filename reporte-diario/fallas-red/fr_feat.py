"""Ayudas de lectura: voltajes y eventos de la casa alrededor de un corte, y la tabla de eventos del informe del 25-nov (old_eventos42.json)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fr_rutas as rutas
from fr_util import *
import numpy as np, json
from fr_pipeline import npz
OLD=json.load(open(rutas.aqui('old_eventos42.json')))[1:]
def fo(t):
    d=rd.fecha_bog(t); return f"{d.day} {rd.MESES[d.month-1]} {d.strftime('%H:%M')}"
_cache={}
def VOLT(R):
    """voltajes A,B,C del medidor de red de la casa (arrays t, v[3])"""
    r=R['sys']['red'][0]
    k=r['id']
    if k not in _cache:
        Z=npz(k)
        t=Z['voltageA'][0]
        V=np.vstack([Z[x][1] if x in Z and len(Z[x][1])==len(t) else np.full(len(t),np.nan,dtype=np.float32) for x in ('voltageA','voltageB','voltageC')])
        _cache[k]=(t,V)
    return _cache[k]
def EVS(R):
    out=[]
    for r in R['sys']['red']:
        out+=EV.get(r['id'],[])
    return sorted(out)
def rel(t,a): return int(round((t-a)/1000))
def resumen_corte(R,c,wpre=30*60000,wpost=15*60000):
    a=c['a']; b=c['b']
    L=EVS(R)
    pre=[(rel(t,a),v) for t,v in L if a-wpre<=t<a and v not in('po','pr')]
    dur=[(rel(t,a),v) for t,v in L if a<t<(b or a) and v not in('po','pr')]
    post=[(rel(t,b),v) for t,v in L if b and b<=t<=b+wpost and v not in('po','pr')]
    return pre,dur,post
