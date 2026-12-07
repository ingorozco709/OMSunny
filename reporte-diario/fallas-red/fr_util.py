"""Carga común: sistemas del reporte diario (Metrum, solo lectura) y los eventos descargados (trabajo/eventos.pkl)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fr_rutas as rutas
import fr_base as fb, pickle, collections, datetime as dt, warnings
warnings.filterwarnings('ignore')
rd=fb.rd
P=pickle.load(open(rutas.trabajo('eventos.pkl'),'rb')); EV=P['EV']
devs,SYS,EXC=fb.sistemas()
def h(t): return (dt.datetime.utcfromtimestamp(t/1000)-rd.BOG).strftime('%d-%m %H:%M:%S')
def ts(d,mo,hh,mm,ss=0,y=2026): return rd.ts_bog(y,mo,d,hh,mm)+ss*1000
def ver(ciudad,t0,t1,codes=None,solar=False):
    """Ayuda para revisar a mano: imprime los eventos de los medidores de una ciudad entre t0 y t1."""
    for s in sorted(SYS.values(),key=lambda s:rd.num_casa(s['casa'])):
        if s['ciudad']!=ciudad: continue
        for r in (s['solar'] if solar else s['red']):
            L=[(t,v) for t,v in EV.get(r['id'],[]) if t0<=t<=t1 and (codes is None or v in codes)]
            if L: print('  ',s['casa'].ljust(11),' '.join(f'{h(t)[6:]} {v}' for t,v in L))
