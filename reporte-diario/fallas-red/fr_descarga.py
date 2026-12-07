"""Paso 2. Descarga (solo lectura) de las series de tensión y SOC de las casas del reporte diario, del 31-may (menos 12 h) a ahora, y las guarda en trabajo/cache/*.npz."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fr_rutas as rutas
import warnings; warnings.filterwarnings('ignore')
import fr_base as fb, numpy as np, pickle, time, json
rd=fb.rd
W0=rd.ts_bog(2026,5,31)-12*3600000
AHORA=int(time.time()*1000)
NOW=AHORA+600000
devs,SYS,EXC=fb.sistemas()
os.makedirs(rutas.CACHE,exist_ok=True)
KEYS={'red':'voltageA,voltageB,voltageC','solar':'voltageA','inv':'BattSOC,voltGridA,voltGridB,voltGridC'}
def tarea(a):
    rol,r=a
    ruta=os.path.join(rutas.CACHE,f"{r['id']}.npz")
    i,d=rd.serie(r['id'],KEYS[rol],W0,NOW)
    out={}
    for k,pts in d.items():
        pts=sorted(pts,key=lambda p:p['ts'])
        t=np.array([p['ts'] for p in pts],dtype=np.int64)
        v=np.array([(rd.num(p['value']) if rd.num(p['value']) is not None else np.nan) for p in pts],dtype=np.float32)
        out[k+'_t']=t; out[k+'_v']=v
    np.savez_compressed(ruta,**out)
    return r['id'],{k:len(v) for k,v in d.items()}
trabajos=[]
for s in SYS.values():
    for rol,lst in (('red',s['red']),('solar',s['solar']),('inv',s['inv'])):
        for r in lst: trabajos.append((rol,r))
t=time.time(); n=0
with fb.cf.ThreadPoolExecutor(8) as ex:
    for i,c in ex.map(tarea,trabajos):
        n+=1
        if n%20==0: print(n,'/',len(trabajos),round(time.time()-t),'s',flush=True)
# meta.json: la hora de la descarga (AHORA) es el corte de todo el cálculo; lo que haya pasado después no entra
json.dump(dict(W0=W0,AHORA=AHORA,n=len(trabajos)),open(os.path.join(rutas.CACHE,'meta.json'),'w'))
print('listo',len(trabajos),'dispositivos en',round(time.time()-t),'s; ahora =',rd.hbd(AHORA))
