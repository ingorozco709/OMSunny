"""Paso 1. Descarga (solo lectura) los eventos de los medidores de red y solares de las casas del reporte diario, del 31-may a ahora, y los guarda en trabajo/eventos.pkl."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fr_rutas as rutas
import fr_base as fb, pickle, time, collections, json
rd=fb.rd
W0=rd.ts_bog(2026,5,31)           # 31-may 00:00 Bogotá
NOW=int(time.time()*1000)
devs,SYS,EXC=fb.sistemas()
tareas=[]
for s in SYS.values():
    for r in s['red']+s['solar']:
        tareas.append((r['id'],'event',W0-12*3600000,NOW+600000))
t=time.time()
EV={}
with fb.cf.ThreadPoolExecutor(8) as ex:
    for i,d in ex.map(lambda x: rd.serie(*x), tareas):
        EV[i]=rd.S(d,'event')
print('eventos leídos',len(EV),'dispositivos en',round(time.time()-t),'s')
os.makedirs(rutas.TRABAJO,exist_ok=True)
pickle.dump(dict(EV=EV,W0=W0,NOW=NOW),open(rutas.trabajo('eventos.pkl'),'wb'))
# catálogo de códigos del medidor de red y del solar
for rol in ('red','solar'):
    C=collections.Counter()
    for s in SYS.values():
        for r in s[rol]:
            for ts,v in EV.get(r['id'],[]): C[v]+=1
    print(rol,sorted(C.items(),key=lambda x:-x[1]))
