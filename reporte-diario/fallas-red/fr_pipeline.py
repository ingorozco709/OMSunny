"""Cálculo de cortes y respaldo por casa (reglas del reporte diario), desde 31-may hasta W1, con la telemetría cruda en trabajo/cache/ y los eventos en trabajo/eventos.pkl."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fr_rutas as rutas
from fr_util import *
import numpy as np, json, time
rd.MIN_INTERRUPCION_S = 0      # todas las interrupciones, de cualquier duración (instrucción del usuario, 2-dic)
W0 = rd.ts_bog(2026,5,31)
RUTA = rutas.CACHE + os.sep

def npz(dev_id):
    z = np.load(RUTA + f'{dev_id}.npz')
    return {k[:-2]: (z[k[:-2]+'_t'], z[k[:-2]+'_v']) for k in z.files if k.endswith('_t')}

def lista(t, v, W1):
    m = t <= W1
    return [{'ts': int(a), 'value': float(b)} for a, b in zip(t[m], v[m]) if b == b]

def D_casa(s, W1, fusionar=True):
    """Datos de la casa en el formato del generador, recortados a W1. Con fusionar, las series de los inversores de la casa se unen (un inversor reemplazado deja su historia en el nuevo)."""
    D = {}
    for rol in ('red', 'solar', 'inv', 'pul'):
        for r in s[rol]:
            D[r['id']] = {}
    for r in s['red'] + s['solar']:
        D[r['id']]['event'] = [{'ts': t, 'value': v} for t, v in EV.get(r['id'], []) if t <= W1]
    for r in s['red']:
        Z = npz(r['id'])
        for k in ('voltageA',):
            if k in Z: D[r['id']][k] = lista(*Z[k], W1)
    for r in s['solar']:
        Z = npz(r['id'])
        if 'voltageA' in Z: D[r['id']]['voltageA'] = lista(*Z['voltageA'], W1)
    invs = s['inv']
    if fusionar and len(invs) > 1:
        # el activo (dato más reciente) conserva sus datos; las series de los otros se unen a las del activo
        Zs = {r['id']: npz(r['id']) for r in invs}
        ult = {i: max([Z[k][0][-1] for k in Z if len(Z[k][0])] or [0]) for i, Z in Zs.items()}
        act = max(ult, key=ult.get)
        for k in ('BattSOC', 'voltGridA', 'voltGridB', 'voltGridC'):
            pts = []
            for i, Z in Zs.items():
                if k in Z: pts += lista(*Z[k], W1)
            pts.sort(key=lambda p: p['ts'])
            D[act][k] = pts
        for i in Zs:
            if i != act:
                # el otro inversor queda sin series para que `elegir_activo` lo vea como menos reciente
                pass
    else:
        for r in invs:
            Z = npz(r['id'])
            for k in ('BattSOC', 'voltGridA', 'voltGridB', 'voltGridC'):
                if k in Z: D[r['id']][k] = lista(*Z[k], W1)
    return D

def correr(W1, excluir=(), fusionar=True, verbose=False):
    RS = []
    t0 = time.time()
    for k, s in sorted(SYS.items(), key=lambda kv: (rd.ordenar_ciudad(kv[1]['ciudad']), rd.num_casa(kv[1]['casa']))):
        if s['casa'] in excluir: continue
        D = D_casa(s, W1, fusionar)
        rd.EVENTOS_DESCARTADOS.clear()
        R = rd.analizar(s, D, W0, W1, [])
        R['soc'] = None
        RS.append(R)
        if verbose: print(s['casa'], len(R['cortes']), round(time.time()-t0), 's', flush=True)
    return RS

def quitar_estimados(RS):
    """Quita los cortes estimados (sin `po` del medidor de red) que no están en curso: el informe cuenta los cortes que el medidor registró y los que siguen abiertos."""
    for R in RS:
        R['cortes'] = [c for c in R['cortes'] if (not c.get('estimado')) or c['abierto']]
    return RS

def resumen(RS, titulo=''):
    ev = rd.eventos_de_red(RS)
    cortes = [(R, c) for R in RS for c in R['cortes']]
    fall = [c for R, c in cortes if c['veredicto'] in ('Sin respaldo', 'Retardo de transferencia', 'Caída durante el respaldo')]
    print(titulo, 'casas', len(RS), '| eventos', len(ev), '| cortes', len(cortes), '| fallos', len(fall), f'{100*len(fall)/max(1,len(cortes)):.1f} %')
    return ev, cortes, fall

if __name__ == '__main__':
    # Validación contra el informe del 25-nov (52 casas, sin la Casa 230): con los datos de hoy recortados a esa hora debe dar los totales de aquel informe
    T_OLD = rd.ts_bog(2026,11,25,11,54)
    RS = quitar_estimados(correr(T_OLD, excluir=('Casa 230',), verbose=False))
    ev, cortes, fall = resumen(RS, 'validación 25-nov 11:54 (52 casas; debe dar 430 eventos, 2305 cortes y 655 fallos)')
    import collections
    print(collections.Counter(c['veredicto'] for R, c in cortes))
    pickle.dump(dict(RS=RS), open(rutas.trabajo('RS_old.pkl'), 'wb'))
