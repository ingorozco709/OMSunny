#!/usr/bin/env python3
"""Impacto de los mantenimientos ejecutados en el rendimiento de los sistemas, descontando el clima de cada zona.

Cierres de noviembre y de diciembre de 2026. Noviembre: datos hasta el 16-dic (valor por defecto de --fin), salida `datos/impacto_mantenimiento.json`, que lee `editar_cierre_noviembre.py`.
Diciembre: --fin 2026-12-27, salida `datos/impacto_mantenimiento_dic.json`, que lee `editar_cierre_diciembre.py` (mismas 53 casas del cierre de noviembre: --perimetro datos/consumo_diseno_v5.json).

Entradas (en la carpeta --datos; todas salen de Metrum, de NOAA o del Excel del plan, ninguna se guarda en el repositorio porque incluyen ubicaciones de clientes):
  gen_diaria.json  {casa: {ciudad, zona, kwp, marca, gen: {AAAA-MM-DD: kWh}, dem: {...}}}  generación por balance de medidores
                   (demanda del medidor solar − importada + exportada, cierres diarios 00:00 de Bogotá)
  soc_horas.json   {casa: [[ts_ms, SOC medio de la hora]]}  BattSOC del inversor, promedio horario
  goes/            goes_AAAA-MM-DD.json  irradiancia GOES-19 (producto ABI-L2-DSRF) en las coordenadas de cada casa, de `irradiancia_goes.py`
  --mtto           Excel «Plan MP 8 meses» (columnas Casa y Fecha de ejecución real)

Método (definido el 17-dic-2026):
  * Rendimiento diario = generación ÷ kWp. Rendimiento corregido por clima = rendimiento ÷ irradiación del día en la casa (kWh/m²), es decir un performance ratio.
  * Antes = desde el 4-nov hasta el día anterior a la ejecución del mantenimiento; después = desde el día siguiente hasta la fecha --fin (16-dic en noviembre, 27-dic en diciembre). El día de la visita no cuenta.
  * Con la batería llena (SOC medio por hora ≥ 99 % antes de las 15:00) la producción la limita el consumo y no el equipo: esos días no cuentan en la medida principal.
    Mínimo de 3 días por lado; las casas sin ese mínimo quedan fuera de la medida.
  * Cambio = PR después ÷ PR antes − 1, por casa. Por zona: mediana de las casas, intervalo del 95 % por bootstrap de casas (con 4 casas o más).
  * Control: casas de la misma ciudad sin mantenimiento, con las mismas fechas de ventana de cada casa intervenida (mediana).
  * Sensibilidad: 14 días antes y 14 después con todos los días (sin quitar los de batería llena).

Uso: python3 -I analisis_impacto_mantenimiento.py --datos /ruta/datos --mtto /ruta/mttos.xlsx [--fin AAAA-MM-DD] [--perimetro archivo.json] [--salida datos/impacto_mantenimiento.json]
"""
import argparse, collections, datetime as dt, json, os, random, re, statistics as st
import openpyxl

F0, F1 = dt.date(2026, 11, 4), dt.date(2026, 12, 16)      # primer y último día con irradiación y generación (F1 se cambia con --fin)
MIN_DIAS = 3
LLENO_SOC, LLENO_HASTA_H = 99, 14                         # SOC medio de la hora ≥ 99 % en una hora local entre las 06:00 y las 14:59


def cargar(datos, mtto_xlsx):
    g = json.load(open(os.path.join(datos, "gen_diaria.json"), encoding="utf8"))
    soc = json.load(open(os.path.join(datos, "soc_horas.json"), encoding="utf8"))
    ws = openpyxl.load_workbook(mtto_xlsx, data_only=True).worksheets[0]
    hdr = [c.value for c in ws[5]]
    mtto = {}
    for r in ws.iter_rows(min_row=6, values_only=True):
        f = dict(zip(hdr, r))
        if f.get("Casa") and f.get("Fecha de ejecución real"):
            mtto[f["Casa"]] = f["Fecha de ejecución real"].date()
    ghi = collections.defaultdict(dict)
    carpeta = os.path.join(datos, "goes")
    for nombre in sorted(os.listdir(carpeta)):
        m = re.match(r"goes_(\d{4}-\d{2}-\d{2})\.json$", nombre)
        if not m:
            continue
        esc = json.load(open(os.path.join(carpeta, nombre)))
        ok = [e for e in esc if "v" in e]
        if len(ok) < 78:                                   # de 84 escaneos posibles (10:00 a 23:59 UTC)
            continue
        for casa in g:
            v = [e["v"][casa][0] for e in ok if e["v"].get(casa, [None])[0] is not None]      # None = noche
            ghi[casa][m.group(1)] = sum(v) / 6 / 1000 * 84 / len(ok)                          # kWh/m²: un escaneo = 10 min
    lleno = collections.defaultdict(dict)
    for casa, pts in soc.items():
        por_dia = collections.defaultdict(list)
        for ts, v in pts:
            t = dt.datetime.fromtimestamp(ts / 1000, dt.timezone.utc).replace(tzinfo=None) - dt.timedelta(hours=5)
            por_dia[t.date().isoformat()].append((t.hour, v))
        for d, hv in por_dia.items():
            lleno[casa][d] = any(v >= LLENO_SOC and 6 <= h <= LLENO_HASTA_H for h, v in hv)
    return g, mtto, ghi, lleno


def main():
    global F1
    ap = argparse.ArgumentParser()
    ap.add_argument("--datos", required=True)
    ap.add_argument("--mtto", required=True)
    ap.add_argument("--salida", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "datos", "impacto_mantenimiento.json"))
    ap.add_argument("--fin", default=F1.isoformat(), help="último día de la ventana «después»")
    ap.add_argument("--perimetro", help="JSON con la clave «casas» (dict o lista): solo esas casas entran al análisis")
    a = ap.parse_args()
    F1 = dt.date.fromisoformat(a.fin)
    g, mtto, GHI, LLENO = cargar(a.datos, a.mtto)
    if a.perimetro:
        per = set(json.load(open(a.perimetro, encoding="utf8"))["casas"])
        g = {c: v for c, v in g.items() if c in per}
        mtto = {c: f for c, f in mtto.items() if c in g}
    random.seed(7)

    def serie(casa):
        out, d = [], F0
        while d <= F1:
            s = d.isoformat()
            y, h = g[casa]["gen"].get(s), GHI[casa].get(s)
            if y is not None and h:
                out.append((d, y / g[casa]["kwp"], h, LLENO[casa].get(s, False)))
            d += dt.timedelta(days=1)
        return out

    def calc(casa, E, libres=True, ant=None, des=None):
        S = serie(casa)
        a0 = F0 if ant is None else E - dt.timedelta(days=ant)
        b1 = F1 if des is None else min(E + dt.timedelta(days=des), F1)
        x = [t for t in S if a0 <= t[0] < E]
        y = [t for t in S if E < t[0] <= b1]
        if libres:
            x = [t for t in x if not t[3]]
            y = [t for t in y if not t[3]]
        if len(x) < MIN_DIAS or len(y) < MIN_DIAS:
            return None
        ya, yb = st.mean(t[1] for t in x), st.mean(t[1] for t in y)
        ha, hb = st.mean(t[2] for t in x), st.mean(t[2] for t in y)
        pa, pb = sum(t[1] for t in x) / sum(t[2] for t in x), sum(t[1] for t in y) / sum(t[2] for t in y)
        return dict(n_ant=len(x), n_des=len(y), y_ant=ya, y_des=yb, h_ant=ha, h_des=hb, pr_ant=pa, pr_des=pb,
                    d_yield=yb / ya - 1, d_ghi=hb / ha - 1, d_pr=pb / pa - 1)

    def boot(v, f=st.median, B=5000):
        o = sorted(f(random.choices(v, k=len(v))) for _ in range(B))
        return o[int(.025 * B)], o[int(.975 * B)]

    out = dict(metodo=__doc__.split("Método")[1].split("Uso:")[0].strip(), zonas={}, casas={}, ejecutadas=len(mtto))
    for ciudad in ("CALI", "TURBACO", "BARRANQUILLA", "CARTAGENA"):
        tratadas = [c for c in mtto if g[c]["ciudad"] == ciudad]
        if not tratadas:
            continue
        ok = {c: r for c in tratadas if (r := calc(c, mtto[c]))}
        controles = [x for x in g if x not in mtto and g[x]["ciudad"] == ciudad]
        ctrl_all = []
        for c in ok:
            cc = [r["d_pr"] for x in controles if (r := calc(x, mtto[c]))]
            ok[c]["ctrl"] = st.median(cc) if cc else None
            if cc:
                ctrl_all.append(ok[c]["ctrl"])
        pr = [r["d_pr"] * 100 for r in ok.values()]
        z = dict(ejecutadas=len(tratadas), con_datos=len(ok), sin_datos=sorted(set(tratadas) - set(ok)),
                 d_pr_med=st.median(pr), mejoran=sum(1 for v in pr if v > 0),
                 d_yield=st.median(r["d_yield"] for r in ok.values()) * 100, d_ghi=st.median(r["d_ghi"] for r in ok.values()) * 100,
                 y_ant=st.median(r["y_ant"] for r in ok.values()), y_des=st.median(r["y_des"] for r in ok.values()),
                 h_ant=st.median(r["h_ant"] for r in ok.values()), h_des=st.median(r["h_des"] for r in ok.values()),
                 n_ant=st.median(r["n_ant"] for r in ok.values()), n_des=st.median(r["n_des"] for r in ok.values()),
                 ctrl_n=len(controles), ctrl_med=(st.median(ctrl_all) * 100 if ctrl_all else None))
        if len(pr) >= 4:
            z["ic"] = list(boot(pr))
        s = [r["d_pr"] * 100 for c in tratadas if (r := calc(c, mtto[c], libres=False, ant=14, des=14))]
        z["sens_14_todos"] = dict(n=len(s), med=st.median(s) if s else None, mejoran=sum(1 for v in s if v > 0))
        s = [r["d_pr"] * 100 for c in tratadas if (r := calc(c, mtto[c], libres=False))]
        z["sens_todo_todos"] = dict(n=len(s), med=st.median(s) if s else None, mejoran=sum(1 for v in s if v > 0))
        # días de la ventana con la batería llena (producción limitada por el consumo), media por casa
        dias = [serie(c) for c in g if g[c]["ciudad"] == ciudad]
        z["dias_bateria_llena_pct"] = st.mean(sum(1 for t in S if t[3]) / len(S) * 100 for S in dias if S)
        out["zonas"][ciudad] = z
        for c, r in ok.items():
            out["casas"][c] = dict(r, ciudad=ciudad, fecha=mtto[c].isoformat(), marca=g[c]["marca"])
    allp = [r["d_pr"] * 100 for r in out["casas"].values()]
    out["total"] = dict(con_datos=len(allp), d_pr_med=st.median(allp), mejoran=sum(1 for v in allp if v > 0))
    os.makedirs(os.path.dirname(a.salida), exist_ok=True)
    json.dump(out, open(a.salida, "w", encoding="utf8"), ensure_ascii=False, indent=1)
    print("escrito", a.salida)
    for ciudad, z in out["zonas"].items():
        print(f"{ciudad:13} {z['con_datos']:2}/{z['ejecutadas']:2} casas  cambio {z['d_pr_med']:+5.1f} %  mejoran {z['mejoran']}  irradiación {z['d_ghi']:+5.1f} %  "
              f"control {z['ctrl_med'] if z['ctrl_med'] is None else round(z['ctrl_med'], 1)}  14 días {z['sens_14_todos']['med']:+5.1f} % ({z['sens_14_todos']['mejoran']}/{z['sens_14_todos']['n']})")


if __name__ == "__main__":
    main()
