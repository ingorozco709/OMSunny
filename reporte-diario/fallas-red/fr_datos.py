"""Paso 4. Cifras finales del informe «Fallas de red y respaldo» a la fecha: trabajo/datos.json."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fr_rutas as rutas
from fr_stats import *
import json
RS,W1=cargar('RS_now.pkl')
T_OLD=rd.ts_bog(2026,11,25,11,54)
out,ev=estadisticas(RS)
D={}
D['W1']=W1; D['W1_txt']=rd.hbd(W1)
D['casas']=out['casas']; D['eventos_corte']=out['eventos_corte']; D['cortes']=out['cortes']; D['fallos']=out['fallos']
# validación del tramo hasta el 25-nov 11:54 (con la Casa 230 incluida: 2 cortes más)
old=[e for e in ev if e['ini']<=T_OLD]
D['old']=dict(eventos=len(old),cortes=sum(len(e['m']) for e in old),fallos=sum(1 for e in old for R,c in e['m'] if c['veredicto'] in FALL))
new=[e for e in ev if e['ini']>T_OLD]
D['new']=dict(eventos=len(new),cortes=sum(len(e['m']) for e in new),fallos=sum(1 for e in new for R,c in e['m'] if c['veredicto'] in FALL))
# los 32 eventos degradados con corte del informe anterior deben estar
claves={(fo(e['ini']),e['ciudad']) for e in ev}
falt=[k for k,v in lab.items() if v!='S' and k not in claves]
D['faltan_old']=falt
# clasificación del informe anterior, congelada (el recuento por cortes no se puede regenerar desde los eventos)
D['deg']=dict(eventos=42,F=17,F_con=7,F_sin=10,NR=25,cortes=157,fallos=67,F_cortes=26,F_fallos=10,NR_cortes=131,NR_fallos=57)
D['sin_corte_total']=10
D['eventos_total']=D['eventos_corte']+10
D['g']=dict(eventos=D['eventos_corte']-32,cortes=D['cortes']-157,fallos=D['fallos']-67)
D['lt10']=out['lt10']; D['rep']=out['rep']; D['volver']=out['volver'][0]
D['deye']=out['volver_DEYE']; D['livoltek']=out['volver_LIVOLTEK']
D['oct3']=out.get('oct3')
# ráfaga de Barranquilla 27-28 nov y eventos grandes del tramo nuevo
bq=[e for e in new if e['ciudad']=='BARRANQUILLA' and rd.ts_bog(2026,11,27,0,0)<=e['ini']<rd.ts_bog(2026,11,29,0,0)]
D['bq_rafaga']=dict(eventos=len(bq),cortes=sum(len(e['m']) for e in bq),fallos=sum(1 for e in bq for R,c in e['m'] if c['veredicto'] in FALL),mediana_s=st.median([c['dur'] for e in bq for R,c in e['m']]))
g=[e for e in new if e['n']>=8 and e['dur'] and e['dur']>600]
D['grandes_nuevos']=[dict(ini=rd.hbd(e['ini']),ciudad=e['ciudad'],casas=e['n'],cortes=len(e['m']),fallos=sum(1 for R,c in e['m'] if c['veredicto'] in FALL),dur_min=round(e['dur']/60),fin=rd.hbd(e['fin']) if e['fin'] else None) for e in g]
D['abiertos']=[(R['sys']['casa'],rd.hbd(c['a'])) for R in RS for c in R['cortes'] if c['abierto']]
# señales de red degradada en el tramo nuevo (debe ser 0)
import bisect
sen=0
for R in RS:
    L=EVS(R); prs=[t for t,v in L if v=='pr']
    for t,v in L:
        if t<T_OLD-1800000: continue
        if v[:2] in ('uv','mv','nv','ov') and len(v)==3: sen+=1
        elif v in ('mn','rps'):
            j=bisect.bisect_right(prs,t)-1
            d=(t-prs[j])/1000 if j>=0 else None
            if d is None or not (8<=d<=13.5): sen+=1
D['senales_nuevas']=sen
json.dump(D,open(rutas.trabajo('datos.json'),'w'),ensure_ascii=False,indent=1)
print(json.dumps(D,ensure_ascii=False,indent=1))
