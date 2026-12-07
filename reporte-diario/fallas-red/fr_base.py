"""Base común del informe «Fallas de red y respaldo»: sistemas del reporte diario (mismas exclusiones) y utilidades de lectura de Metrum."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fr_rutas as rutas
import json, pickle, time, datetime as dt, concurrent.futures as cf
import reporte_diario as rd

def sistemas():
    devs = rd.listar_dispositivos()
    with cf.ThreadPoolExecutor(8) as ex:
        attrs = {dv["id"]["id"]: a for dv, a in ex.map(rd.atributos, devs)}
    SYS = rd.construir_sistemas(devs, attrs)
    manual_ex, manual_in, fuera, ev_fuera = rd.cargar_exclusiones()
    rd.EVENTOS_FUERA[:] = ev_fuera
    rd.EVENTOS_DESCARTADOS.clear()
    EXC = []
    for k in sorted(SYS, key=lambda k: (rd.ordenar_ciudad(k[0]), rd.num_casa(k[1]))):
        m = rd.motivo_exclusion(SYS[k], {}, 0, 0, manual_ex, manual_in, fuera)
        if m:
            EXC.append((k, SYS[k]["casa"], m))
    for k, _, _ in EXC:
        del SYS[k]
    return devs, SYS, EXC
