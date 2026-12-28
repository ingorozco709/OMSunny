#!/usr/bin/env python3
"""Genera la presentación interactiva «Cierre operativo diciembre 2026» a partir de la de noviembre (plantilla) y de datos/cierre_diciembre.json.

Uso:  python3 -I editar_cierre_diciembre.py PLANTILLA_NOVIEMBRE.html SALIDA.html

No toca Metrum: las cifras salen de datos/cierre_diciembre.json (agregados y listas por casa y por corte, sin coordenadas ni credenciales), calculado con
lectura de Metrum de los cierres diarios del 1 al 27 dic y los bloques de SOC de 15 min; mismas fórmulas del cierre de noviembre, cuyas cifras publicadas
se reprodujeron antes de aplicarlas a diciembre. El impacto de los mantenimientos sale de datos/impacto_mantenimiento_dic.json
(analisis_impacto_mantenimiento.py --fin 2026-12-27 --perimetro datos/consumo_diseno_v5.json) y el consumo de diseño de las 58 casas, de datos/consumo_diseno_v5_58.json.
Cada reemplazo exige que su anclaje coincida las veces esperadas; si no, se detiene sin escribir la salida.
"""
import datetime as dt
import json
import re
import sys
from collections import Counter
from pathlib import Path

ENTRADA, SALIDA = sys.argv[1], sys.argv[2]
AQUI = Path(__file__).resolve().parent
html = open(ENTRADA, encoding="utf8").read()
DATA = json.loads((AQUI / "datos" / "cierre_diciembre.json").read_text(encoding="utf8"))
DIS = json.loads((AQUI / "datos" / "consumo_diseno_v5_58.json").read_text(encoding="utf8"))["casas"]

NBSP = "\u00a0"
MENOS = "\u2212"
NB = NBSP
PENDIENTES = []          # láminas que aún conservan el contenido de noviembre (el script lo avisa al final)

# ----------------------------------------------------------------------------------------------
# Utilidades
# ----------------------------------------------------------------------------------------------


def _flex(viejo):
    return "[ \u00a0\u202f]".join(re.escape(parte) for parte in viejo.split(" "))


def _unir_unidades(nuevo):
    return re.sub(r"(\d) (?=%|kWh|kWp|kW\b|h\b|min\b|s\b|pp\b|de 50|de 10)", "\\1" + NBSP, nuevo)


def una(texto, viejo, nuevo, veces=1, nombre=""):
    patron = _flex(viejo)
    n = len(re.findall(patron, texto))
    if n != veces:
        sys.exit(f"ANCLAJE «{nombre or viejo[:60]}»: se esperaba {veces} coincidencia(s) y hay {n}")
    nuevo = _unir_unidades(nuevo)
    return re.sub(patron, lambda m: nuevo, texto)


def re_una(texto, patron, nuevo, veces=1, nombre="", flags=re.S):
    n = len(re.findall(patron, texto, flags))
    if n != veces:
        sys.exit(f"PATRÓN «{nombre or patron[:60]}»: se esperaban {veces} coincidencia(s) y hay {n}")
    return re.sub(patron, lambda m: nuevo, texto, flags=flags)


def num(x, dec=0):
    """Número con formato es-CO: punto de miles y coma decimal."""
    return f"{abs(x):,.{dec}f}".replace(",", "§").replace(".", ",").replace("§", ".")


def con_signo(x, dec=0):
    return ("+" if round(x, dec) >= 0 else MENOS) + num(x, dec)


def esc_tip(t):
    return t.replace("<", "&lt;").replace(">", "&gt;")


def cnt(valor, dec, texto, sufijo=""):
    sufijo = sufijo.replace(" ", NBSP)
    return (f'<span class="cnt" data-to="{valor}" data-dec="{dec}" data-pre="" data-suf="{sufijo}" data-sg="0" '
            f'data-dur="1400" data-delay="250">{texto}</span>')


MALETA = ('<svg class="mal" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" '
          'stroke-linejoin="round" aria-label="posible ausencia"><rect x="2" y="7" width="20" height="14" rx="2.5"/>'
          '<path d="M8.5 7V4.5A1.5 1.5 0 0 1 10 3h4a1.5 1.5 0 0 1 1.5 1.5V7"/><path d="M2 13h20"/></svg>')

# ----------------------------------------------------------------------------------------------
# Datos del periodo
# ----------------------------------------------------------------------------------------------
PER = DATA["periodo"]
DIA_FIN = int(PER["fin"][-2:])
RANGO = f"1–{DIA_FIN} dic."                       # «1–27 dic.»
RANGO_L = f"1–{DIA_FIN} dic. 2026"
CASAS = DATA["dic58"]["casas"]                    # casa -> indicadores del periodo
AGG = DATA["dic58"]["agg"]
AGG53 = DATA["dic53"]["agg"]
NOV = DATA["nov53"]["agg"]
NUEVAS = DATA["nuevas"]
N_CASAS = len(CASAS)
assert N_CASAS == 58 and AGG["casas"] == 58, N_CASAS
KWP_TOTAL = num(sum(c["kwp"] for c in CASAS.values()), 1)

# ----------------------------------------------------------------------------------------------
# Partir el documento en láminas (cada una es <div class="pant" ...> ... </aside></div>)
# ----------------------------------------------------------------------------------------------
marca_pant = '<div class="pant"'
corte = [m.start() for m in re.finditer(re.escape(marca_pant), html)]
assert len(corte) == 23, f"se esperaban 23 láminas y hay {len(corte)}"
cabeza = html[: corte[0]]
pants = [html[a:b] for a, b in zip(corte, corte[1:] + [len(html)])]
_fin_ult = pants[-1].index("</aside></div>") + len("</aside></div>")
cola = pants[-1][_fin_ult:]                       # controles y script que siguen a la última lámina
pants[-1] = pants[-1][:_fin_ult]

# nombre de cada hoja en la plantilla de noviembre (índice 0 = portada)
IDX_B = (17, 18, 19)
IDX_C = (20, 21, 22)
IDX_CONSUMO = 15
IDX_ANEXO_A = 16

# ----------------------------------------------------------------------------------------------
# Anexo B: indicadores por casa (58 casas en tres hojas), ordenadas por % del patrón
# ----------------------------------------------------------------------------------------------
ORDEN_B = sorted(CASAS.values(), key=lambda r: -r["pct"])
REPARTO = (20, 19, 19)
assert sum(REPARTO) == N_CASAS


def fila_b(j, r):
    sombra = ' style="background:var(--warnbg)"' if r["pct"] < 90 else ""
    ausencia = MALETA if r["ausencia"] else ""
    hs = num(r["h_sin_tension"], 2) if r["h_sin_tension"] >= 0.005 else "–"
    return (f'<tr style="--i:{j}"><td>{r["casa"]}{ausencia}</td><td class="l">{r["conjunto"]}</td><td class="l">{r["marca_n"]}</td>'
            f'<td>{num(r["kwp"], 2)}</td><td>{r["dias"]}</td><td>{num(r["gen"])}</td><td{sombra}>{num(r["pct"], 1)}</td>'
            f'<td>{num(r["cons_dia"], 1)}</td><td>{num(r["cob"])}</td><td>{num(r["p_llena"])}</td><td>{num(r["p_piso"])}</td><td>{hs}</td></tr>')


FILA_RE = r'(?:<tr style="--i:\d+">.*?</tr>)+(?:<tr class="tot".*?</tr>)?'
inicio = 0
for n, (k, cuantas) in enumerate(zip(IDX_B, REPARTO), start=1):
    trozo = ORDEN_B[inicio:inicio + cuantas]
    inicio += cuantas
    filas = "".join(fila_b(j, r) for j, r in enumerate(trozo))
    if n == 3:
        dias_tot = sum(r["dias"] for r in CASAS.values())
        filas += (f'<tr class="tot" style="--i:{len(trozo)}"><td class="l">Portafolio</td><td class="l">{N_CASAS} casas</td><td class="l"></td>'
                  f'<td>{KWP_TOTAL}</td><td>{num(dias_tot)}</td><td>{num(AGG["gen"])}</td><td>{num(AGG["pct"], 1)}</td><td></td><td>{num(AGG["cob"])}</td><td></td>'
                  f'<td>{num(AGG["p_piso"])}</td><td>{num(AGG["respaldo"]["h_sin_tension"], 2)}</td></tr>')
    p = pants[k]
    p = re_una(p, FILA_RE, filas, nombre=f"anexo B filas {n}")
    p = una(p, "Indicadores de noviembre", "Indicadores de diciembre", nombre=f"anexo B título {n}")
    p = re_una(p, r'<span class="src">.*?</span>',
               f'<span class="src">Sombreado: generación bajo 90 % de la meta del mes. Maleta: posible ausencia. Días: cierres completos de diciembre ({RANGO}). '
               "Casas ordenadas por % del patrón, de mayor a menor. Las Casas 2 BAQ, 6, 37, 86 CR y 300 entraron al portafolio en diciembre.</span>", nombre=f"anexo B pie {n}")
    p = re_una(p, r"<aside hidden>.*?</aside>",
               "<aside hidden>Cobertura = generación ÷ consumo. Días llena: porcentaje de días con SOC de 99,5 % o más. Noches piso: porcentaje de noches con SOC de 21 % o menos "
               f"antes de las 06:00. Horas sin tensión: cortes de más de 2 min. Periodo: {RANGO_L} (último cierre diario disponible); las Casas 37 (desde el 6 dic) y 86 CR "
               "(desde el 3 dic) tienen menos días de datos. La Casa 86 CR no tiene los atributos del inversor en Metrum (marca sin dato).</aside>", nombre=f"anexo B notas {n}")
    pants[k] = p
assert inicio == N_CASAS

# ----------------------------------------------------------------------------------------------
# Anexo C: consumo frente al diseño (Casas V5), 58 casas en tres hojas, de mayor a menor desviación
# ----------------------------------------------------------------------------------------------
casas_c = []
for r in CASAS.values():
    real = r["dem"]                                      # kWh medidos en los días con datos
    dis = DIS[r["casa"]] * r["dias"] / 30                # diseño mensual (30 días) ajustado a los días con datos
    casas_c.append(dict(nombre=r["casa"], ausencia=r["ausencia"], conj=r["conjunto"], marca=r["marca_n"], kwp=r["kwp"], dias=r["dias"],
                        kwhdia=num(r["cons_dia"], 1), real=real, dis=dis, dev=real / dis - 1, ciudad={"CALI": "Cali", "TURBACO": "Turbaco", "BARRANQUILLA": "Barranquilla",
                                                                                                      "CARTAGENA": "Cartagena"}[r["ciudad"]]))
R_TOT = sum(c["real"] for c in casas_c)
D_TOT = sum(c["dis"] for c in casas_c)
DEV_TOT = (R_TOT / D_TOT - 1) * 100
SUP = sum(c["dev"] > 0 for c in casas_c)
SUP30 = sum(c["dev"] > 0.30 for c in casas_c)
ORDEN_C = sorted(casas_c, key=lambda c: -c["dev"])
ENCAB_C = ('<tr><th class="l">Casa</th><th class="l">Conjunto</th><th class="l">Marca</th><th>kWp</th><th>Días</th><th>kWh/día</th>'
           "<th>Consumo kWh</th><th>Diseño kWh</th><th>Desviación kWh</th><th>Desviación %</th></tr>")
mayor = ORDEN_C[0]
ASIDE_C = (f"Desviación = consumo medido ÷ consumo de diseño − 1. El diseño mensual de Casas V5 (columna «Consumo Mensual Diseño», meses de 30 días) se ajusta a los días con datos "
           f"de cada casa; el consumo medido es el promedio diario de {RANGO_L} por esos días. Las 5 casas que entraron en diciembre (2 BAQ, 6, 37, 86 CR y 300) también tienen diseño en Casas V5. "
           f"Total de las {N_CASAS} casas: {num(R_TOT)} kWh medidos frente a {num(D_TOT)} kWh de diseño ({con_signo(DEV_TOT, 1)} %); {SUP} casas superan el diseño y {SUP30} por más de +30 %. "
           f"La mayor desviación es la {mayor['nombre']} ({con_signo(mayor['dev'] * 100)} %). Las casas con maleta tienen posible ausencia, lo que baja su consumo.")
plantilla_c = pants[IDX_C[0]]
t_ini = plantilla_c.index("<table")
t_fin = plantilla_c.index("</table>") + len("</table>")
inicio = 0
for n, (k, cuantas) in enumerate(zip(IDX_C, REPARTO), start=1):
    trozo = ORDEN_C[inicio:inicio + cuantas]
    inicio += cuantas
    filas_html = ""
    for j, c in enumerate(trozo):
        sombra = ' style="background:var(--warnbg)"' if c["dev"] > 0.30 else ""
        celda = c["nombre"] + (MALETA if c["ausencia"] else "")
        filas_html += (f'<tr style="--i:{j}"><td>{celda}</td><td class="l">{c["conj"]}</td><td class="l">{c["marca"]}</td>'
                       f'<td>{num(c["kwp"], 2)}</td><td>{c["dias"]}</td><td>{c["kwhdia"]}</td><td>{num(c["real"])}</td><td>{num(c["dis"])}</td>'
                       f'<td>{con_signo(c["real"] - c["dis"])}</td><td{sombra}>{con_signo(c["dev"] * 100, 1)}</td></tr>')
    if n == 3:
        filas_html += (f'<tr class="tot" style="--i:{len(trozo)}"><td class="l">Portafolio</td><td class="l">{N_CASAS} casas</td><td class="l"></td>'
                       f'<td>{KWP_TOTAL}</td><td></td><td></td><td>{num(R_TOT)}</td><td>{num(D_TOT)}</td>'
                       f'<td>{con_signo(R_TOT - D_TOT)}</td><td>{con_signo(DEV_TOT, 1)}</td></tr>')
    t = pants[k]
    ti, tf = t.index("<table"), t.index("</table>") + len("</table>")
    t = t[:ti] + '<table class="t b an" style="--st:26ms">' + ENCAB_C + filas_html + "</table>" + t[tf:]
    t = una(t, "Consumo de noviembre", "Consumo de diciembre", nombre=f"anexo C título {n}")
    t = re_una(t, r'<span class="src">.*?</span>',
               f'<span class="src">Sombreado: más de +30 % sobre el diseño. Maleta: posible ausencia. Consumo = kWh/día medio de diciembre ({RANGO}) × días con datos; '
               "diseño = Casas V5, mensual × días con datos ÷ 30. Casas ordenadas por desviación, de mayor a menor.</span>", nombre=f"anexo C pie {n}")
    t = re_una(t, r"<aside hidden>.*?</aside>", f"<aside hidden>{ASIDE_C}</aside>", nombre=f"anexo C notas {n}")
    pants[k] = t
assert inicio == N_CASAS

# ----------------------------------------------------------------------------------------------
# Lámina 16: consumo frente al diseño
# ----------------------------------------------------------------------------------------------
c101 = next(c for c in casas_c if c["nombre"] == "Casa 101")
DEV_SIN101 = ((R_TOT - c101["real"]) / (D_TOT - c101["dis"]) - 1) * 100
BAJO = [c for c in casas_c if c["dev"] < 0]
V_MAX, V_MIN, Y_TOP, Y_BOT = 100, -60, 46.0, 536.0
ESC = (Y_BOT - Y_TOP) / (V_MAX - V_MIN)
Y0 = Y_TOP + V_MAX * ESC
X_INI, X_FIN, BW = 76.0, 1107.6, 14.0
ASC = sorted(casas_c, key=lambda c: c["dev"])
PASO = (X_FIN - X_INI - BW) / (len(ASC) - 1)
svg = ['<svg viewBox="0 0 1120 580" width="1120" height="580" xmlns="http://www.w3.org/2000/svg" >']
for v in range(V_MIN, V_MAX + 1, 20):
    y = Y0 - v * ESC
    trazo = 'stroke="var(--ink2)" stroke-width="2.5"' if v == 0 else 'stroke="var(--rule)" stroke-width="1.5"'
    etiqueta = "0" if v == 0 else (f"+{v}" if v > 0 else f"{MENOS}{abs(v)}")
    svg.append(f'<line x1="74.0" y1="{y:.1f}" x2="1110.0" y2="{y:.1f}" {trazo} />'
               f'<text x="62.0" y="{y + 8:.1f}" font-size="23" text-anchor="end" font-weight="400" fill="var(--mut)" >{etiqueta}</text>')
svg.append('<text x="62.0" y="20.0" font-size="22" text-anchor="end" font-weight="600" fill="var(--mut)" >%</text>')
recortadas = []
for i, c in enumerate(ASC):
    pct = c["dev"] * 100
    tope = max(V_MIN, min(V_MAX, pct))
    alto = abs(tope) * ESC
    y = Y0 - alto if tope >= 0 else Y0
    relleno = "var(--org)" if pct < 0 else ("var(--blue)" if pct > 30 else "var(--blue2)")
    tip = esc_tip(f"<b>{c['nombre']}</b><br>{con_signo(pct, 1)} % frente al diseño<br><i>{num(c['real'])} kWh medidos · {num(c['dis'])} de diseño</i>")
    svg.append(f'<rect x="{X_INI + i * PASO:.1f}" y="{y:.1f}" width="{BW}" height="{alto:.1f}" fill="{relleno}" rx="3" class="by hv" '
               f'style="--d:{0.15 + i * 0.022:.3f}s" data-tip="{tip}"/>')
    if pct > V_MAX:
        recortadas.append((i, c))
for k_, (i, c) in enumerate(recortadas):
    xr = X_INI + i * PASO
    svg.append(f'<path d="M{xr - 3:.1f} {Y_TOP + 12:.1f} L{xr + BW + 3:.1f} {Y_TOP + 4:.1f}" stroke="#fff" stroke-width="3.5" stroke-linecap="round" fill="none"/>')
    if k_ == len(recortadas) - 1:            # solo la barra más alta lleva el valor real; las demás están en la tabla de «Mayores alzas»
        svg.append(f'<text x="{xr + BW + 4:.1f}" y="{Y_TOP - 10:.1f}" font-size="22" text-anchor="end" font-weight="700" fill="var(--ink)" >{con_signo(c["dev"] * 100)} %</text>')
y30 = Y0 - 30 * ESC
svg.append(f'<line x1="662.0" y1="{y30:.1f}" x2="1110.0" y2="{y30:.1f}" stroke="var(--solar)" stroke-width="2" stroke-dasharray="8 7" />'
           f'<text x="670.0" y="{y30 - 8:.1f}" font-size="22" text-anchor="start" font-weight="700" fill="var(--solar)" >+30 %</text>')
TOP6 = sorted(casas_c, key=lambda c: -c["dev"])[:6]
svg.append('<rect x="94.0" y="46.0" width="560.0" height="235.0" fill="rgba(1,26,38,.88)" rx="12" stroke="rgba(157,249,255,.3)" stroke-width="1.5" class="fi" style="--d:0.900s"/>'
           '<rect x="108.0" y="56.0" width="20.0" height="20.0" fill="var(--blue)" rx="4" class="fi" style="--d:0.900s"/>'
           '<text x="138.0" y="74.0" font-size="24" text-anchor="start" font-weight="700" fill="var(--ink)" class="fi" style="--d:0.900s">Mayores alzas frente al diseño</text>')
for k, c in enumerate(TOP6):
    yy = 110 + 31 * k
    d = f"{0.9 + 0.1 + 0.08 * k:.3f}s"
    svg.append(f'<text x="108.0" y="{yy}.0" font-size="23" text-anchor="start" font-weight="600" fill="var(--ink)" class="fi" style="--d:{d}">{c["nombre"]}</text>'
               f'<text x="344.0" y="{yy}.0" font-size="23" text-anchor="end" font-weight="700" fill="var(--ink)" class="fi" style="--d:{d}">{con_signo(c["dev"] * 100, 1)} %</text>'
               f'<text x="364.0" y="{yy}.0" font-size="22" text-anchor="start" font-weight="400" fill="var(--mut)" class="fi" style="--d:{d}">{num(c["real"])} de {num(c["dis"])} kWh</text>')
baja = ASC[0]
svg.append(f'<text x="118.0" y="508.0" font-size="24" text-anchor="start" font-weight="700" fill="var(--orgd)" class="fi" style="--d:1.300s">'
           f'Mayor baja: {baja["nombre"]} {con_signo(baja["dev"] * 100, 1)} %</text>'
           '<text x="1110.0" y="570.0" font-size="21" text-anchor="end" font-weight="400" fill="var(--mut)" >'
           'Cada barra es una casa, de menor a mayor desviación. Brillantes: más de +30 %.</text></svg>')
grafico = '<div class="rev " data-d="360" style="left:0px;top:0px;width:1120px;height:580px;">' + "".join(svg) + "</div>"
VECES101 = f"{c101['real'] / c101['dis']:.1f}".replace(".", ",")
filas_ciudad = ""
for ciudad in ("Cali", "Turbaco", "Barranquilla", "Cartagena"):
    g = [c for c in casas_c if c["ciudad"] == ciudad]
    gr, gd = sum(c["real"] for c in g), sum(c["dis"] for c in g)
    filas_ciudad += f"<tr><td>{ciudad}</td><td>{len(g)}</td><td>{num(gd)}</td><td>{num(gr)}</td><td>{con_signo((gr / gd - 1) * 100, 1)} %</td></tr>"
derecha = ('<div class="rev " data-d="480" style="left:1150px;top:0px;width:578px;height:590px;">'
           f'<div class="lab" style="margin-bottom:6px">Frente al diseño, {RANGO}, en kWh</div>'
           '<table class="t"><tr><th>Ciudad</th><th>Casas</th><th>Diseño</th><th>Medido</th><th>Desv.</th></tr>' + filas_ciudad +
           f'<tr class="tot"><td>Total</td><td>{N_CASAS}</td><td>{num(D_TOT)}</td><td>{num(R_TOT)}</td><td>{con_signo(DEV_TOT, 1)} %</td></tr></table>'
           '<div class="note" style="margin-top:6px">Diseño de Casas V5, ajustado a los días con datos de cada casa.</div>'
           '<div class="card" style="margin-top:16px;padding:14px 18px;font-size:23px;line-height:1.3"><div class="lab" style="margin-bottom:6px">La Casa 101</div>'
           f'Consume {VECES101} veces su diseño ({num(c101["real"])} kWh frente a {num(c101["dis"])}). '
           f'Sin ella, el portafolio queda en <b>{con_signo(DEV_SIN101, 1)} %</b>.</div></div>')
p = pants[IDX_CONSUMO]
titulo = (f'<h1 class="rev" data-d="240">El consumo está <span class="res ">{num(DEV_TOT, 1)} % sobre el diseño'
          '<svg viewBox="0 0 250 16" preserveAspectRatio="none" aria-hidden="true"><path d="M3 10 C 38 3, 80 14, 126 7 S 205 12, 247 5"/></svg></span>'
          f': {SUP} de {N_CASAS} casas lo superan y {SUP30} por más de +30 %</h1>')
p = re_una(p, r'<h1 class="rev" data-d="240">.*?</h1>', titulo, nombre="lám. 16: título")
p = re_una(p, r'<div class="content">.*?(?=<div class="band rev")', '<div class="content">' + grafico + derecha + "</div>", nombre="lám. 16: contenido")
p = re_una(p, r'<div class="t">Las casas consumen más de lo que se diseñó.*?</div>',
           f'<div class="t">Las casas consumen más de lo que se diseñó: {con_signo(DEV_TOT, 1)} % en conjunto ({con_signo(DEV_SIN101, 1)} % sin la Casa 101). '
           f'Un consumo mayor al previsto va junto con las noches en el piso: en diciembre la batería llegó al piso en {num(AGG["p_piso"], 1)} % de ellas.</div>', nombre="lám. 16: banda")
_rec = [c_["nombre"] for _, c_ in recortadas]
RECORTE_TXT = (f"La barra de la {_rec[0]} está recortada en +100 % (real: {con_signo(c101['dev'] * 100)} %)." if len(_rec) == 1 else
               f"Las barras de las Casas {', '.join(n_.replace('Casa ', '') for n_ in _rec[:-1])} y {_rec[-1].replace('Casa ', '')} están recortadas en +100 % (reales en «Mayores alzas»).")
p = re_una(p, r'<span class="src">Consumo = demanda del medidor solar.*?</span>',
           '<span class="src">Consumo = demanda del medidor solar, cierres diarios: promedio diario × días con datos. Diseño = «Consumo Mensual Diseño» de Casas V5 '
           f'ajustado a los días con datos. {RANGO_L}. {RECORTE_TXT} Detalle por casa en el anexo C.</span>', nombre="lám. 16: pie")
p = re_una(p, r"<aside hidden>.*?</aside>",
           "<aside hidden>La lámina compara el consumo de diciembre con el consumo de diseño de Casas V5. "
           f"Total: {num(R_TOT)} kWh medidos frente a {num(D_TOT)} kWh de diseño ({con_signo(DEV_TOT, 1)} %); {SUP} de {N_CASAS} casas superan el diseño, {SUP30} por más de +30 % "
           f"y {len(BAJO)} quedan por debajo (la menor es la {baja['nombre']}, {con_signo(baja['dev'] * 100, 1)} %). "
           f"La Casa 101 ({con_signo(c101['dev'] * 100)} %) tiene una carga continua; sin ella el total sería {con_signo(DEV_SIN101, 1)} %. "
           "El diseño mensual se ajusta a los días con datos de cada casa.</aside>", nombre="lám. 16: notas")
pants[IDX_CONSUMO] = p

# ----------------------------------------------------------------------------------------------
# Piezas comunes
# ----------------------------------------------------------------------------------------------
UL = '<svg viewBox="0 0 250 16" preserveAspectRatio="none" aria-hidden="true"><path d="M3 10 C 38 3, 80 14, 126 7 S 205 12, 247 5"/></svg>'
RESP, VTI, BAT, GEN = DATA["resp"], DATA["vti"], DATA["bat"], DATA["gen"]


def pct1(x):
    return num(x, 1)


def h1(p, inicio, resaltado, fin, clase="res "):
    return re_una(p, r'<h1 class="rev" data-d="240">.*?</h1>',
                  f'<h1 class="rev" data-d="240">{inicio}<span class="{clase}">{resaltado}{UL}</span>{fin}</h1>', nombre="título")


def banda(p, texto):
    pat = r'(<div class="band rev"[^>]*><div class="c"><div class="lab">Qué significa</div>)<div class="t">.*?</div>'
    if len(re.findall(pat, p, re.S)) != 1:
        sys.exit("banda: anclaje no encontrado")
    return re.sub(pat, lambda m: m.group(1) + f'<div class="t">{_unir_unidades(texto)}</div>', p, count=1, flags=re.S)


def pie(p, texto):
    return re_una(p, r'<span class="src">.*?</span>', f'<span class="src">{_unir_unidades(texto)}</span>', nombre="pie")


def nota(p, texto):
    return re_una(p, r"<aside hidden>.*?</aside>", f"<aside hidden>{_unir_unidades(texto)}</aside>", nombre="notas")


def kick(p, texto):
    return re_una(p, r'<div class="kick rev" data-d="0">.*?</div>', f'<div class="kick rev" data-d="0">{texto}</div>', nombre="kick")


def contenido(p, html_nuevo):
    return re_una(p, r'<div class="content"[^>]*>.*?(?=<div class="band rev")', html_nuevo, nombre="contenido")


def tx(x, y, s, size=24, ancho="start", peso=400, color="var(--mut)", extra=""):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{ancho}" font-weight="{peso}" fill="{color}" {extra}>{s}</text>'


def ln(x1, y1, x2, y2, color="var(--rule)", w=1.5, extra=""):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{w}" {extra}/>'


def pp(a, b):
    """Diferencia en puntos porcentuales con signo."""
    return con_signo(a - b, 1)


# ----------------------------------------------------------------------------------------------
# 1. Portada
# ----------------------------------------------------------------------------------------------
n_conj = len({r["conjunto"] for r in CASAS.values()})
KWP_NUM = sum(r["kwp"] for r in CASAS.values())
p = pants[0]
p = re_una(p, r'Cierre operativo<br>de <span class="res">noviembre', 'Cierre operativo<br>de <span class="res">diciembre', nombre="portada: mes")
p = una(p, "Portafolio Sunny: 53 sistemas solares", f"Portafolio Sunny: {N_CASAS} sistemas solares", nombre="portada: sistemas")
p = re.sub(r'(data-to=")53(" data-dec="0"[^>]*>)53(</span>)', lambda m: f"{m.group(1)}{N_CASAS}{m.group(2)}{N_CASAS}{m.group(3)}", p, count=1)
p = re.sub(r'(data-to=")285\.665(" data-dec="1"[^>]*>)285,7(</span>)', lambda m: f"{m.group(1)}{KWP_NUM:.3f}{m.group(2)}{KWP_TOTAL}{m.group(3)}", p, count=1)
p = re.sub(r'(data-to=")10(" data-dec="0"[^>]*>)10(</span></b><span>conjuntos)', lambda m: f"{m.group(1)}{n_conj}{m.group(2)}{n_conj}{m.group(3)}", p, count=1)
p = una(p, "<b>1–30 nov.</b>", f"<b>{RANGO}</b>", nombre="portada: periodo")
p = re_una(p, r"<aside hidden>.*?</aside>",
           f"<aside hidden>Presentar el alcance: {N_CASAS} sistemas en operación (53 de noviembre más las Casas 2 BAQ, 6, 37, 86 CR y 300, que entraron al registro en diciembre), "
           f"con los cierres diarios del {RANGO_L} (último cierre disponible al preparar la presentación: 28 dic 00:00 de Bogotá). Todo sale de telemetría cruda de Metrum; "
           "no se usaron tablas ya calculadas por otra aplicación. Capítulo del VTI: láminas 6 a 12.</aside>", nombre="portada: notas")
pants[0] = p

# ----------------------------------------------------------------------------------------------
# 2. Resumen ejecutivo
# ----------------------------------------------------------------------------------------------
p = pants[1]
ICONO = {}
for k in ("ok", "warn", "bad", "na"):
    m = re.search(rf'<span class="chip {k}">(<svg.*?</svg>)<span>', p, re.S)
    ICONO[k] = m.group(1)


def chip(k, texto):
    return f'<span class="chip {k}">{ICONO[k]}<span>{texto}</span></span>'


def tarjeta(x, y, d, lab, sub, cifra, color, w, marca, chip_html, l1, l2):
    u = f'<u style="left:{marca}%"></u>' if marca is not None else ""
    return (f'<div class="rev card kp" data-d="{d}" style="left:{x}px;top:{y}px;width:300px;height:292px;padding:16px 20px"><div class="lab">{lab}</div>'
            f'<div class="note" style="font-size:20px;margin:3px 0 0">{sub}</div>\n{cifra}\n'
            f'<div class="pb" style="--c:{color}"><i style="--w:{w:.3f}"></i>{u}</div><div style="margin:0 0 6px">{chip_html}</div>\n'
            f'<div style="font-size:21px;line-height:1.22;color:var(--tx2)">{l1}</div>\n<div style="font-size:20px;line-height:1.22;color:var(--tx3)">{l2}</div></div>')


def cifra(valor, dec, texto, unidad="", fs=76, extra=""):
    u = f'<span style="font-size:{32 if fs == 76 else 24}px;margin-left:6px;color:var(--tx2);font-weight:600">{unidad}</span>' if unidad else ""
    return f'<div class="num" style="font-size:{fs}px;margin-top:2px{extra}">{cnt(valor, dec, texto)}{u}</div>'


RB, RN = AGG["respaldo"], NOV["respaldo"]
g_pct = AGG["pct"]
yl = AGG["yield_"]
cards = []
cards.append(tarjeta(0, 0, 360, "Respaldo", "Horas sin red sostenidas", cifra(RB["indice"], 1, num(RB["indice"], 1), "%"), "var(--x)", RB["indice"] / 100, 90.0,
                     chip("bad", "Bajo la meta"), "Meta: 90 % o más", f"Nov {num(RN['indice'], 1)} % · {pp(RB['indice'], RN['indice'])} pp"))
cards.append(tarjeta(314, 0, 480, "Generación", "Energía generada en el mes",
                     cifra(round(AGG["gen"]), 0, num(AGG["gen"]), "kWh", 62, ";height:76px;padding-top:14px;box-sizing:border-box"), "var(--x)", g_pct / 120, 100 / 120 * 100,
                     chip("bad", "Bajo la alerta"), f'<b style="font-size:27px;color:var(--tx)">{num(g_pct, 1)} %</b> de la meta', f"Meta {num(AGG['meta'])} · Nov {num(NOV['pct'], 1)} %"))
cards.append(tarjeta(628, 0, 540, "Yield", "kWh/kWp·año, proyectado", cifra(round(yl), 0, num(yl)), "var(--x)", g_pct / 120, 100 / 120 * 100,
                     chip("bad", "Bajo la alerta"), f"Patrón del mes: {num(AGG['patron_mes'])}", f"{num(g_pct, 1)} % del patrón · alerta 90 %"))
cards.append(tarjeta(942, 0, 600, "Cobertura solar", "Generación ÷ consumo", cifra(AGG["cob"], 1, num(AGG["cob"], 1), "%"), "var(--x)", AGG["cob"] / 100, 90.0,
                     chip("bad", "Bajo la meta"), "Meta: 90 % o más", f"Nov {num(NOV['cob'], 1)} % · {pp(AGG['cob'], NOV['cob'])} pp"))
exp_dia = AGG["exp_dia"]
cards.append(tarjeta(0, 308, 720, "Exportación", "A la red del operador", cifra(AGG["exp"], 1, num(AGG["exp"], 1), "kWh"), "var(--solar)", min(AGG["exp"] / (2 * AGG["dias"]), 1), 50.0,
                     chip("warn", "Sobre la meta"), f"Meta 1 kWh/día · real {num(exp_dia, 2)}", f"Nov {num(NOV['exp'], 1)} kWh · {num(NOV['exp_dia'], 2)} kWh/día"))
dp = AGG["p_piso"] - NOV["p_piso"]
cards.append(tarjeta(314, 308, 840, "Noches al piso", "Batería en 21 % o menos", cifra(AGG["p_piso"], 1, num(AGG["p_piso"], 1), "%"), "var(--x)", AGG["p_piso"] / 100, None,
                     chip("na", "Sin meta"), "Meta por definir", f"Nov {num(NOV['p_piso'], 1)} % · {con_signo(dp, 1)} pp ({'mejor' if dp < 0 else 'peor'})"))
cards.append(tarjeta(628, 308, 960, "VTI instalados", "Casas con VTI al 16 dic", cifra(41, 0, "41", "de 50"), "var(--bess)", 0.82, 100.0,
                     chip("warn", "Faltan 9"), "Meta: 50 VTI instalados", "40 en las 53 + Casa 300 (dic)"))
cards.append(tarjeta(942, 308, 1080, "Mantenimientos", "Ejecutados en diciembre", cifra(10, 0, "10", "de 10"), "var(--com)", 1.0, None,
                     chip("ok", "Cumple"), "8 de dic. y 2 de nov.", "37 en total · corte 17 dic"))
# lo que dicen los datos
top = RESP["top"]
n_res = sum(1 for t in top if t["conj"] == "Reservas de Pance" and t["h"] > 0.5)
sh_res = 100 * RESP["h_sin_tension_conjunto"]["Reservas de Pance"] / RESP["h_total_sin_tension"]
gc = GEN["dic58"]["cat"]
brecha_bruta = gc["llena"][1] + gc["ausencia"][1] + gc["otras"][1]
vcu = VTI["cuadros"]
cv_ = [x for x in vcu if x["con"]]
sv_ = [x for x in vcu if not x["con"]]
P_CON = 100 * sum(x["ok"] for x in cv_) / len(cv_)
P_SIN = 100 * sum(x["ok"] for x in sv_) / len(sv_)
cali = VTI["cali"]
dic_ev = {e["dia"]: e for e in cali}
perd4 = [c for c in dic_ev[4]["cortes"] if not c["ok"]]
bajo20_4 = [c for c in perd4 if c["soc0"] is not None and c["soc0"] <= 20]
panel = ('<div class="rev " data-d="1200" style="left:1276px;top:0px;width:452px;height:600px;"><div class="lab" style="margin-bottom:14px">Lo que dicen los datos</div>'
         '<div style="font-size:21px;line-height:1.26;color:var(--tx2)">\n'
         f'<div class="cn"><b class="n">1</b><div><b>Respaldo.</b> {num(RB["indice"], 1)} %, bajo la meta: dos cortes largos en Cali (4 y 26 dic) dejaron {num(RB["h_sin_tension"], 1)} h sin tensión; '
         f'{n_res} casas de Reservas de Pance, el {num(sh_res)} %. Sin esos cortes, {num(RESP["indice_sin_cali"]["indice"], 1)} %.</div></div>\n'
         f'<div class="cn"><b class="n">2</b><div><b>VTI.</b> En los mismos cortes, la casa conserva la tensión en {num(P_CON)} % de los casos con VTI y en {num(P_SIN)} % sin él (láminas 6 a 12), '
         f'pero no crea reserva: {len(bajo20_4)} de las {len(perd4)} casas que perdieron la tensión el 4 dic tenían la batería en 20 % o menos.</div></div>\n'
         f'<div class="cn"><b class="n">3</b><div><b>Generación.</b> {num(g_pct, 1)} % de la meta ({num(NOV["pct"], 1)} % en noviembre): {num(100 * gc["llena"][1] / brecha_bruta)} % de lo que falta '
         f'está en casas con la batería llena y {num(100 * gc["ausencia"][1] / brecha_bruta)} % en casas con posible ausencia.</div></div>\n'
         f'<div class="cn"><b class="n">4</b><div><b>Batería y cobertura.</b> Consumo {num(DEV_TOT, 1)} % sobre el diseño; la batería llega al piso en {num(AGG["p_piso"])} % de las noches; '
         f'cobertura {num(AGG["cob"], 1)} % (meta 90 %).</div></div></div></div>')
tit = (f'<h1 class="rev" data-d="240">Diciembre: <span class="res ">el respaldo cae a {num(RB["indice"], 1)} %{UL}</span> por dos cortes largos en Cali, la generación llega al {num(g_pct, 1)} % del patrón '
       f'y la cobertura solar baja a {num(AGG["cob"], 1)} %</h1>')
p = re_una(p, r'<h1 class="rev" data-d="240">.*?</h1>', tit, nombre="resumen: título")
p = re.sub(r'<div class="content">.*?(?=<div class="band rev")', lambda m: '<div class="content">' + "".join(cards) + panel + "</div>", p, count=1, flags=re.S)
p = banda(p, "El respaldo falló por falta de energía, no por la transferencia: con las baterías en el piso al amanecer, un corte de tres horas las agotó aun con el VTI instalado. "
             "La batería llena al mediodía y vacía de noche limita a la vez el respaldo, la generación recortada y la cobertura.")
p = pie(p, f"Telemetría de Metrum (solo lectura), cierres diarios de las 00:00 de Bogotá, {RANGO_L}; {N_CASAS} sistemas (las 53 de noviembre más las Casas 2 BAQ, 6, 37, 86 CR y 300). "
           "VTI: 40 casas del cierre más la Casa 300, al 16 dic. Mantenimientos: Plan MP, corte 17 dic.")
p = nota(p, f"Ocho indicadores con su meta y su valor de noviembre. Diciembre está incompleto: datos del 1 al {DIA_FIN} de diciembre (cierres diarios; el último, el del 28 dic 00:00). "
            f"Perímetro de {N_CASAS} casas; con las 53 del cierre de noviembre: respaldo {num(AGG53['respaldo']['indice'], 1)} %, generación {num(AGG53['pct'], 1)} % de la meta, "
            f"cobertura {num(AGG53['cob'], 1)} %, noches al piso {num(AGG53['p_piso'], 1)} %. Generación: {num(AGG['gen'])} kWh frente a una meta de {num(AGG['meta'])} kWh; "
            f"yield (indicador propio): {num(yl)} kWh/kWp·año frente a un patrón del mes de {num(AGG['patron_mes'])} (Σ generación ÷ Σ kWp·días × 365). "
            f"Exportación: {num(AGG['exp'], 1)} kWh en {AGG['dias']} días ({num(exp_dia, 2)} kWh/día) frente a la meta de 1 kWh/día. "
            "Respaldo: cortes de más de 2 min, por horas; julio a octubre con las cifras del cierre y noviembre y diciembre recalculados con el mismo criterio. "
            "VTI: 41 instalados frente a la meta de 50, según el último listado (16 dic): 40 en las 53 casas del cierre más la Casa 300; no se tiene el estado de las Casas 2 BAQ, 6, 37 y 86 CR. "
            "Mantenimientos: 10 ejecutados en diciembre (8 programados del mes y 2 reprogramados de noviembre) y 37 acumulados, según el Plan MP con corte 17 dic; las demás filas del plan están programadas para 2027. "
            "Los estados usan color más ícono y texto. La barra muestra el valor y la marca blanca la meta. Generación: meta 100 % del patrón del mes, alerta al 90 %. Cobertura y respaldo: metas del equipo (90 %).")
pants[1] = p

# ----------------------------------------------------------------------------------------------
# 3. Respaldo: serie mensual, marcas y comparación con noviembre
# ----------------------------------------------------------------------------------------------
def svgs_contenido(p):
    """Posiciones (ini, fin) de los <svg> del cuerpo de la lámina (después de <div class="content">)."""
    base = p.index('class="content"')
    return [(base + m.start(), base + m.end()) for m in re.finditer(r"<svg.*?</svg>", p[base:], re.S)]


def cambia_svg(p, k, nuevo):
    a, b = svgs_contenido(p)[k]
    return p[:a] + nuevo + p[b:]


RD, RN2 = RESP["dic"], RESP["nov"]
EV = RESP["eventos_largos"]
ev4 = next(e for e in EV if e["dia"] == 4 and e["casas"] >= 10)
ev26 = next(e for e in EV if e["dia"] == 26 and e["casas"] >= 10 and e["dur_max"] > 3000)
ev26b = next(e for e in EV if e["dia"] == 26 and e["casas"] >= 10 and e["dur_max"] < 3000)
H_RED_CALI = ev4["h_red"] + ev26["h_red"] + ev26b["h_red"]
H_SIN_CALI = ev4["h_sin"] + ev26["h_sin"] + ev26b["h_sin"]
PCT_RED_CALI = 100 * H_RED_CALI / RD["h_red"]
PCT_SIN_CALI = 100 * H_SIN_CALI / RD["h_sin_tension"]


def hms(seg):
    """Duración en texto corto: «3 h 18 min», «46 min», «2 min 02 s»."""
    seg = int(round(seg))
    if seg >= 3600:
        mm = round(seg / 60)
        return f"{mm // 60} h {mm % 60:02d} min" if mm % 60 else f"{mm // 60} h"
    if seg >= 120:
        return f"{round(seg / 60)} min"
    return f"{seg} s"


SERIE = RESP["serie"]
IDX_SIN_CALI = RESP["indice_sin_cali"]["indice"]
X3 = [140 + 150 * i for i in range(len(SERIE))]


def Y3(v):
    return 64 + (100 - v) * 7.2


def svg_serie():
    o = ['<svg viewBox="0 0 980 520" width="980" height="520" xmlns="http://www.w3.org/2000/svg" >']
    o.append(f'<rect x="80.0" y="{Y3(90):.1f}" width="870.0" height="{424 - Y3(90):.1f}" fill="rgba(255,157,138,.07)" rx="0" />')
    for v in (50, 60, 70, 80, 90, 100):
        o.append(ln(80, Y3(v), 950, Y3(v)))
        o.append(tx(66, Y3(v) + 8, str(v), 24, "end"))
    o.append(ln(80, Y3(90), 950, Y3(90), "var(--solar)", 3, 'stroke-dasharray="10 8"'))
    o.append(tx(90, Y3(90) - 12, "Meta 90 %", 24, "start", 700, "var(--solar)"))
    o.append(tx(88, 410, "bajo la meta", 22, "start", 600, "var(--bad)"))
    o.append('<defs><linearGradient id="gi" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#59F2FF" stop-opacity=".30"/><stop offset="1" stop-color="#59F2FF" stop-opacity="0"/></linearGradient></defs>')
    pts = [(x, Y3(v)) for x, (_, v) in zip(X3, SERIE)]
    linea = " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    o.append(f'<path d="M{linea} L{pts[-1][0]:.1f},424 L{pts[0][0]:.1f},424 Z" stroke="none" stroke-width="0" fill="url(#gi)" stroke-linejoin="round" stroke-linecap="round" class="fi" style="--d:0.900s"/>')
    o.append(f'<path d="M{linea}" stroke="var(--blue)" stroke-width="5" fill="none" stroke-linejoin="round" stroke-linecap="round" class="dr" style="--d:0.200s" pathLength="1"/>')
    SUB = {"Jul": ["fallas de equipo"], "Ago": ["baterías agotadas", "en cortes largos"], "Dic": ["dos cortes largos", "en Cali"]}
    DEBAJO = {"Jul", "Ago", "Oct", "Dic"}
    # Proyección: diciembre sin los dos eventos de Cali (4 dic 05:14 y 26 dic 07:47-10:01), donde las baterías ya estaban en el piso
    xp, yp, vp = X3[-1], Y3(IDX_SIN_CALI), IDX_SIN_CALI
    tip_p = (f"<b>Dic (1–{DIA_FIN}) sin los 2 eventos de Cali</b> · {num(vp, 1)} %<br>Proyección: el índice del mes si se excluyen los cortes largos de Cali del 4 dic (05:14) y del 26 dic (07:47 y 10:01), "
             f"con las baterías en el piso<br>{con_signo(vp - SERIE[-1][1], 1)} pp frente al índice real ({num(SERIE[-1][1], 1)} %)")
    o.append(ln(xp, pts[-1][1] - 15, xp, yp + 16, "var(--blue)", 2.5, 'stroke-dasharray="3 7" stroke-linecap="round" opacity=".7"'))
    o.append(f'<path d="M{pts[-2][0]:.1f},{pts[-2][1]:.1f} L{xp:.1f},{yp:.1f}" stroke="var(--blue)" stroke-width="4" fill="none" stroke-dasharray="9 8" stroke-linecap="round" class="fi" style="--d:1.500s"/>')
    o.append(f'<circle cx="{xp:.1f}" cy="{yp:.1f}" r="13" fill="var(--paper)" stroke="var(--blue)" stroke-width="4.5" class="pp hv" style="--d:1.700s" data-tip="{esc_tip(tip_p)}"/>')
    o.append(f'<text x="950" y="{yp - 24:.1f}" font-size="25" text-anchor="end" font-weight="700" fill="var(--blue)" class="fi" style="--d:1.900s">{num(vp, 1)}{NB}% sin los 2 eventos de Cali</text>')
    for i, ((mes, v), (x, y)) in enumerate(zip(SERIE, pts)):
        ult = i == len(SERIE) - 1
        dif = v - 90
        tip = f"<b>{mes}</b> · {num(v, 1)} %<br>{con_signo(dif, 1)} pp frente a la meta de 90 %<br>" + (f"<i>{' '.join(SUB[mes])}</i>" if mes in SUB else "")
        if ult:
            tip = f"<b>Dic (1–{DIA_FIN})</b> · {num(v, 1)} %<br>{con_signo(dif, 1)} pp frente a la meta de 90 %<br><i>dos cortes largos en Cali, con la batería en el piso</i>"
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{15 if ult else 11}" fill="{"var(--org)" if ult else "var(--ink)"}" stroke="var(--paper)" stroke-width="3" class="pp hv" '
                 f'style="--d:{0.35 + 0.28 * i:.3f}s" data-tip="{esc_tip(tip)}"/>')
        ly = y + 46 if mes in DEBAJO else y - 28
        o.append(f'<text x="{x:.1f}" y="{ly:.1f}" font-size="{30 if ult else 26}" text-anchor="middle" font-weight="700" fill="var(--ink)" class="fi" style="--d:{0.6 + 0.28 * i:.3f}s">{num(v, 1)}{NB}%</text>')
        o.append(tx(x, 462, mes, 26, "middle", 700 if ult else 600, "var(--ink)" if ult else "var(--ink2)"))
        for j, s in enumerate(SUB.get(mes, [])):
            o.append(tx(x, 486 + 24 * j, s, 20, "middle"))
    o.append("</svg>")
    return "".join(o)


def fila_marca(nombre, casas, cortes, h_red, h_sin, idx, tot=False):
    cl = ' class="tot"' if tot else ""
    return (f"<tr{cl}><td>{nombre}</td><td>{casas}</td><td>{cortes}</td><td>{num(h_red, 1)}</td><td>{num(h_sin, 2)}</td>"
            f"<td>{num(idx, 1) + NB + '%' if idx is not None else '—'}</td></tr>")


MD = RESP["marcas"]
filas_m = []
suma = dict(casas=0, n=0, h_red=0.0, h_sin=0.0)
for k, nombre in (("DEYE", "Deye"), ("LIVOLTEK", "Livoltek"), ("HUAWEI", "Huawei")):
    m = MD[k]
    filas_m.append(fila_marca(nombre, m["casas"], m["n"], m["h_red"], m["h_sin_tension"], m["indice"]))
    suma["casas"] += m["casas"]; suma["n"] += m["n"]; suma["h_red"] += m["h_red"]; suma["h_sin"] += m["h_sin_tension"]
filas_m.append(fila_marca("Portafolio", N_CASAS, RD["n"], RD["h_red"], RD["h_sin_tension"], RD["indice"], True))
tabla_marca = ('<table class="t" style="font-size:23px"><tr><th>Marca</th><th>Casas</th><th>Cortes</th><th>H sin red</th><th>H sin tensión</th><th>Índice</th></tr>' + "".join(filas_m) + "</table>\n"
               f'<div class="note" style="margin-top:8px">Cortes de más de 2 min. La Casa 86 CR no tiene marca en Metrum y solo suma al portafolio. Sin los cortes largos de Cali (4 y 26 dic): {num(RESP["indice_sin_cali"]["indice"], 1)} %.</div>')
tabla_nov = ('<div class="lab" style="margin:0 0 6px">Frente a noviembre (recalculado con datos actuales)</div>\n<table class="t" style="font-size:23px"><tr><th></th><th>Nov</th><th>Dic</th></tr>\n'
             f'<tr><td>Cortes de más de 2 min</td><td>{RN2["n"]}</td><td>{RD["n"]}</td></tr>\n'
             f'<tr><td>Horas sin red</td><td>{num(RN2["h_red"])}</td><td>{num(RD["h_red"])}</td></tr>\n'
             f'<tr><td>Cortes largos con falla del respaldo</td><td>{num(RN2["pct_falla"], 1)}{NB}%</td><td>{num(RD["pct_falla"], 1)}{NB}%</td></tr>\n'
             f'<tr><td>Horas sin tensión</td><td>{num(RN2["h_sin_tension"], 1)}</td><td>{num(RD["h_sin_tension"], 1)}</td></tr>\n'
             f'<tr><td>Casas con más de 3 min sin tensión</td><td>{RN2["casas_3min"]}</td><td>{RD["casas_3min"]}</td></tr></table>')

p = pants[2]
p = h1(p, "El respaldo ", "incumple la meta por primera vez desde agosto", f": la batería sostuvo el {num(RD['indice'], 1)} % de las horas sin red")
p = cambia_svg(p, 0, svg_serie())
a = p.index('<div class="rev " data-d="480"'); b = p.index('<div class="rev " data-d="600"')
p = p[:a] + '<div class="rev " data-d="480" style="left:1010px;top:0px;width:718px;height:290px;">' + tabla_marca + "</div>" + p[b:]
a = p.index('<div class="rev " data-d="600"'); b = p.index('<div class="band rev"')
p = p[:a] + '<div class="rev " data-d="600" style="left:1010px;top:306px;width:718px;height:290px;">' + tabla_nov + "</div></div>" + p[b:]
p = banda(p, f"La caída no es de transferencia: dos cortes largos en Cali (4 dic, {hms(ev4['dur_max'])}, y 26 dic, {hms(ev26['dur_max'])}) encontraron la batería de 22 casas en el piso. "
             f"Esos cortes, con el de las 10:01 del 26 dic, concentran el {num(PCT_RED_CALI)} % de las horas sin red y el {num(PCT_SIN_CALI)} % de las horas sin tensión. "
             f"Sin esos dos eventos el índice de diciembre sería {num(IDX_SIN_CALI, 1)} %, sobre la meta (punto vacío de la gráfica).")
p = pie(p, f"Jul–oct: cifras del cierre mensual. Nov y dic: recalculados con el mismo criterio (dic 1–{DIA_FIN}, {N_CASAS} casas; con las 53 del cierre de noviembre el índice de diciembre es {num(RESP['dic53']['indice'], 1)} %). "
           "Índice = horas sin red sostenidas por la batería ÷ horas sin red, cortes de más de 2 min.")
p = nota(p, f"Índice = horas sin red en que la batería sostuvo la casa ÷ horas sin red totales, solo cortes de más de 2 min. Meta 90 %. Diciembre incompleto (1 a {DIA_FIN}). "
            f"Livoltek ({MD['LIVOLTEK']['casas']} casas) tiene el índice más bajo ({num(MD['LIVOLTEK']['indice'], 1)} %) porque sus casas de Reservas de Pance estaban en el piso el 4 y el 26 dic; "
            f"Deye {num(MD['DEYE']['indice'], 1)} %. Huawei (Casas 2 BAQ y 6) tuvo dos cortes cortos. Pasa el cursor sobre cada punto para ver el detalle. El punto vacío de diciembre es una proyección: el índice del mes si se excluyen los dos eventos de Cali (4 dic 05:14 y 26 dic 07:47-10:01), donde las baterías de las 22 casas ya estaban en el piso: "
            f"{num(IDX_SIN_CALI, 1)} %, frente al {num(SERIE[-1][1], 1)} % real. La evolución completa y el efecto de los VTI están en la lámina 6.")
pants[2] = p

# ----------------------------------------------------------------------------------------------
# 4. Cortes de red: mapa conjunto × día y duración
# ----------------------------------------------------------------------------------------------
MAPA = RESP["mapa"]
DIAS_MES = len(MAPA[0]["dias"])
TOP3 = sorted(RESP["dias_top"][:3], key=lambda t: t[0])           # [(día, cortes)] ordenado por día
N_CORTES, N_EVENTOS = RESP["n_cortes"], RESP["n_eventos"]
RES_PANCE = next(m for m in MAPA if m["conj"] == "Reservas de Pance")
PCT_RES = 100 * RES_PANCE["total"] / N_CORTES
PCT_TOP3 = 100 * sum(c for _, c in TOP3) / N_CORTES
DUR = RESP["duraciones"]                                          # [[cortes, fallas]] por tramo de duración
N_CORTOS = DUR[0][0] + DUR[1][0]
F_CORTOS = DUR[0][1] + DUR[1][1]
N_LARGOS = sum(d[0] for d in DUR[2:])
F_LARGOS = sum(d[1] for d in DUR[2:])


def color_celda(v):
    return "rgba(203,254,255,.07)" if v == 0 else "#0F506A" if v <= 1 else "#1B8AA6" if v <= 2.5 else "#3BC4DD" if v <= 6 else "#9DF9FF"


def svg_mapa():
    X0, PX, W, Y0, PY, H = 313.5, 23.5, 20.5, 70.0, 34.0, 30.0
    o = ['<svg viewBox="0 0 1140 570" width="1140" height="570" xmlns="http://www.w3.org/2000/svg" >']
    for d in (1, 5, 10, 15, 20, 25):
        o.append(tx(X0 + (d - 1) * PX + W / 2, 502, str(d), 23, "middle", 600, "var(--ink2)"))
    o.append(tx(296, 502, "Día de diciembre", 22, "end", 600))
    k = 0
    for i, m in enumerate(MAPA):
        y = Y0 + i * PY
        o.append(tx(296, y + H / 2 + 8, m["conj"], 23, "end", 600, "var(--ink)"))
        for d in range(DIAS_MES):
            n = m["dias"][d]
            v = n / m["casas"]
            vt = num(v, 1) if v else "0"
            tip = f"<b>{m['conj']}</b> · {d + 1} dic<br>{n} corte{'s' if n != 1 else ''} · {vt} por casa ({m['casas']} casa{'s' if m['casas'] != 1 else ''})"
            o.append(f'<rect x="{X0 + d * PX:.1f}" y="{y:.1f}" width="{W}" height="{H}" fill="{color_celda(v)}" rx="4" class="fi hv" style="--d:{0.2 + 0.05 * (k // 6):.1f}s" data-tip="{esc_tip(tip)}"/>')
            k += 1
        o.append(tx(1020, y + H / 2 + 8, str(m["total"]), 24, "end", 700, "var(--ink)"))
        o.append(tx(1032, y + H / 2 + 7, f"{m['casas']} casa{'s' if m['casas'] != 1 else ''}", 20))
    o.append(tx(1020, 56, "Total", 22, "end", 600))
    alto = len(MAPA) * PY
    for j, (dia, n) in enumerate(TOP3):
        cx = X0 + (dia - 1) * PX + W / 2
        o.append(f'<rect x="{cx - 11.7:.1f}" y="{Y0 - 4:.1f}" width="23.3" height="{alto + 4:.1f}" fill="none" rx="5" stroke="var(--solar)" stroke-width="3" pointer-events="none" class="fi" style="--d:1.5s"/>')
        ancla, dx = ("end", 12) if j == 0 else ("start", -12) if j == 1 else ("middle", 0)
        o.append(f'<text x="{cx + dx:.1f}" y="30.0" font-size="24" text-anchor="{ancla}" font-weight="700" fill="var(--solar)" class="fi" style="--d:1.5s">{dia} dic</text>')
        o.append(f'<text x="{cx + dx:.1f}" y="56.0" font-size="21" text-anchor="{ancla}" font-weight="600" fill="var(--ink2)" class="fi" style="--d:1.5s">{n} cortes</text>')
    o.append(tx(4, 554, "Cortes por casa en el día:", 22, "start", 600))
    for j, (c, t) in enumerate((("rgba(203,254,255,.07)", "sin cortes"), ("#0F506A", "hasta 1"), ("#1B8AA6", "1 a 2,5"), ("#3BC4DD", "2,5 a 6"), ("#9DF9FF", "más de 6"))):
        x = 312 + 134 * j
        o.append(f'<rect x="{x}.0" y="535.0" width="22.0" height="22.0" fill="{c}" rx="5" stroke="rgba(203,254,255,.25)" stroke-width="1"/>')
        o.append(tx(x + 30, 554, t, 21, "start", 400, "var(--ink2)"))
    o.append("</svg>")
    return "".join(o)


def svg_duracion():
    ETQ = ["Menos de 10 s", "10 s a 2 min", "2 a 10 min", "10 min a 1 h", "Más de 1 h"]
    esc = 238 / max(d[0] for d in DUR)
    o = ['<svg viewBox="0 0 548 360" width="548" height="360" xmlns="http://www.w3.org/2000/svg" >']
    for i, ((n, f), et) in enumerate(zip(DUR, ETQ)):
        y = 21.5 + 64 * i
        w, wf = n * esc, f * esc
        tip = f"<b>{et}</b><br>{n} cortes<br>{f} con falla del respaldo ({num(100 * f / n)} %)"
        o.append(tx(176, y + 25.7, et, 24, "end", 600, "var(--ink)"))
        o.append(f'<rect x="190.0" y="{y:.1f}" width="{max(w, 2):.1f}" height="33.3" fill="var(--blue3)" rx="5" class="bx hv" style="--d:{0.2 + 0.1 * i:.1f}s" data-tip="{esc_tip(tip)}"/>')
        if f:
            o.append(f'<rect x="190.0" y="{y:.1f}" width="{max(wf, 2):.1f}" height="33.3" fill="var(--org)" rx="5" class="bx hv" style="--d:{0.5 + 0.1 * i:.1f}s" data-tip="{esc_tip(tip)}"/>')
        o.append(f'<text x="{190 + max(w, 2) + 10:.1f}" y="{y + 25.7:.1f}" font-size="24" text-anchor="start" font-weight="700" fill="var(--ink)" class="fi" style="--d:{0.7 + 0.1 * i:.1f}s">{n}</text>')
        o.append(f'<text x="190.0" y="{y + 57.3:.1f}" font-size="21" text-anchor="start" font-weight="600" fill="var(--ink2)" class="fi" style="--d:{0.8 + 0.1 * i:.1f}s">{f} con falla ({num(100 * f / n)}{NB}%)</text>')
    o.append("</svg>")
    return "".join(o)


p = pants[3]
p = re_una(p, r'<h1 class="rev" data-d="240">.*?</h1>',
           f'<h1 class="rev" data-d="240">{N_CORTES} cortes de red en {N_EVENTOS} eventos: el {num(PCT_RES)}{NB}% ocurrió en Reservas de Pance y <span class="res ">tres días reúnen el {num(PCT_TOP3)}{NB}%{UL}</span></h1>',
           nombre="cortes: título")
p = cambia_svg(p, 0, svg_mapa())
p = cambia_svg(p, 1, svg_duracion())
p = re_una(p, r'<div style="font-size:24px;line-height:1.3;margin-top:6px">.*?</div>',
           f'<div style="font-size:24px;line-height:1.3;margin-top:6px"><b>{N_CORTOS} de {N_CORTES} cortes</b> ({num(100 * N_CORTOS / N_CORTES)}{NB}%) duraron menos de 2 min y suman {F_CORTOS} de las {F_CORTOS + F_LARGOS} fallas; '
           f'en los largos el respaldo falló {F_LARGOS} de {N_LARGOS} veces ({num(100 * F_LARGOS / N_LARGOS)}{NB}%), {DUR[4][1]} de ellas en cortes de más de 1 h.</div>', nombre="cortes: texto")
p = banda(p, f"Dos de cada tres cortes son micro-cortes, pero el daño está en los largos: el 4 dic (Cali, {hms(ev4['dur_max'])}) y el 26 dic ({hms(ev26['dur_max'])}) dejaron 22 casas de Reservas de Pance sin red cada vez. "
             "El 6 dic sumó 58 cortes en Cali, Turbaco y Barranquilla: en Prado Verde Primavera 16 casas estuvieron 46 min sin red.")
p = pie(p, "Corte = hueco de tensión del medidor de red. Falla del respaldo: «Sin respaldo», «Retardo de transferencia» o «Caída durante el respaldo». "
           f"Evento = cortes de la misma ciudad que empiezan con menos de 3 min entre uno y el siguiente. Telemetría de Metrum (solo lectura), 1–{DIA_FIN} dic.")
p = nota(p, f"{N_CORTES} cortes de cualquier duración en {N_EVENTOS} eventos: Cali {RESP['cortes_por_ciudad']['CALI']}, Barranquilla {RESP['cortes_por_ciudad']['BARRANQUILLA']}, Turbaco {RESP['cortes_por_ciudad']['TURBACO']}, Cartagena {RESP['cortes_por_ciudad']['CARTAGENA']}. "
            f"Tres días reúnen {sum(c for _, c in TOP3)}: 4 dic ({dict(TOP3)[4]}; 05:14 en Cali, 22 casas de Reservas de Pance con la batería en el piso, 3 h 18 min), 6 dic ({dict(TOP3)[6]}; cortes en Cali, Turbaco y Barranquilla) y 26 dic ({dict(TOP3)[26]}; 07:47, 2 h 13 min, y 10:01, 10 min). "
            "El 1 dic incluye 21 cortes de Terra by Kaia y el 22 dic 18, del mismo conjunto. Pasa el cursor sobre las celdas del mapa para ver cortes por casa de cada conjunto y día.")
pants[3] = p

# ----------------------------------------------------------------------------------------------
# 5. Casas con más horas sin tensión
# ----------------------------------------------------------------------------------------------
TOPC = [t for t in RESP["top"] if t["h"] >= 0.5]
RES16 = [t for t in TOPC if t["conj"] == "Reservas de Pance"]
H_RES16 = sum(t["h"] for t in RES16)
PCT_RES16 = 100 * H_RES16 / RD["h_sin_tension"]
CAT = {"piso": ("var(--org)", "Batería en el piso al empezar el corte"), "cargada": ("var(--blue)", "Batería cargada y sin transferir"),
       "retardo": ("var(--blue2)", "Retardo de transferencia"), "otro": ("var(--gris2)", "Otro")}


def svg_top():
    vis = TOPC[:10]
    esc = 490 / vis[0]["h"]
    o = ['<svg viewBox="0 0 1000 520" width="1000" height="520" xmlns="http://www.w3.org/2000/svg" >']
    for i, t in enumerate(vis):
        y = 37.5 + 47 * i
        w = t["h"] * esc
        col, et = CAT[t["cat"]]
        tip = f"<b>{t['casa']}</b><br>{num(t['h'], 2)} h sin tensión ({num(t['pct'])} % del mes)<br><i>{et}</i>"
        peso = 700 if i < 3 else 500
        o.append(f'<text x="164.0" y="{y + 23.6:.1f}" font-size="25" text-anchor="end" font-weight="{peso}" fill="var(--ink)" >{t["casa"]}</text>')
        o.append(f'<rect x="180.0" y="{y:.1f}" width="{w:.1f}" height="29.1" fill="{col}" rx="5" class="bx hv" style="--d:{0.15 + 0.09 * i:.3f}s" data-tip="{esc_tip(tip)}"/>')
        o.append(f'<text x="{180 + w + 12:.1f}" y="{y + 23.6:.1f}" font-size="24" text-anchor="start" font-weight="700" fill="var(--ink)" class="fi" style="--d:{0.6 + 0.09 * i:.3f}s">{num(t["h"], 2)}{NB}h · {num(t["pct"])}{NB}%</text>')
    o.append('<line x1="180.0" y1="24.0" x2="180.0" y2="506.0" stroke="var(--rule)" stroke-width="2" />')
    o.append("</svg>")
    return "".join(o)


pisos = sorted(t["soc0"] for t in RES16 if t["soc0"] is not None)
soc_lo, soc_hi = pisos[0], pisos[-1]
perd4 = [c for c in VTI["cali"][0]["cortes"] if not c["ok"]]
perd26 = [c for c in VTI["cali"][1]["cortes"] if not c["ok"]]
soc26 = sorted(c["soc0"] for c in perd26 if c["soc0"] is not None)
soc4 = sorted(c["soc0"] for c in perd4 if c["soc0"] is not None)
altas4 = [c for c in perd4 if c["soc0"] is not None and c["soc0"] > 20]
altas4_txt = " y ".join(f"{c['casa']}, {hms(c['perc'])} con {num(c['soc0'])} %" for c in altas4)
H_RESTO = RD["h_sin_tension"] - sum(t["h"] for t in TOPC)
card5 = (f'<div style="margin-bottom:12px"><b style="font-size:25px;color:var(--ante)">Reservas de Pance · 4 dic 05:14</b><div style="font-size:23px;line-height:1.3;color:var(--tx2)">'
         f'Corte de {hms(ev4["dur_max"])} en Cali: de las 22 casas del conjunto, {len(perd4)} perdieron la tensión ({num(ev4["h_sin"], 1)} h): {len([c for c in perd4 if c["soc0"] is not None and c["soc0"] <= 20])} con la batería en 20 % o menos al empezar y {len(altas4)} por minutos ({altas4_txt}). Todas tenían VTI.</div></div>\n'
         f'<div style="margin-bottom:12px"><b style="font-size:25px;color:var(--ante)">Reservas de Pance · 26 dic 07:47</b><div style="font-size:23px;line-height:1.3;color:var(--tx2)">'
         f'Corte de {hms(ev26["dur_max"])}: {len(perd26)} de 22 casas perdieron la tensión ({num(ev26["h_sin"], 1)} h) con la batería entre {num(soc26[0])} y {num(soc26[-1])} % al empezar. Las otras {22 - len(perd26)} llegaron con más carga y lo sostuvieron. Dos horas después, otro corte de {hms(ev26b["dur_max"])} sumó {num(ev26b["h_sin"], 1)} h.</div></div>\n'
         f'<div><b style="font-size:25px;color:var(--ante)">Prado Verde Primavera · 6 dic 15:27</b><div style="font-size:23px;line-height:1.3;color:var(--tx2)">'
         f'Corte de {hms(2793)} en Turbaco que afectó a las 16 casas del conjunto: solo la Casa 102p, que empezó con la batería en 15 %, perdió la tensión (0,74 h).</div></div>\n'
         f'<div style="margin-top:12px"><b style="font-size:25px;color:var(--ante)">Las otras {N_CASAS - len(TOPC)} casas</b><div style="font-size:23px;line-height:1.3;color:var(--tx2)">'
         f'Sumaron {num(H_RESTO, 1)} h sin tensión en todo el mes.</div></div>')
p = pants[4]
p = re_una(p, r'<h1 class="rev" data-d="240">.*?</h1>',
           f'<h1 class="rev" data-d="240"><span class="res o">{len(RES16)} casas de Reservas de Pance suman el {num(PCT_RES16)}{NB}%{UL}</span> del tiempo sin tensión: todas empezaron el corte con la batería entre {num(soc_lo)} y {num(soc_hi)}{NB}%</h1>',
           nombre="top: título")
p = cambia_svg(p, 0, svg_top())
p = re_una(p, r'<div style="display:grid;grid-template-columns:1fr 1fr;gap:6px 30px">.*?</div></div></div>',
           '<div style="display:grid;grid-template-columns:1fr 1fr;gap:6px 30px"><span><i class="sw" style="background:var(--org)"></i>Batería en el piso al empezar el corte</span>'
           '<span><i class="sw" style="background:var(--gris2)"></i>Otro</span></div></div></div>', nombre="top: leyenda")
a = p.index('<div class="rev card" data-d="600"'); b = p.index('<div class="band rev"')
p = p[:a] + '<div class="rev card" data-d="600" style="left:1040px;top:0px;width:688px;height:590px;padding:18px 22px">\n' + card5 + "</div></div>" + p[b:]
p = banda(p, f"De las {num(RD['h_sin_tension'], 1)} h sin tensión del mes, {num(PCT_SIN_CALI)} % salieron de tres cortes en Cali con la batería en el piso: no faltó transferencia (las 22 casas tenían VTI), faltó reserva. "
             f"La batería llega al piso en el {num(AGG['p_piso'])} % de las noches y un corte a las 05:00 la encuentra casi vacía.")
p = pie(p, "Horas sin tensión = duración del corte × (1 − % de respaldo), solo cortes de más de 2 min. Una barra por casa (su corte de mayor pérdida define la categoría). Se muestran las 10 casas con más horas; "
           f"las {len(RES16)} de Reservas de Pance con más de 0,5 h suman {num(H_RES16, 1)} h.")
p = nota(p, f"El 98 % de las horas sin tensión sale de {len(RES16)} casas de Reservas de Pance en dos cortes (4 y 26 dic). Todas empezaron con la batería en {num(soc_lo)}–{num(soc_hi)} %, es decir, en el piso: el mismo patrón de la madrugada en que la batería llega a su mínimo "
            f"(SOC medio de las 06:00: {num(BAT['dic']['perfil'][6]['media'], 1)} %). Las demás casas suman menos de 0,8 h cada una. Las 22 casas del conjunto tienen VTI desde el 26 nov: "
            "el VTI evita el apagón en la transferencia pero no crea reserva (láminas 6 a 12).")
pants[4] = p

# ----------------------------------------------------------------------------------------------
# 6. VTI · Evolución del respaldo (índice mensual y cortes sin hueco)
# ----------------------------------------------------------------------------------------------
# Jul–nov: cifras de la lámina publicada en el cierre de noviembre (mismos porcentajes que el recálculo con datos actuales; en septiembre el
# recálculo trae menos cortes porque faltan días en la telemetría guardada, por eso se conserva la serie publicada). Dic: recalculado.
MENSUAL_PUB = {   # mes: (cortes todas, % todas, cortes con VTI, % con VTI, cortes sin VTI, % sin VTI)
    "Jul": (359, 46.8, 0, None, 359, 46.8), "Ago": (332, 31.0, 7, 100.0, 325, 29.5), "Sep": (255, 31.0, 17, 100.0, 238, 26.1),
    "Oct": (771, 28.3, 15, 93.3, 756, 27.0), "Nov": (875, 41.0, 189, 98.4, 686, 25.2)}
dm = next(m for m in VTI["mensual"] if m["mes"] == "dic")
MENS = dict(MENSUAL_PUB)
MENS["Dic"] = (dm["todas"][0], 100 * dm["todas"][1] / dm["todas"][0], dm["con"][0], 100 * dm["con"][1] / dm["con"][0], dm["sin"][0], 100 * dm["sin"][1] / dm["sin"][0])
MESES6 = ["Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
CASAS_VTI_MES = {"Jul": 0, "Ago": 1, "Sep": 1, "Oct": 1, "Nov": 29}      # 29 con la Casa 12 (VTI del 26 nov, confirmado el 28 dic); el cierre de noviembre publicó 28
LOTES = VTI["lotes"]
N_VTI = sum(len(l["casas"]) for l in LOTES)                      # casas con VTI instalado por lote
CASAS_VTI_MES["Dic"] = N_VTI
INST_MES = {"Ago": ["+ 27 ago · Casa 155"], "Nov": ["+ 23 nov · 4 casas", "+ 26 nov · 24 casas"], "Dic": ["+ 1 dic · 12 casas"]}
X6 = {m: 154 + 162.4 * i for i, m in enumerate(MESES6)}
SERIE_IDX = dict(RESP["serie"])
DET6 = {"Jul": "fallas de equipo", "Ago": "baterías agotadas en cortes largos", "Sep": "sobre la meta", "Oct": "sobre la meta", "Nov": "sobre la meta",
        "Dic": "dos cortes largos en Cali con la batería en el piso"}


def pct_txt(x):
    return f"{num(x, 1)}{NB}%"


def svg_vti_evol():
    def ya(v): return 58 + (100 - v) * 4.333                 # vista a: eje 40–100 (4,333 px por punto; deja 58 px arriba para la proyección)
    def yb(v): return 318 - v * 2.98                         # vista b: eje 0–100
    o = ['<svg viewBox="0 0 1060 548" width="1060" height="548" xmlns="http://www.w3.org/2000/svg" ><g class="vw fl" data-v="a">']
    for v in (40, 60, 80, 100):
        o.append(ln(90, ya(v), 1030, ya(v)) + tx(76, ya(v) + 8, str(v), 24, "end"))
    o.append(f'<rect x="90.0" y="{ya(90):.1f}" width="940.0" height="{318 - ya(90):.1f}" fill="rgba(255,157,138,.07)" rx="0" />')
    o.append(ln(90, ya(90), 1030, ya(90), "var(--solar)", 3, 'stroke-dasharray="10 8"') + tx(100, ya(90) - 12, "Meta 90 %", 24, "start", 700, "var(--solar)"))
    o.append('<defs><linearGradient id="gv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#59F2FF" stop-opacity=".28"/><stop offset="1" stop-color="#59F2FF" stop-opacity="0"/></linearGradient></defs>')
    pts = [(X6[m], ya(SERIE_IDX[m])) for m in MESES6]
    lin = " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    o.append(f'<path d="M{lin} L{pts[-1][0]:.1f},318 L{pts[0][0]:.1f},318 Z" stroke="none" stroke-width="0" fill="url(#gv)" stroke-linejoin="round" stroke-linecap="round" class="fi" style="--d:0.9s"/>')
    o.append(f'<path d="M{lin}" stroke="var(--blue)" stroke-width="5" fill="none" stroke-linejoin="round" stroke-linecap="round" class="dr" style="--d:0.2s" pathLength="1"/>')
    for i, (m, (x, y)) in enumerate(zip(MESES6, pts)):
        v = SERIE_IDX[m]
        tip = f"<b>{m}</b> · {pct_txt(v)}<br>{con_signo(v - 90, 1)} pp frente a la meta de 90 %<br><i>{DET6[m]}</i>"
        ult = m == "Dic"
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{15 if ult else 11}" fill="{"var(--org)" if ult else "var(--ink)"}" stroke="var(--paper)" stroke-width="3" class="pp hv" style="--d:{0.3 + 0.25 * i:.2f}s" data-tip="{esc_tip(tip)}"/>')
        ancla, lx = ("end", x - 14) if m in ("Nov",) else ("middle", x)
        ly = y - 26 if m == "Sep" else y + 46
        o.append(f'<text x="{lx:.1f}" y="{ly:.1f}" font-size="26" text-anchor="{ancla}" font-weight="700" fill="var(--ink)" class="fi" style="--d:{0.6 + 0.25 * i:.2f}s">{pct_txt(v)}</text>')
    # Proyección: diciembre sin los dos eventos de Cali (4 dic 05:14 y 26 dic 07:47-10:01), con las baterías en el piso
    xp, yp = X6["Dic"], ya(IDX_SIN_CALI)
    tip_p = (f"<b>Dic (1–{DIA_FIN}) sin los 2 eventos de Cali</b> · {pct_txt(IDX_SIN_CALI)}<br>Proyección: el índice del mes si se excluyen los cortes largos de Cali del 4 dic (05:14) y del 26 dic (07:47 y 10:01), "
             f"con las baterías en el piso<br>{con_signo(IDX_SIN_CALI - SERIE_IDX['Dic'], 1)} pp frente al índice real ({pct_txt(SERIE_IDX['Dic'])})")
    o.append(ln(xp, pts[-1][1] - 15, xp, yp + 16, "var(--blue)", 2.5, 'stroke-dasharray="3 7" stroke-linecap="round" opacity=".7"'))
    o.append(f'<path d="M{pts[-2][0]:.1f},{pts[-2][1]:.1f} L{xp:.1f},{yp:.1f}" stroke="var(--blue)" stroke-width="4" fill="none" stroke-dasharray="9 8" stroke-linecap="round" class="fi" style="--d:1.5s"/>')
    o.append(f'<circle cx="{xp:.1f}" cy="{yp:.1f}" r="13" fill="var(--paper)" stroke="var(--blue)" stroke-width="4.5" class="pp hv" style="--d:1.7s" data-tip="{esc_tip(tip_p)}"/>')
    o.append(f'<text x="1030" y="{yp - 26:.1f}" font-size="24" text-anchor="end" font-weight="700" fill="var(--blue)" class="fi" style="--d:1.9s">{pct_txt(IDX_SIN_CALI)} sin los 2 eventos de Cali</text>')
    o.append("</g>")
    o.append('<g class="vw fl" data-v="b">')
    for v in (0, 25, 50, 75, 100):
        o.append(ln(90, yb(v), 1030, yb(v)) + tx(76, yb(v) + 8, str(v), 24, "end"))

    def radio(n): return min(13.3, 7.6 + 0.42 * (n ** 0.5)) if n else 8

    def serie(idx_pct, idx_n, color, ancho, dash=None, desde=0, etq=""):
        pts_ = [(m, X6[m], yb(MENS[m][idx_pct]), MENS[m][idx_n], MENS[m][idx_pct]) for m in MESES6[desde:] if MENS[m][idx_n]]
        lin_ = " L".join(f"{x:.1f},{y:.1f}" for _, x, y, _, _ in pts_)
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        cl = 'class="fi" style="--d:0.5s"' if dash else 'class="dr" style="--d:0.8s" pathLength="1"' if etq == "con" else 'class="dr" style="--d:0.2s" pathLength="1"'
        out = [f'<path d="M{lin_}" stroke="{color}" stroke-width="{ancho}" fill="none" stroke-linejoin="round" stroke-linecap="round"{extra} {cl}/>']
        for k, (m, x, y, n, v) in enumerate(pts_):
            nota_ = "<br><i>Muestra pequeña: solo la Casa 155 tenía VTI</i>" if etq == "con" and m in ("Ago", "Sep", "Oct") else ""
            tip = f"<b>{ {'con': 'Casas con VTI', 'sin': 'Casas sin VTI', 'todas': 'Todas las casas'}[etq] } · {m}</b><br>{pct_txt(v)} de {num(n)} cortes sin que la casa perdiera la tensión<br>{nota_}"
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{radio(n):.1f}" fill="{color}" stroke="var(--paper)" stroke-width="3" class="pp hv" style="--d:{0.6 + 0.2 * k + (0.3 if etq == "todas" else 0.6 if etq == "con" else 0):.1f}s" data-tip="{esc_tip(tip)}"/>')
        return "".join(out)
    o.append(serie(5, 4, "var(--org)", 5, None, 0, "sin"))
    o.append(serie(1, 0, "var(--tx2)", 3, "9 8", 0, "todas"))
    o.append(serie(3, 2, "var(--blue)", 5, None, 1, "con"))
    xd = X6["Dic"]
    o.append(tx(xd + 22, yb(MENS["Dic"][3]) - 12, pct_txt(MENS["Dic"][3]), 25, "start", 700, "var(--blue)", 'class="fi" style="--d:1.8s"'))
    o.append(tx(xd + 22, yb(MENS["Dic"][5]) + 8, pct_txt(MENS["Dic"][5]), 25, "start", 700, "var(--orgd)", 'class="fi" style="--d:1.5s"'))
    o.append(tx(X6["Nov"], yb(MENS["Nov"][3]) + 41, pct_txt(MENS["Nov"][3]), 25, "middle", 700, "var(--blue)", 'class="fi" style="--d:1.8s"'))
    o.append(tx(X6["Nov"], yb(MENS["Nov"][5]) + 43, pct_txt(MENS["Nov"][5]), 25, "middle", 700, "var(--orgd)", 'class="fi" style="--d:1.5s"'))
    o.append(tx(154, yb(MENS["Jul"][5]) + 38, pct_txt(MENS["Jul"][5]), 25, "middle", 700, "var(--orgd)", 'class="fi" style="--d:1.5s"'))
    o.append("</g>")
    for m in MESES6:
        o.append(tx(X6[m], 354, m, 26, "middle", 700 if m == "Dic" else 600, "var(--ink)" if m == "Dic" else "var(--ink2)"))
    o.append(tx(90, 396, f"Casas con VTI al cierre del mes (de {N_CASAS})", 22, "start", 600, "var(--ante)"))
    o.append(ln(90, 528, 1030, 528, "var(--rule)", 2))
    for i, m in enumerate(MESES6):
        n = CASAS_VTI_MES[m]
        h = max(n * 2.3, 3)
        col = "var(--gris2)" if n == 0 else "var(--bess)"
        extra = "".join(f"<br><i>{t}</i>" for t in INST_MES.get(m, [])) or "<br><i>sin instalaciones nuevas</i>"
        tip = f"<b>{m}</b> · {n} casa{'s' if n != 1 else ''} con VTI al cierre{extra}"
        o.append(f'<rect x="{X6[m] - 34:.1f}" y="{528 - h:.1f}" width="68.0" height="{h:.1f}" fill="{col}" rx="5" class="by hv" style="--d:{0.3 + 0.12 * i:.2f}s" opacity=".9" data-tip="{esc_tip(tip)}"/>')
        o.append(tx(X6[m], 528 - h - 10, str(n), 26, "middle", 700, "var(--ink)", f'class="fi" style="--d:{0.7 + 0.12 * i:.2f}s"'))
    o.append("</svg>")
    return "".join(o)


filas_a = ""
for m in MESES6:
    det = {"Jul": "Fallas de equipo", "Ago": "Baterías agotadas en cortes largos", "Sep": "Sobre la meta", "Oct": "Sobre la meta", "Nov": "Sobre la meta",
           "Dic": "Dos cortes largos en Cali con la batería en el piso"}[m]
    filas_a += f'<div class="ml"><b class="m">{m}</b><span class="v">{pct_txt(SERIE_IDX[m])}</span><span class="d">{det}</span></div>'
p = pants[5]
p = re_una(p, r'<h1 class="rev" data-d="240">.*?</h1>',
           f'<h1 class="rev" data-d="240">El respaldo cae de {num(SERIE_IDX["Nov"])} % a {num(SERIE_IDX["Dic"])} % en diciembre; <span class="res ">con VTI, {num(MENS["Dic"][3])}{NB}% de los cortes no deja la casa sin tensión{UL}</span> ({num(MENS["Nov"][3])}{NB}% en noviembre)</h1>',
           nombre="evolución: título")
p = cambia_svg(p, 0, svg_vti_evol())
a = p.index('<div class="vw" data-v="a"><div class="lab" style="margin-bottom:6px">Índice de respaldo</div>')
b = p.index('<div class="vw" data-v="b"><div class="lab" style="margin-bottom:6px">Cortes sin que la casa pierda la tensión</div>')
p = p[:a] + ('<div class="vw" data-v="a"><div class="lab" style="margin-bottom:6px">Índice de respaldo</div><div class="sm" style="margin-bottom:8px">Porcentaje de las horas sin red que la batería sostuvo; solo cortes de más de 2 min. Meta 90 %.</div>'
             + filas_a + f'<div class="sm" style="margin-top:8px;color:var(--tx3)">Jul–oct: cierre mensual. Nov y dic: mismo criterio, datos actuales (dic 1–{DIA_FIN}). Punto vacío: dic sin los 2 eventos de Cali.</div></div>') + p[b:]
KV6 = ('<div class="kv" style="margin-bottom:12px"><div class="lab" style="font-size:18px;margin-bottom:4px">Diciembre (1–' + str(DIA_FIN) + ')</div>'
       '<div style="display:flex;gap:26px;align-items:baseline"><div><span class="big c">' + cnt(round(MENS["Dic"][3], 3), 1, pct_txt(MENS["Dic"][3]), " %")
       + f'</span><div class="sm">con VTI · {MENS["Dic"][2]} cortes</div></div><div><span class="big o">' + cnt(round(MENS["Dic"][5], 3), 1, pct_txt(MENS["Dic"][5]), " %")
       + f'</span><div class="sm">sin VTI · {MENS["Dic"][4]} cortes</div></div></div></div>'
       '<div class="kv" style="margin-bottom:12px"><div class="lab" style="font-size:18px;margin-bottom:4px">Noviembre</div><div style="display:flex;gap:26px;align-items:baseline">'
       f'<div><span class="big c" style="font-size:44px">{pct_txt(MENS["Nov"][3])}</span><div class="sm">con VTI · {MENS["Nov"][2]} cortes</div></div>'
       f'<div><span class="big o" style="font-size:44px">{pct_txt(MENS["Nov"][5])}</span><div class="sm">sin VTI · {MENS["Nov"][4]} cortes</div></div></div></div>')
p = re_una(p, r'<div class="kv" style="margin-bottom:12px"><div class="lab" style="font-size:18px;margin-bottom:4px">Noviembre</div>.*?(?=</div></div></div></div><div class="band rev")',
           KV6, nombre="evolución: panel b")
p = banda(p, f"El índice cae porque dos cortes largos de Cali encontraron las baterías en el piso, no por la transferencia: con VTI la casa conservó la tensión en {num(MENS['Dic'][3])} % de los cortes (98 % en noviembre). "
             f"Los {MENS['Dic'][4]} cortes de las casas sin VTI son pocos para compararlos: la comparación en el mismo corte está en la lámina 8.")
p = pie(p, f"Cortes de cualquier duración, 2 jul–{DIA_FIN} dic 2026, de Metrum en solo lectura. Con VTI: cortes posteriores a la instalación de cada casa; las maniobras de instalación no cuentan. "
           "Jul–nov: serie del cierre de noviembre; dic: 58 casas.")
p = nota(p, f"Vista 1: índice de respaldo mensual (cifras del cierre jul–oct; nov y dic con el mismo criterio, dic hasta el {DIA_FIN}). Vista 2: porcentaje de cortes (cualquier duración) en que la casa no perdió la tensión, para todas las casas, las que ya tenían VTI en ese corte y las que no. "
            f"Casas con VTI al cierre: 0 en julio, 1 en agosto a octubre, 29 en noviembre y {N_VTI} en diciembre (12 más el 1 dic). La Casa 12 (VTI del 26 nov, confirmado el 28 dic) hace que noviembre sean 29 casas con VTI; el cierre de noviembre publicó 28 y las cifras de cortes de noviembre de esta lámina son las publicadas. "
            f"En diciembre con VTI: {MENS['Dic'][2]} cortes, {num(MENS['Dic'][3], 1)} % sin hueco; los huecos se concentran el 4 dic (16 de 22 casas de Reservas de Pance) y el 26 dic (8 y 7 casas). Sin VTI: {MENS['Dic'][4]} cortes, {num(MENS['Dic'][5], 1)} %. "
            "En septiembre se conserva la serie publicada (255 cortes) porque el recálculo con la telemetría guardada tiene menos días con cortes registrados.")
pants[5] = p


# ----------------------------------------------------------------------------------------------
# 7 y 8. VTI · Cómo funciona (cifras) y Mismo corte, dos resultados
# ----------------------------------------------------------------------------------------------
CU = VTI["cuadros"]
CON_ = [c for c in CU if c["con"]]
SIN_ = [c for c in CU if not c["con"]]
OK_CON, OK_SIN = sum(c["ok"] for c in CON_), sum(c["ok"] for c in SIN_)
P_CON8, P_SIN8 = 100 * OK_CON / len(CON_), 100 * OK_SIN / len(SIN_)
N_EV_MIX = VTI["n_mixtos"]
MIX_CIU = VTI["mixtos_ciudad"]
TXT_CIU = f'{MIX_CIU.get("BARRANQUILLA", 0)} en Barranquilla y {MIX_CIU.get("TURBACO", 0)} en Turbaco'
HUECOS_CON = [c for c in CON_ if not c["ok"]]
PALABRA_N = {1: "una", 2: "dos", 3: "tres", 4: "cuatro", 5: "cinco", 6: "seis", 7: "siete"}
CASAS_HUECO = sorted({c["casa"] for c in HUECOS_CON}, key=lambda t: int(re.sub(r"\D", "", t)))

# --- lámina 7: franja de cifras
KV7 = ('<div class="kv" style="margin-top:14px"><div class="lab" style="font-size:18px;margin-bottom:6px">Los mismos cortes de red, dos grupos de casas</div>'
       '<div style="display:flex;gap:22px;align-items:baseline"><div><span class="big c" style="font-size:54px">' + cnt(round(P_CON8, 3), 1, pct_txt(P_CON8), " %")
       + f'</span><div class="sm">con VTI sin perder la tensión<br>{num(OK_CON)} de {num(len(CON_))} cortes</div></div><div><span class="big o" style="font-size:54px">'
       + cnt(round(P_SIN8, 3), 1, pct_txt(P_SIN8), " %") + f'</span><div class="sm">sin VTI sin perder la tensión<br>{num(OK_SIN)} de {num(len(SIN_))} cortes</div></div></div></div>')
p = pants[6]
p = re_una(p, r'<div class="kv" style="margin-top:14px">.*?(?=</div></div></div><div class="band rev")', KV7, nombre="cómo funciona: cifras")
p = re_una(p, r"cortes simultáneos de la misma ciudad en que había casas con y sin VTI, 2 jul–30 nov 2026\.",
           f"cortes simultáneos de la misma ciudad en que había casas con y sin VTI, 2 jul–{DIA_FIN} dic 2026.", nombre="cómo funciona: pie")
p = re_una(p, r"Cifras de abajo: .*?(?=</aside>)",
           f"Cifras de abajo: {N_EV_MIX} eventos de red en los que había al mismo tiempo casas con VTI ({len(CON_)} cortes) y casas sin VTI ({len(SIN_)} cortes) en la misma ciudad ({TXT_CIU}); "
           "«sin hueco» significa que la casa no perdió la tensión en ningún momento del corte. Las maniobras de instalación no cuentan.", nombre="cómo funciona: notas")
pants[6] = p


# --- lámina 8: cuadrícula de cortes
def seg_txt(s):
    s = round(s)
    if s < 60: return f"{s} s"
    m = s // 60
    if m < 60: return f"{m} min"
    return f"{m // 60} h {m % 60:02d} min" if m % 60 else f"{m // 60} h"


def svg_mismo_corte():
    COLS, STEP, S = 38, 21, 17
    o = ['<svg viewBox="0 0 800 538" width="800" height="538" xmlns="http://www.w3.org/2000/svg" >']

    def grupo(lista, y0, color_ok):
        out = []
        for i, c in enumerate(lista):
            x, y = (i % COLS) * STEP, y0 + (i // COLS) * STEP
            perdio = "" if c["ok"] else f"La casa perdió la tensión {seg_txt(c['perc'])}"
            tip = f"<b>{c['casa']}</b> · {c['t']}<br>Corte de {c['dur_txt']}<br>{perdio or 'La casa no perdió la tensión'}"
            fill = color_ok if c["ok"] else "var(--org)"
            out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{S:.1f}" height="{S:.1f}" fill="{fill}" rx="4" class="fi hv cl b{c["b"] + 1}" '
                       f'style="--d:{0.25 + min(i, 700) * 0.0014:.3f}s" data-tip="{esc_tip(tip)}"/>')
        return "".join(out), y0 + ((len(lista) - 1) // COLS) * STEP + S

    o.append(tx(0, 24, f"Casas con VTI · {len(CON_)} cortes", 26, "start", 700, "var(--bess)", 'class="fi" style="--d:0.1s"'))
    g1, fin1 = grupo(CON_, 38, "var(--blue)")
    o.append(g1)
    y2 = fin1 + 40
    o.append(tx(0, y2, f"Casas sin VTI · {len(SIN_)} cortes", 26, "start", 700, "var(--orgd)", 'class="fi" style="--d:0.1s"'))
    g2, fin2 = grupo(SIN_, y2 + 14, "var(--blue)")
    o.append(g2)
    assert fin2 <= 538, fin2
    o.append("</svg>")
    return "".join(o)


def kv8(vista, cs, cc):
    def f(L): return sum(c["ok"] for c in L), len(L)
    a, b = f(cc), f(cs)
    pa_, pb_ = 100 * a[0] / a[1], 100 * b[0] / b[1]
    return (f'<div class="vw" data-v="{vista}"><div class="kv" style="margin-bottom:14px"><div class="lab" style="font-size:18px;margin-bottom:4px">Casas con VTI</div>'
            '<div style="display:flex;align-items:baseline;gap:22px"><span class="big c">' + cnt(round(pa_, 3), 1, pct_txt(pa_), " %")
            + f'</span><span class="sm">de los cortes sin perder la tensión<br>{a[0]} de {a[1]} cortes</span></div></div>'
            '<div class="kv" style="margin-bottom:14px"><div class="lab" style="font-size:18px;margin-bottom:4px">Casas sin VTI</div>'
            '<div style="display:flex;align-items:baseline;gap:22px"><span class="big o">' + cnt(round(pb_, 3), 1, pct_txt(pb_), " %")
            + f'</span><span class="sm">de los cortes sin perder la tensión<br>{b[0]} de {b[1]} cortes</span></div></div>'
            f'<div class="sm" style="padding:0 6px">Diferencia: <b style="color:var(--tx)">+{num(pa_ - pb_, 1)}{NB}pp</b> a favor de las casas con VTI.</div></div>')


def sub8(L, b): return L if b is None else [c for c in L if c["b"] == b]


PANEL8 = "".join(kv8(v, sub8(SIN_, b), sub8(CON_, b)) for v, b in (("a", None), ("b", 0), ("c", 1), ("d", 2)))
BK = {b: (100 * sum(c["ok"] for c in sub8(CON_, b)) / len(sub8(CON_, b)), 100 * sum(c["ok"] for c in sub8(SIN_, b)) / len(sub8(SIN_, b))) for b in (0, 1, 2)}
p = pants[7]
p = re_una(p, r'<h1 class="rev" data-d="240">.*?</h1>',
           f'<h1 class="rev" data-d="240">En los mismos cortes de red, las casas con VTI conservaron la tensión en <span class="res ">{num(P_CON8)}{NB}% de los casos{UL}</span>; las que no, en {num(P_SIN8)}{NB}%</h1>',
           nombre="mismo corte: título")
p = cambia_svg(p, 0, svg_mismo_corte())
a_ = p.index('<div class="rev " data-d="600" style="left:850px;top:62px;width:878px;height:400px;">')
b_ = p.index('</div><div class="rev " data-d="720"', a_)
p = p[:a_] + '<div class="rev " data-d="600" style="left:850px;top:62px;width:878px;height:400px;">' + PANEL8 + p[b_:]
p = banda(p, f"En {N_EV_MIX} eventos de red hubo casas con y sin VTI. Sin VTI, la casa perdió la tensión en tres de cada cuatro cortes; con VTI, en {num(100 - P_CON8)} de cada 100, "
             f"y los {len(HUECOS_CON)} huecos son de {round(min(c['perc'] for c in HUECOS_CON))} a {round(max(c['perc'] for c in HUECOS_CON))} s en {PALABRA_N[len(CASAS_HUECO)]} casas ({', '.join(CASAS_HUECO)}). La ventaja se mantiene en cortes cortos y largos.")
p = pie(p, f"{N_EV_MIX} eventos de red ({TXT_CIU}), 2 jul–{DIA_FIN} dic 2026, de Metrum en solo lectura. No se controla la marca ni la ubicación dentro de la ciudad. Las maniobras de instalación no cuentan.")
p = nota(p, f"Cada cuadro es un corte de red de una casa, en los {N_EV_MIX} eventos (cortes de casas de la misma ciudad con menos de 3 min de diferencia) en que había al mismo tiempo casas con VTI ({len(CON_)} cortes) y sin VTI ({len(SIN_)} cortes). "
            "Azul: la casa no perdió la tensión en ningún momento del corte. Naranja: la perdió. El filtro de arriba oscurece los cortes que no pertenecen a la duración elegida y actualiza las cifras: "
            f"la ventaja se mantiene en cortes de menos de 10 s ({num(BK[0][0])} % con VTI y {num(BK[0][1])} % sin VTI), de 10 s a 2 min ({num(BK[1][0])} % y {num(BK[1][1])} %) y de más de 2 min ({num(BK[2][0])} % y {num(BK[2][1])} %). "
            "Pasa el cursor por un cuadro para ver la casa, la hora y la duración.")
pants[7] = p

# ----------------------------------------------------------------------------------------------
# 9. VTI · Antes y después por lote
# ----------------------------------------------------------------------------------------------
N_ANT = sum(l["antes"][0] for l in LOTES); OK_ANT = sum(l["antes"][1] for l in LOTES)
N_DES = sum(l["despues"][0] for l in LOTES); OK_DES = sum(l["despues"][1] for l in LOTES)
P_ANT, P_DES = 100 * OK_ANT / N_ANT, 100 * OK_DES / N_DES
HUECOS_DES = N_DES - OK_DES
HUECOS_CALI3 = (sum(1 for c in VTI["cali"][0]["cortes"] if c["con"] and not c["ok"]) + sum(1 for c in VTI["cali"][1]["cortes"] if c["con"] and not c["ok"]) + ev26b["fallas"])
L26 = next(l for l in LOTES if l["fecha"] == "26 nov")
P_L26 = 100 * L26["despues"][1] / L26["despues"][0]


def svg_lotes():
    X0, ESC = 290, 6.4                         # 0 % en x=290; 100 % en x=930
    o = ['<svg viewBox="0 0 1100 440" width="1100" height="440" xmlns="http://www.w3.org/2000/svg" >']
    for v in (0, 25, 50, 75, 100):
        x = X0 + v * ESC
        o.append(ln(x, 2, x, 410, "var(--rule)", 2.5 if v == 0 else 1.5) + tx(x, 434, f"{v} %", 20, "middle", 400, "var(--mut)"))
    filas = [(l["fecha"], len(l["casas"]), l["casas"], l["antes"], l["despues"]) for l in LOTES] + [("Total", N_VTI, None, (N_ANT, OK_ANT), (N_DES, OK_DES))]
    H, G = 27, 5
    for i, (etq, ncasas, casas, ant, des) in enumerate(filas):
        y = 6 + 78 * i if etq != "Total" else 322 + 12
        d = 0.2 + 0.18 * i
        if etq == "Total":
            o.append(f'<rect x="0" y="322" width="1080" height="88" fill="rgba(157,249,255,.05)" rx="16" class="fi" style="--d:{d:.2f}s"/>')
        o.append(tx(14, y + 27, etq, 30, "start", 700, "var(--ink)", f'class="fi" style="--d:{d:.2f}s"'))
        sub = (f"{ncasas} casas" if etq == "Total" else (f"1 casa · {casas[0]}" if ncasas == 1 else f"{ncasas} casas"))
        o.append(tx(14, y + 53, sub, 22, "start", 400, "var(--mut)", f'class="fi" style="--d:{d:.2f}s"'))
        for k, (n, ok) in enumerate((ant, des)):
            yy = y + k * (H + G)
            pct = 100 * ok / n
            w = pct * ESC
            col = "var(--org)" if k == 0 else "var(--blue)"
            cls = "bx hv" if k == 0 else "bx hv bd"
            quien = "antes del VTI" if k == 0 else "con VTI"
            tip = f"<b>{etq} · {quien}</b><br>{num(pct)} % de {num(n)} cortes sin perder la tensión<br>{num(n - ok)} cortes con hueco" + ("<br><i>Muestra pequeña</i>" if n < 10 else "")
            o.append(f'<rect x="{X0}" y="{yy}" width="{w:.1f}" height="{H}" fill="{col}" rx="6" class="{cls}" style="--d:{d + 0.05 * k:.2f}s" data-tip="{esc_tip(tip)}"/>')
            o.append(tx(X0 + w + 12, yy + 22, f"{num(pct)}{NB}%", 25, "start", 700, "var(--orgd)" if k == 0 else "var(--bess)", f'class="fi" style="--d:{d + 0.5 + 0.05 * k:.2f}s"'))
            o.append(tx(X0 + w + 12 + 66 + (10 if pct >= 99.5 else 0), yy + 22, f"{num(n)} cortes", 18, "start", 400, "var(--mut)", f'class="fi" style="--d:{d + 0.5 + 0.05 * k:.2f}s"'))
    o.append("</svg>")
    return "".join(o)


p = pants[8]
p = re_una(p, r'<h1 class="rev" data-d="240">.*?</h1>',
           f'<h1 class="rev" data-d="240">Con el VTI, las mismas casas pasaron <span class="res ">de {num(P_ANT)}{NB}% a {num(P_DES)}{NB}%{UL}</span> de cortes sin perder la tensión</h1>', nombre="lotes: título")
p = cambia_svg(p, 0, svg_lotes())
PANEL9 = ('<div class="lab" style="margin-bottom:8px">Lo que cambió con el VTI</div>'
          f'<div class="sm" style="margin-bottom:12px">{N_VTI} casas con VTI al {DIA_FIN} dic: {num(N_ANT)} cortes antes de instalarlo y {num(N_DES)} después.</div>'
          '<div class="kv" style="margin-bottom:12px"><div style="display:flex;align-items:baseline;gap:18px"><span class="big o">' + cnt(round(P_ANT, 3), 0, f"{num(P_ANT)}{NB}%", " %")
          + '</span><span class="sm">de los cortes sin perder la tensión antes del VTI</span></div></div>'
          '<div class="kv" style="margin-bottom:12px"><div style="display:flex;align-items:baseline;gap:18px"><span class="big c">' + cnt(round(P_DES, 3), 0, f"{num(P_DES)}{NB}%", " %")
          + '</span><span class="sm">con VTI</span></div></div>'
          f'<div class="sm" style="padding:0 6px">De los {HUECOS_DES} cortes con hueco después del VTI, {HUECOS_CALI3} son de tres cortes largos en Cali (4 y 26 dic, láminas 5 y 12), en casas con la batería baja; '
          f'por eso el lote del 26 nov queda en {num(P_L26)}{NB}%.</div>')
p = re_una(p, r'<div class="lab" style="margin-bottom:8px">Lo que cambió con el VTI</div>.*?(?=</div></div></div><div class="band rev")', PANEL9, nombre="lotes: panel")
p = banda(p, f"Antes del VTI las casas perdían la tensión en 7 de cada 10 cortes; después, en 1 de cada {num(round(N_DES / HUECOS_DES))}. "
             f"El lote del 26 nov ({len(L26['casas'])} casas de Cali) baja a {num(P_L26)} % porque {HUECOS_CALI3} de sus {L26['despues'][0] - L26['despues'][1]} cortes con hueco son de tres cortes largos del 4 y 26 dic: "
             "el VTI sostiene la transferencia, no suple la energía que la batería ya no tiene.")
p = pie(p, f"{N_VTI} casas con VTI al {DIA_FIN} dic 2026 (de las {N_CASAS}), cortes de cualquier duración. Antes y después según la fecha de instalación de cada casa; las maniobras de instalación no cuentan.")
p = nota(p, "Cada fila agrupa las casas instaladas en la misma fecha. Naranja: porcentaje de cortes en que la casa no perdió la tensión antes del VTI. Azul: el mismo porcentaje después de instalarlo. "
            f"Total de las {N_VTI} casas con VTI al {DIA_FIN} dic: {num(P_ANT)} % antes ({num(N_ANT)} cortes) y {num(P_DES)} % después ({num(N_DES)} cortes). "
            f"El lote del 1 dic suma 12 casas (con la Casa 300) y el del 26 nov 24 (22 de Reservas de Pance, la Casa 48PC y la Casa 12). Los {HUECOS_DES} cortes con hueco después del VTI incluyen {HUECOS_CALI3} de los cortes largos de Cali del 4 y 26 dic.")
pants[8] = p

# ----------------------------------------------------------------------------------------------
# 10. VTI · Casa por casa
# ----------------------------------------------------------------------------------------------
POR_CASA = {c["casa"]: c for c in VTI["casas"]}
ORD_SIN = ["Casa 10p", "Casa 18Ap", "Casa 55p", "Casa 93p", "Casa 102p", "Casa 382p", "Casa 412p", "Casa 415p", "Casa 425p", "Casa 435p", "Casa 446p", "Casa 447p", "Casa 78T"]
CON10 = [POR_CASA[n] for l in LOTES for n in l["casas"]]
SIN10 = [POR_CASA[n] for n in ORD_SIN if n in POR_CASA and not POR_CASA[n]["fecha"]] + [c for c in VTI["casas"] if not c["fecha"] and c["casa"] not in ORD_SIN]
assert len(CON10) + len(SIN10) == len(VTI["casas"]) == N_CASAS, (len(CON10), len(SIN10))
DIAS_MES = [0, 31, 62, 92, 123, 153]
ETQ_MES = ["Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
DIAS_TOT = 180


def est10(c):
    ant = [m for m in c["marcas"] if not m[2]]
    des = [m for m in c["marcas"] if m[2]]
    return len(ant), sum(m[1] for m in ant), len(des), sum(m[1] for m in des)


def pc(ok, n): return 100 * ok / n


def n_cortes(n): return f"{n} corte" + ("" if n == 1 else "s")


def fila10(c, x0, y, W, H, fs, modo, d, ancho_lab=""):
    na, oa, nd, od = est10(c)
    con = bool(c["fecha"])
    base = f"<b>{c['casa']}</b> · {c['conj']} · {c['marca']}"
    if con:
        ant_t = f"Antes: {n_cortes(na)} · {num(pc(oa, na))} % sin hueco" if na else "Antes: sin cortes"
        des_t = f"Después: {n_cortes(nd)} · {num(pc(od, nd))} % sin hueco" if nd else f"Después: sin cortes hasta el {DIA_FIN} dic"
        tip = f"{base}<br>VTI desde el {c['fecha']}<br>{ant_t}<br>{des_t}"
        lab = f"{num(pc(oa, na)) if na else '—'} → {(num(pc(od, nd)) + NB + '%') if nd else '—'}"
        if not na and not nd: lab = "sin cortes"
        col_lab = "var(--ink)"
    else:
        n = na
        tip = f"{base}<br>Sin VTI al {DIA_FIN} dic<br>" + (f"{n_cortes(n)} · {num(pc(oa, n))} % sin hueco" if n else "sin cortes")
        if c["por_confirmar"]: tip += "<br><i>Instalación del VTI por confirmar: aquí cuenta sin VTI</i>"
        lab = (f"{num(pc(oa, n))}{NB}%" + (f" · {n_cortes(n)}" if modo == "c" else "")) if n else "sin cortes"
        col_lab = "var(--tx2)"
    px = W / DIAS_TOT
    o = [f'<g class="fi hv" style="--d:{d:.3f}s" data-tip="{esc_tip(tip)}">',
         f'<rect x="{x0}" y="{y:.1f}" width="{W}" height="{H}" fill="rgba(157,249,255,.045)" rx="3" />']
    if con and c["ins"] is not None:
        xi = x0 + c["ins"] * px
        o.append(f'<rect x="{xi:.1f}" y="{y:.1f}" width="{x0 + W - xi:.1f}" height="{H}" fill="rgba(89,242,255,.12)" rx="3" />')
        o.append(f'<line x1="{xi:.1f}" y1="{y - 1:.1f}" x2="{xi:.1f}" y2="{y + H + 1:.1f}" stroke="var(--solar)" stroke-width="3" />')
    for ok, color, w in ((1, "var(--blue)", 2.4), (0, "var(--org)", 2.8)):
        seg = "".join(f"M{x0 + m[0] * px:.1f} {y + 2.5:.1f}v{H - 5:.1f}" for m in c["marcas"] if m[1] == ok)
        if seg:
            o.append(f'<path d="{seg}" stroke="{color}" stroke-width="{w}" fill="none" stroke-linejoin="round" stroke-linecap="round" />')
    ty = y + H / 2 + fs * 0.35
    o.append(tx(x0 - 10, ty, c["casa"], fs, "end", 600, "var(--ink2)"))
    o.append(tx(x0 + W + 12, ty, lab, fs, "start", 700, col_lab))
    o.append("</g>")
    return "".join(o)


def rejilla10(x0s, W, H, pitch, por_col, fs):
    out = []
    ybot = 38 + (por_col - 1) * pitch + H + 2
    for x0 in x0s:
        for dd, m in zip(DIAS_MES, ETQ_MES):
            x = x0 + dd * W / DIAS_TOT
            out.append(ln(x, 36, x, ybot, "var(--rule)", 1.2) + tx(x + 3, 26, m, 18 if W < 320 else 19, "start", 600, "var(--mut)"))
    return "".join(out)


def vista10(vista, filas, x0s, W, H, pitch, por_col, fs, modo):
    o = [f'<g class="vw fl" data-v="{vista}">', rejilla10(x0s, W, H, pitch, por_col, fs)]
    for i, c in enumerate(filas):
        col, k = divmod(i, por_col)
        o.append(fila10(c, x0s[col], 38 + k * pitch, W, H, fs, modo, 0.2 + i * 0.022))
    o.append("</g>")
    return "".join(o)


def svg_casa_x_casa():
    o = ['<svg viewBox="0 0 1728 556" width="1728" height="556" xmlns="http://www.w3.org/2000/svg" >']
    o.append(vista10("a", CON10, [120, 682, 1244], 300, 28, 35, 14, 20, "a"))
    o.append(vista10("b", CON10 + SIN10, [120, 682, 1244], 300, 22, 25.2, 20, 17, "b"))
    o.append(vista10("c", SIN10, [128, 760], 340, 36, 44, 10, 19, "c"))
    o.append("</svg>")
    return "".join(o)


CON_CORTES = [c for c in CON10 if est10(c)[2]]
PCT_DES = {c["casa"]: pc(est10(c)[3], est10(c)[2]) for c in CON_CORTES}
N90 = sum(1 for v_ in PCT_DES.values() if v_ >= 90)
N100 = sum(1 for v_ in PCT_DES.values() if v_ >= 99.99)
RES17 = [c for c in CON_CORTES if c["conj"] == "Reservas de Pance" and PCT_DES[c["casa"]] < 90]
N_RES = sum(1 for c in CON10 if c["conj"] == "Reservas de Pance")
SIN_N = sum(est10(c)[0] for c in SIN10); SIN_OK = sum(est10(c)[1] for c in SIN10)
P_SIN_HUECO = 100 - pc(SIN_OK, SIN_N)
p = pants[9]
p = re_una(p, r'<h1 class="rev" data-d="240">.*?</h1>',
           f'<h1 class="rev" data-d="240"><span class="res ">{N90} de las {len(CON_CORTES)} casas{UL}</span> con VTI que ya tuvieron cortes conservan la tensión en al menos 9 de cada 10; '
           f'de las otras {len(CON_CORTES) - N90}, {len(RES17)} son de Reservas de Pance</h1>', nombre="casa por casa: título")
p = cambia_svg(p, 0, svg_casa_x_casa())
p = re_una(p, r"Con VTI \(28\)", f"Con VTI ({len(CON10)})", nombre="c×c: seg a")
p = re_una(p, r"Todas \(53\)", f"Todas ({N_CASAS})", nombre="c×c: seg b")
p = re_una(p, r"Sin VTI \(25\)", f"Sin VTI ({len(SIN10)})", nombre="c×c: seg c")
p = re_una(p, r"Casas sin VTI al 30 nov", f"Casas sin VTI al {DIA_FIN} dic", nombre="c×c: panel lab")
p = re_una(p, r'<span class="cnt" data-to="74\.1[^>]*>74.%</span>', cnt(round(P_SIN_HUECO, 3), 0, f"{num(P_SIN_HUECO)}{NB}%", " %"), nombre="c×c: panel big")
p = re_una(p, r"25 casas · 919 cortes entre el 1 jul y el\s30\snov\.", f"{len(SIN10)} casas · {num(SIN_N)} cortes entre el 1{NB}jul y el{NB}{DIA_FIN}{NB}dic.", nombre="c×c: panel n")
p = banda(p, f"Cada línea es un corte: antes de la marca amarilla abundan las naranjas; después casi todas son azules. {N100} de las {len(CON_CORTES)} casas con cortes conservaron la tensión en todos ellos con VTI. "
             f"Los huecos se concentran en Reservas de Pance ({len(RES17)} de sus {N_RES} casas), por los cortes largos de Cali del 4 y 26 dic con la batería baja; "
             f"las {len(SIN10)} casas sin VTI perdieron la tensión en {num(P_SIN_HUECO)} % de sus cortes.")
p = pie(p, f"{N_CASAS} casas del portafolio Sunny, 1 jul–{DIA_FIN} dic 2026; cortes de cualquier duración. Cifras de la derecha: % de cortes sin hueco antes → después de instalar. "
           "Fechas de instalación según el listado del equipo (Casa 12: 26 nov; Casa 300: 1 dic).")
p = nota(p, f"Cada línea vertical es un corte de red de la casa entre el 1 jul y el {DIA_FIN} dic: azul si la casa no perdió la tensión, naranja si la perdió. La marca amarilla es la instalación del VTI y la franja clara posterior es el periodo con VTI. "
            f"A la derecha de cada fila, el porcentaje de cortes sin hueco antes y después de instalar. Al {DIA_FIN} dic hay {len(CON10)} casas con VTI; {len(CON_CORTES)} tuvieron cortes después de instalarlo, {N100} sin ningún hueco, "
            f"{N90} con al menos 90 % sin hueco y {len(CON_CORTES) - N90} por debajo ({len(RES17)} de ellas en Reservas de Pance). Las {len(SIN10)} casas sin VTI (13 de siempre y las cuatro casas nuevas de diciembre sin VTI) "
            f"tienen {num(100 - P_SIN_HUECO)} % de cortes sin hueco. Los interruptores de arriba cambian entre las casas con VTI, todas y las que no lo tienen. Pasa el cursor por una fila para ver el detalle.")
pants[9] = p

# ----------------------------------------------------------------------------------------------
# 12 (nueva). VTI · Lo que no resuelve — los cortes largos de Cali del 4 y 26 dic
# ----------------------------------------------------------------------------------------------
UMBRAL_SOC = 25
CALI_EV = {"a": (VTI["cali"][0], ev4, "4 dic · 05:14", 60), "b": (VTI["cali"][1], ev26, "26 dic · 07:47", 100)}


def txt_sin_tension(s):
    s = round(s)
    if s < 120: return f"{s} s"
    if s < 3600: return f"{round(s / 60)} min"
    mm = round(s / 60)
    return f"{mm // 60} h {mm % 60:02d} min" if mm % 60 else f"{mm // 60} h"


def svg_no_resuelve():
    PX0, PX1, Y0, Y1 = 96.0, 836.0, 456.0, 26.0
    ypx = (Y0 - Y1) / 4                                    # px por hora (eje 0–4 h)
    o = ['<svg viewBox="0 0 860 556" width="860" height="556" xmlns="http://www.w3.org/2000/svg" >']
    for h in range(5):
        y = Y0 - h * ypx
        o.append(ln(PX0, y, PX1, y) + tx(82, y + 8, f"{h} h", 22, "end"))
    o.append(f'<text transform="translate(24 {(Y0 + Y1) / 2:.1f}) rotate(-90)" font-size="22" font-weight="600" fill="#9DF9FF" text-anchor="middle">Tiempo sin tensión en el corte</text>')
    for vista, (ev, evr, etq_, xmax) in CALI_EV.items():
        def X(soc): return PX0 + soc / xmax * (PX1 - PX0)
        o.append(f'<g class="vw fl" data-v="{vista}">')
        o.append(f'<rect x="{PX0}" y="{Y1}" width="{X(UMBRAL_SOC) - PX0:.1f}" height="{Y0 - Y1}" fill="rgba(252,137,59,.09)" rx="0" class="fi" style="--d:0.1s"/>')
        o.append(tx(PX0 + 12, 332.4, f"Batería en {UMBRAL_SOC} %", 21, "start", 600, "var(--orgd)", 'class="fi" style="--d:0.3s"'))
        o.append(tx(PX0 + 12, 358.4, "o menos al empezar", 21, "start", 600, "var(--orgd)", 'class="fi" style="--d:0.3s"'))
        paso = 10 if xmax == 60 else 20
        for v in range(0, xmax + 1, paso):
            o.append(tx(X(v), 490, f"{v} %", 22, "middle"))
        yd = Y0 - evr["dur_max"] / 3600 * ypx
        o.append(f'<line x1="{PX0}" y1="{yd:.1f}" x2="{PX1}" y2="{yd:.1f}" stroke="var(--bess)" stroke-width="2.5" stroke-dasharray="8 7" class="fi" style="--d:0.5s"/>')
        o.append(tx(PX1, yd - 10, f"Duración del corte: {hms(evr['dur_max'])}", 21, "end", 600, "var(--bess)", 'class="fi" style="--d:0.5s"'))
        o.append(tx((PX0 + PX1) / 2, 532, "Carga de la batería (SOC) al empezar el corte", 22, "middle", 600, "var(--ante)"))
        o.append(f'<circle cx="570" cy="300" r="9" fill="var(--org)" stroke="var(--paper)" stroke-width="2"/>' + tx(588, 307, "Perdió la tensión", 20, "start", 400, "var(--ink2)"))
        o.append(f'<circle cx="570" cy="326" r="9" fill="var(--blue)" stroke="var(--paper)" stroke-width="2"/>' + tx(588, 333, "No la perdió en el corte", 20, "start", 400, "var(--ink2)"))
        grupos = {}
        for c in ev["cortes"]:
            if c["soc0"] is None: continue
            grupos.setdefault((c["soc0"], 0 if c["ok"] else 1 + int(c["perc"] // 300)), []).append(c)
        for i, ((soc, _), L) in enumerate(sorted(grupos.items(), key=lambda kv: -len(kv[1]))):
            n = len(L)
            t = sum(c["perc"] for c in L) / n
            cx, cy = X(soc), Y0 - t / 3600 * ypx
            r = 11 + 5.95 * (n - 1) ** 0.5
            perdio = not L[0]["ok"]
            casas = ", ".join(c["casa"].replace("Casa ", "") for c in sorted(L, key=lambda c: int(re.sub(r"\D", "", c["casa"]))))
            quien = f"<b>{n} casas</b>" if n > 1 else "<b>1 casa</b>"
            estado = (f"{'Perdieron' if n > 1 else 'Perdió'} la tensión {txt_sin_tension(t)}" if perdio else "No perdió la tensión en todo el corte" if n == 1 else "No perdieron la tensión en todo el corte")
            tip = f"{quien} · batería {num(soc)} % al empezar<br>{estado}<br><i>Casa{'s' if n > 1 else ''} {casas}</i>"
            o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{"var(--org)" if perdio else "var(--blue)"}" stroke="var(--paper)" stroke-width="3" class="pp hv" style="--d:{0.5 + 0.07 * i:.2f}s" data-tip="{esc_tip(tip)}"/>')
            if n > 1:
                o.append(f'<text x="{cx:.1f}" y="{cy + 7:.1f}" font-size="20" text-anchor="middle" font-weight="700" fill="{"#2A1204" if perdio else "#032B33"}" pointer-events="none">{n}</text>')
        altas = sorted([c for c in ev["cortes"] if not c["ok"] and c["soc0"] is not None and c["soc0"] > UMBRAL_SOC], key=lambda c: -c["soc0"])
        for k, c in enumerate(altas):
            cx, cy = X(c["soc0"]), Y0 - c["perc"] / 3600 * ypx
            lado = ("start", cx + 17, cy - 14) if k % 2 == 0 else ("end", cx - 16, cy - 6)
            o.append(tx(lado[1], lado[2], f"{c['casa']}: {txt_sin_tension(c['perc'])}", 20, lado[0], 600, "var(--ink2)", 'class="fi" style="--d:1.8s"'))
        o.append("</g>")
    o.append("</svg>")
    return "".join(o)


def rango(L, u=""):
    a, b = min(L), max(L)
    return f"{num(a)}{u}" if a == b else f"{num(a)} y {num(b)}{u}"


def fila_otro(o_):
    n = o_["n"]; ps = [round(x) for x in o_["perc"]]
    dur = (f"de {min(ps)} a {max(ps)} s" if min(ps) != max(ps) else f"de {ps[0]} s") if max(ps) < 120 else f"de {txt_sin_tension(min(ps))} a {txt_sin_tension(max(ps))}"
    soc = sorted(o_["soc0"])
    bat = f"batería en {num(soc[0])} %" if soc[0] == soc[-1] else f"batería entre {num(soc[0])} y {num(soc[-1])} %"
    extra = "; inversor cambiado en dic." if o_["casa"] == "Casa 205" else ""
    return f'<div class="rw" style="font-size:20px"><b>{o_["casa"]}</b>{n_cortes(n)} {dur}, {bat}{extra}</div>'


OTROS = VTI["otros"]
N_OTROS = sum(o_["n"] for o_ in OTROS)
altas_all = sorted([(c["casa"], c["perc"], c["soc0"], d_) for d_, ev_ in (("4 dic", VTI["cali"][0]), ("26 dic", VTI["cali"][1])) for c in ev_["cortes"]
                    if not c["ok"] and c["soc0"] is not None and c["soc0"] > UMBRAL_SOC], key=lambda t: -t[2])
PERDIERON_CALI = len(perd4) + len(perd26)
BAJAS_CALI = PERDIERON_CALI - len(altas_all)
SIN13 = ", ".join(n.replace("Casa ", "") for n in ORD_SIN)
NUEVAS_SIN = [c["casa"].replace("Casa ", "") for c in SIN10 if c["casa"] not in ORD_SIN and c["casa"] != "Casa 300"]
dur4, dur26 = hms(ev4["dur_max"]), hms(ev26["dur_max"])
casas_altas = " y ".join(f"{c[0].replace('Casa ', '')}" for c in altas_all)
P_NO_RESUELVE = (
    '<div class="pant" data-sec="VTI"><section class="slide  t-l" data-sec="VTI"><div class="kick rev" data-d="0">VTI · Lo que no resuelve</div>'
    f'<h1 class="rev" data-d="240">Dos cortes largos en Cali <span class="res ">agotaron las baterías{UL}</span> y la tensión se perdió en {PERDIERON_CALI} de 44 casos de casas con VTI</h1>'
    '<div class="content"><div class="wr" id="vz7" data-view="a" style="position:absolute;left:0;top:0;width:1728px;height:608px">'
    '<div class="rev " data-d="360" style="left:0px;top:0px;width:860px;height:44px;display:flex;align-items:center;gap:22px"><div class="seg " role="group">'
    f'<button type="button" class="on" data-set="#vz7|view|a">4 dic</button><button type="button" class="" data-set="#vz7|view|b">26 dic</button></div>'
    '<span style="font-size:21px;color:var(--tx3)">Cada punto es una casa con VTI</span></div>'
    f'<div class="rev " data-d="480" style="left:0px;top:46px;width:860px;height:556px;">{svg_no_resuelve()}</div>'
    '<div class="rev kv" data-d="600" style="left:910px;top:0px;width:818px;height:330px;"><div class="lab" style="margin-bottom:4px">Otros huecos después de instalar el VTI</div>'
    f'<div class="sm" style="margin-bottom:6px">Sin contar los cortes de Cali del 4 y 26 dic: {N_OTROS} cortes en {len(OTROS)} casas.</div>' + "".join(fila_otro(o_) for o_ in OTROS) + '</div>'
    '<div class="rev kv" data-d="720" style="left:910px;top:348px;width:818px;height:258px;"><div class="lab" style="margin-bottom:6px">Por revisar y casas sin VTI</div>'
    f'<div class="rw" style="font-size:20px"><b>Casas {casas_altas}</b>perdieron la tensión el {" y el ".join(sorted({c[3] for c in altas_all}))} ({" y ".join(txt_sin_tension(c[1]) for c in altas_all)}) con la batería en '
    + " y ".join(f"{num(c[2])} %" for c in altas_all) + ': revisar en sitio.</div>'
    f'<div class="rw" style="font-size:20px"><b>{len(SIN10)} casas sin VTI</b>Las 13 de siempre ({SIN13}) y las nuevas {", ".join(NUEVAS_SIN[:-1])} y {NUEVAS_SIN[-1]}.</div></div>'
    '</div></div>'
    f'<div class="band rev" data-d="840"><div class="c"><div class="lab">Qué significa</div><div class="t">El VTI protege la transferencia, no crea reserva. Con la batería en {UMBRAL_SOC} % o menos, '
    f'{BAJAS_CALI} de las {PERDIERON_CALI} casas que perdieron la tensión se quedaron sin ella cuando se agotó la batería; el 26 dic, las 14 casas que empezaron con 36 % o más sostuvieron todo el corte. '
    f'Las otras {len(altas_all)}, con {" y ".join(f"{num(c[2])} %" for c in altas_all)}, hay que revisarlas.</div></div></div>'
    f'<div class="foot"><span class="src">Cortes del 4 dic (05:14, {dur4}) y 26 dic (07:47, {dur26}) en Reservas de Pance (22 casas con VTI) y cortes con hueco posteriores a la instalación, de Metrum en solo lectura. SOC = carga de la batería al empezar el corte.</span>'
    '<span class="pg">Proyecto Sunny · Cierre operativo noviembre 2026 · <b>12</b>/24</span></div></section>'
    f'<aside hidden>Izquierda: las 22 casas con VTI que estaban en cada corte largo de Cali, con un interruptor entre el 4 dic ({dur4}) y el 26 dic ({dur26}). Eje horizontal: carga de la batería al empezar; eje vertical: tiempo que la casa estuvo sin tensión. '
    f'El 4 dic {len(perd4)} casas perdieron la tensión y {len([c for c in perd4 if c["soc0"] <= UMBRAL_SOC])} de ellas empezaron con {UMBRAL_SOC} % o menos; 6 aguantaron todo el corte (dos de ellas, las Casas 99 y 111, con 20 % y 19 %). '
    f'El 26 dic {len(perd26)} casas perdieron la tensión, todas con {num(max(c["soc0"] for c in perd26))} % o menos al empezar; las 14 que empezaron con 36 % o más sostuvieron el corte completo. '
    f'Derecha arriba: los {N_OTROS} cortes con hueco posteriores a la instalación fuera de esos dos cortes. Derecha abajo: pendientes por revisar o confirmar, sin acciones en Metrum.</aside></div>')

# ----------------------------------------------------------------------------------------------
# 13 (plantilla 12). Batería · perfil horario y noches al piso
# ----------------------------------------------------------------------------------------------
BD, BN = BAT["dic"], BAT["nov"]


def hhmm(h):
    mm = int(round(h * 60))
    return f"{mm // 60:02d}:{mm % 60:02d}"


def svg_bat_perfil():
    P, Pn = BD["perfil"], BN["perfil"]
    def X(h): return 78 + 34.667 * (h + 0.5)
    def Y(v): return 472 - v * 4.48
    o = ['<svg viewBox="0 0 1060 556" width="1060" height="556" xmlns="http://www.w3.org/2000/svg" >']
    for v in (0, 25, 50, 75, 100):
        o.append(ln(78, Y(v), 910, Y(v)) + tx(64, Y(v) + 8, str(v), 24, "end"))
    for k in range(9):
        o.append(tx(78 + 104 * k, 508, f"{3 * k:02d}:00", 22, "middle"))
    arriba = " L".join(f"{X(r['h']):.1f},{Y(r['p90']):.1f}" for r in P)
    abajo = " L".join(f"{X(r['h']):.1f},{Y(r['p10']):.1f}" for r in reversed(P))
    o.append(f'<path d="M{arriba} L{abajo} Z" stroke="none" stroke-width="0" fill="var(--blue3)" stroke-linejoin="round" stroke-linecap="round" class="fi" style="--d:0.3s" opacity=".75"/>')
    o.append(f'<line x1="78" y1="{Y(21):.1f}" x2="910" y2="{Y(21):.1f}" stroke="var(--org)" stroke-width="3" stroke-dasharray="10 8" />' + tx(922, Y(21) + 8, "Piso 21 %", 23, "start", 700, "var(--orgd)"))
    o.append(f'<line x1="78" y1="{Y(99.5):.1f}" x2="910" y2="{Y(99.5):.1f}" stroke="var(--gris)" stroke-width="2" stroke-dasharray="4 8" />' + tx(922, Y(99.5) + 8, "Llena", 23, "start", 600, "var(--mut)"))
    lin_n = " L".join(f"{X(r['h']):.1f},{Y(r['media']):.1f}" for r in Pn)
    o.append(f'<path d="M{lin_n}" stroke="var(--gris)" stroke-width="3" fill="none" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="3 9" class="fi" style="--d:0.5s"/>')
    lin_d = " L".join(f"{X(r['h']):.1f},{Y(r['media']):.1f}" for r in P)
    o.append(f'<path d="M{lin_d}" stroke="var(--blue)" stroke-width="5" fill="none" stroke-linejoin="round" stroke-linecap="round" class="dr" style="--d:0.3s" pathLength="1"/>')
    yd, yn = Y(P[-1]["media"]) + 8, Y(Pn[-1]["media"]) + 8
    if abs(yd - yn) < 28: yn = yd + 28 if yn >= yd else yd - 28
    o.append(tx(922, yd, "Dic", 26, "start", 700, "var(--blue)") + tx(922, yn, "Nov", 24, "start", 600, "var(--mut)"))
    for r, rn in zip(P, Pn):
        tip = f"<b>{r['h']:02d}:00</b><br>Diciembre: {num(r['media'])} % · Noviembre: {num(rn['media'])} %<br><i>Entre casas (p10 a p90): {num(r['p10'])} a {num(r['p90'])} %</i>"
        o.append(f'<rect x="{78 + 34.667 * r["h"]:.1f}" y="24" width="34.7" height="448" fill="transparent" rx="0" class="hv" style="filter:none" data-tip="{esc_tip(tip)}"/>')
    rmax = max(P, key=lambda r: r["media"]); rmin = min(P, key=lambda r: r["media"])
    o.append(f'<circle cx="{X(rmax["h"]):.1f}" cy="{Y(rmax["media"]):.1f}" r="9" fill="var(--blue)" stroke="var(--paper)" stroke-width="3" pointer-events="none" class="pp" style="--d:1.5s"/>')
    o.append(tx(X(rmax["h"]), Y(rmax["media"]) - 20, f"{num(rmax['media'])}{NB}% a las {rmax['h']:02d}:00", 25, "middle", 700, "var(--ink)", 'pointer-events="none" class="fi" style="--d:1.6s"'))
    o.append(f'<circle cx="{X(rmin["h"]):.1f}" cy="{Y(rmin["media"]):.1f}" r="9" fill="var(--blue)" stroke="var(--paper)" stroke-width="3" pointer-events="none" class="pp" style="--d:1.7s"/>')
    o.append(f'<line x1="{X(rmin["h"]):.1f}" y1="{Y(rmin["media"]) + 10:.1f}" x2="{X(rmin["h"]):.1f}" y2="{Y(rmin["media"]) + 30:.1f}" stroke="var(--ink)" stroke-width="1.5" pointer-events="none"/>')
    o.append(tx(X(rmin["h"]), Y(rmin["media"]) + 56, f"{num(rmin['media'])}{NB}% a las {rmin['h']:02d}:00", 25, "middle", 700, "var(--ink)", 'pointer-events="none" class="fi" style="--d:1.8s"'))
    o.append(tx(78, 548, "Promedio horario de las baterías; banda = percentiles 10 a 90 entre casas", 21, "start", 400, "var(--mut)"))
    o.append("</svg>")
    return "".join(o), rmax, rmin


def svg_bat_histo():
    GR = [("100 % de las noches", "var(--org)", "100 % de las noches en el piso"), ("80–99 %", "#F6B27A", "80–99 % de las noches en el piso"),
          ("50–79 %", "var(--blue2)", "50–79 % de las noches en el piso"), ("Menos de 50 %", "var(--blue)", "Menos de 50 % de las noches en el piso")]
    o = ['<svg viewBox="0 0 600 370" width="600" height="370" xmlns="http://www.w3.org/2000/svg" >']
    for fila, (mes, H) in enumerate((("Nov", BN["histo"]), ("Dic", BD["histo"]))):
        y = 40 + 130 * fila
        o.append(tx(0, y + 46, mes, 27, "start", 700, "var(--ink)", 'class="fi" style="--d:0.1s"' if False else ""))
        x = 61.0
        N = H["n"]
        for k, (n, (_, col, desc)) in enumerate(zip(H["b"], GR)):
            w = n / N * 528 - 2
            tip = f"<b>{mes}</b> · {desc}<br>{n} de {N} casas"
            o.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="74" fill="{col}" rx="5" class="bx hv" style="--d:{0.2 + 0.1 * k + 0.3 * fila:.1f}s" data-tip="{esc_tip(tip)}"/>')
            if w >= 34:
                o.append(tx(x + w / 2, y + 47, str(n), 28, "middle", 700, "#022E40", f'pointer-events="none" class="fi" style="--d:{0.8 + 0.3 * fila:.1f}s"'))
            x += w + 2
        o.append(tx(60, y + 104, f"{N} casas", 21, "start", 400, "var(--mut)"))
    for (x_, y_, col, txt) in ((60, 304, "var(--org)", "100 % de las noches"), (310, 304, "#F6B27A", "80–99 %"), (60, 338, "var(--blue2)", "50–79 %"), (310, 338, "var(--blue)", "Menos de 50 %")):
        o.append(f'<rect x="{x_}" y="{y_}" width="22" height="22" fill="{col}" rx="5" />' + tx(x_ + 30, y_ + 19, txt, 21, "start", 400, "var(--ink2)"))
    o.append("</svg>")
    return "".join(o)


svg_perfil, RMAX, RMIN = svg_bat_perfil()
N80D = BD["histo"]["b"][0] + BD["histo"]["b"][1]
N80N = BN["histo"]["b"][0] + BN["histo"]["b"][1]
p = pants[11]
p = re_una(p, r'<h1 class="rev" data-d="240">.*?</h1>',
           f'<h1 class="rev" data-d="240">La batería se llena a las {hhmm(BD["h_llena"])} y <span class="res ">llega al piso a medianoche{UL}</span>: {num(round(BD["p_piso"] / 10))} de cada 10 noches terminan en 21{NB}% o menos</h1>', nombre="batería: título")
p = cambia_svg(p, 0, svg_perfil)
p = cambia_svg(p, 1, svg_bat_histo())
p = re_una(p, r'<div style="font-size:24px;line-height:1\.35;margin-top:6px">.*?</div></div></div></div><div class="band rev"',
           f'<div style="font-size:24px;line-height:1.35;margin-top:6px">\n<div><b>{BD["histo"]["llena70"]} de {BD["histo"]["n"]}</b> casas llenan la batería en 70{NB}% de los días o más ({BN["histo"]["llena70"]} de {BN["histo"]["n"]} en noviembre).</div>\n'
           f'<div style="margin-top:6px">Hora mediana en que llega al 100{NB}%: <b>{hhmm(BD["h_llena"])}</b> (nov {hhmm(BN["h_llena"])}).</div>\n'
           f'<div style="margin-top:6px">Hora mediana en que llega al piso: <b>{hhmm(BD["h_piso"])}</b> (nov {hhmm(BN["h_piso"])}).</div></div></div></div><div class="band rev"', nombre="batería: texto derecho")
p = banda(p, f"La batería está desfasada del consumo: se llena al mediodía y no alcanza para la noche. {N80D} de {BD['histo']['n']} casas llegan al piso en 80 % de las noches o más (en noviembre, {N80N} de {BN['histo']['n']}).")
p = pie(p, f"SOC de los inversores cada 15 min. Llena: SOC de 99,5 % o más. Piso: SOC de 21 % o menos. Noche: 18:00–06:00 ({num(BD['noches'])} noches con datos en diciembre, {num(BN['noches'])} en noviembre).")
p = nota(p, f"SOC promedio horario de las baterías: mínimo {num(RMIN['media'], 1)} % a las {RMIN['h']:02d}:00 (noviembre {num(min(r['media'] for r in BN['perfil']), 1)} %) y máximo {num(RMAX['media'], 1)} % a las {RMAX['h']:02d}:00. "
            f"La banda azul es la dispersión entre casas (percentiles 10 a 90). Septiembre: 75,5 % de noches al piso; octubre 60,5 %; noviembre {num(BN['p_piso'], 1)} %; diciembre {num(BD['p_piso'], 1)} %. "
            "Pasa el cursor sobre la curva para leer cada hora.")
pants[11] = p

# ----------------------------------------------------------------------------------------------
# 14 (plantilla 13). Generación · cascada meta → generación real y mayores brechas
# ----------------------------------------------------------------------------------------------
GD_ = GEN["dic58"]
CAT_ = GD_["cat"]
FACT_DIC = {"cali": 0.9354, "costa": 0.9573}          # factor del mes: dic (Cali 1188 / costa 1323 kWh/kWp·año)
PAT_ = {"CALI": 1188.0}
meta_anual = sum(c["kwp"] * c["dias"] * PAT_.get(c["ciudad"], 1323.0) / 365 for c in CASAS.values())
pct_anual = 100 * AGG["gen"] / meta_anual
n_llena, k_llena = CAT_["llena"]; n_aus, k_aus = CAT_["ausencia"]; n_otras, k_otras = CAT_["otras"]; n_sobre, k_sobre = CAT_["sobre"]
brecha_b = k_llena + k_aus + k_otras
n_bajo = n_llena + n_aus + n_otras
share_llena = 100 * k_llena / brecha_b
assert 45 <= share_llena <= 55, share_llena
D93 = next(x for x in GD_["det"] if x["casa"] == "Casa 93p")
DIA93 = DATA["dic58"]["casas"]["Casa 93p"]


def svg_cascada():
    base, top = 23000.0, 29000.0
    def Y(v): return 472 - (v - base) / (top - base) * 432
    o = ['<svg viewBox="0 0 1060 580" width="1060" height="580" xmlns="http://www.w3.org/2000/svg" >']
    for k in range(7):
        v = base + 1000 * k
        o.append(ln(108, Y(v), 1040, Y(v)) + tx(96, Y(v) + 8, num(v), 22, "end"))
    o.append(tx(38, 24, f"kWh · el eje vertical empieza en {num(base)}", 21, "start", 600))
    pasos = [("meta", AGG["meta"], "#9DF9FF", ["Meta del mes"], "Meta del mes"),
             ("llena", -k_llena, "var(--org)", ["Recorte por", "batería llena", f"({n_llena} casas)"], f"Recorte por batería llena ({n_llena} casas)"),
             ("aus", -k_aus, "var(--org)", ["Posible", "ausencia", f"({n_aus} casas)"], f"Posible ausencia ({n_aus} casas)"),
             ("otras", -k_otras, "var(--org)", ["Otras bajo", "su meta", f"({n_otras} casas)"], f"Otras bajo su meta ({n_otras} casas)"),
             ("sobre", k_sobre, "var(--com)", ["Casas sobre", "su meta", f"({n_sobre} casas)"], f"Casas sobre su meta ({n_sobre} casas)"),
             ("real", AGG["gen"], "var(--blue)", ["Generación", "real"], "Generación real")]
    nivel = 0.0
    for i, (clave, v, col, rot, titulo) in enumerate(pasos):
        x = 137.5 + 155.3 * i; w = 96.3
        if clave in ("meta", "real"):
            y0, y1 = Y(v), Y(base); fin = v
        else:
            a, b = nivel, nivel + v
            y0, y1 = Y(max(a, b)), Y(min(a, b)); fin = b
        h = y1 - y0
        tip = f"<b>{titulo}</b><br>" + (f"{num(v)} kWh" if clave in ("meta", "real") else f"{con_signo(v)} kWh")
        cls = "by hv"
        o.append(f'<rect x="{x:.1f}" y="{y0:.1f}" width="{w}" height="{h:.1f}" fill="{col}" rx="5" class="{cls}" style="--d:{0.2 + 0.2 * i:.1f}s" data-tip="{esc_tip(tip)}"/>')
        etiqueta = num(v) if clave in ("meta", "real") else con_signo(v)
        o.append(tx(x + w / 2, y0 - 12, etiqueta, 27, "middle", 700, "var(--ink)", f'class="fi" style="--d:{0.7 + 0.2 * i:.1f}s"'))
        if clave != "real":
            yf = Y(fin)
            o.append(f'<line x1="{x + w:.1f}" y1="{yf:.1f}" x2="{x + 155.3:.1f}" y2="{yf:.1f}" stroke="var(--mut)" stroke-width="1.5" stroke-dasharray="4 5" class="fi" style="--d:{0.7 + 0.2 * i:.1f}s"/>')
        for j, t_ in enumerate(rot):
            o.append(tx(x + w / 2, 506 + 27 * j, t_, 22, "middle", 600 if j == 0 else 400, "var(--ink)" if j == 0 else "var(--mut)"))
        nivel = fin
    assert abs(nivel - AGG["gen"]) < 1, (nivel, AGG["gen"])
    o.append(f'<line x1="108" y1="{Y(base):.1f}" x2="1040" y2="{Y(base):.1f}" stroke="var(--rule)" stroke-width="2" />')
    o.append("</svg>")
    return "".join(o)


p = pants[12]
ic_t = re.findall(r'<svg class="mal".*?</svg>', p, re.S)
ICO_T, ICO_N = ic_t[0], ic_t[2]
filas = []
for x in sorted(GD_["det"], key=lambda r: -r["b"])[:8]:
    ico = ICO_T if x["aus"] else ""
    filas.append(f'<tr><td>{x["casa"]}{ico}</td><td>{num(x["b"])}</td><td>{x["dias_llena"]}/{x["dias"]}</td><td>{num(x["cons_kwp"], 2)}</td></tr>')
tabla = ('<table class="t"><tr><th>Casa</th><th>Brecha kWh</th><th>Días llena</th><th>kWh/kWp·día</th></tr>' + "".join(filas) + "</table>")
p = re_una(p, r'<table class="t">.*?</table>', tabla, nombre="cascada: tabla")
p = cambia_svg(p, 0, svg_cascada())
p = re_una(p, r'<h1 class="rev" data-d="240">.*?</h1>',
           f'<h1 class="rev" data-d="240">Generación al {num(g_pct, 1)}{NB}% de la meta ({num(NOV["pct"], 1)}{NB}% en noviembre): <span class="res ">la mitad de los kWh que faltan{UL}</span> están en casas con batería llena</h1>', nombre="cascada: título")
p = re_una(p, r'<div class="note" style="margin-top:8px">.*?</div>',
           f'<div class="note" style="margin-top:8px">{ICO_N} posible ausencia (3 días seguidos o más con consumo bajo la mitad de su mediana).</div>'
           '<div class="note" style="margin-top:6px"><b>Casa 93p:</b> desde el 8 dic su consumo registrado bajó de unos 25 a 0,6 kWh/día; pasa a revisión.</div>', nombre="cascada: nota")
p = banda(p, f"Con cero inyección, lo que una batería llena no recibe se recorta: {num(k_llena)} kWh ({num(100 * k_llena / AGG['meta'], 1)}{NB}% de la meta) en {n_llena} casas, "
             f"{num(D93['b'])} de ellos de la Casa 93p, que se revisa aparte. Otros {num(k_aus)} kWh son las {n_aus} casas con posible ausencia.")
p = pie(p, f"Meta = kWp × yield patrón × factor del mes ÷ 365 por día con dato (dic: Cali {num(FACT_DIC['cali'], 4)}, costa {num(FACT_DIC['costa'], 4)}). Con el patrón anual, {num(pct_anual, 1)}{NB}%. "
           f"Batería llena = SOC al 100{NB}% en 70{NB}% de los días o más.")
dmin = min(DATA["dic58"]["diaria"], key=lambda r: r[1]); dmax = max(DATA["dic58"]["diaria"], key=lambda r: r[1])
dmed = sum(r[1] for r in DATA["dic58"]["diaria"]) / len(DATA["dic58"]["diaria"])
p = nota(p, f"Corte: 1 al 27 dic. Brecha bruta {num(brecha_b)} kWh en {n_bajo} casas bajo su meta; {n_sobre} casas la superan y aportan {num(k_sobre)} kWh. Generación diaria del portafolio (58 casas): media {num(dmed)} kWh, "
            f"mínimo {num(dmin[1])} el {int(dmin[0][-2:])} dic y máximo {num(dmax[1])} el {int(dmax[0][-2:])} dic. Casa 93p: generación de {num(DATA['dic58']['casas']['Casa 93p']['gen'])} kWh en el mes frente a una meta de "
            f"{num(DATA['dic58']['casas']['Casa 93p']['meta'])}; del 9 al 16 dic, 1,5 a 2,8 kWh/día, y desde el 18 dic unos 0,6 kWh/día, igual a su demanda registrada. Cada barra de la cascada muestra su valor al pasar el cursor.")
pants[12] = p

# ----------------------------------------------------------------------------------------------
# 15 (plantilla 14). Generación · dispersión consumo por kWp vs % del patrón
# ----------------------------------------------------------------------------------------------
PTS = GEN["dic58"]["pts"]
CORR_D, CORR_N = GEN["dic58"]["corr"], GEN["nov53"]["corr"]
BAND = GEN["dic58"]["bandas"]
cabeza = una(cabeza, '#disp[data-liv="0"] [data-m="LIVOLTEK"]{opacity:.05;pointer-events:none}',
             '#disp[data-liv="0"] [data-m="LIVOLTEK"]{opacity:.05;pointer-events:none}\n#disp[data-hua="0"] [data-m="HUAWEI"]{opacity:.05;pointer-events:none}', nombre="css Huawei")
COL_M = {"Deye": "var(--blue)", "Livoltek": "var(--solar)", "Huawei": "var(--com)", "Sin dato": "var(--gris)"}
DM_ = {"Deye": "DEYE", "Livoltek": "LIVOLTEK", "Huawei": "HUAWEI", "Sin dato": "SINDATO"}
XMAX = 10.0


def XS(v): return 86 + 95.0 * min(v, XMAX)
def YS(v): return 462.4 - (v - 20) * (396.4 / 120)


def svg_dispersion():
    o = ['<svg viewBox="0 0 1060 580" width="1060" height="580" xmlns="http://www.w3.org/2000/svg" >']
    for v in range(20, 141, 20):
        o.append(ln(86, YS(v), 1036, YS(v)) + tx(72, YS(v) + 8, str(v), 23, "end"))
    for v in range(0, 11):
        o.append(tx(XS(v), 536, str(v), 23, "middle"))
    o.append(f'<line x1="86" y1="{YS(100):.1f}" x2="1036" y2="{YS(100):.1f}" stroke="var(--solar)" stroke-width="2.5" stroke-dasharray="10 8" />' + tx(96, YS(100) - 10, "Meta 100 %", 22, "start", 700, "var(--solar)"))
    o.append(f'<line x1="86" y1="{YS(90):.1f}" x2="1036" y2="{YS(90):.1f}" stroke="var(--gris)" stroke-width="2" stroke-dasharray="4 7" />' + tx(96, YS(90) + 24, "Alerta 90 %", 21, "start", 400, "var(--mut)"))
    o.append(tx(561, 566, "Consumo diario por kWp instalado (kWh/kWp·día)", 24, "middle", 600, "var(--ink2)"))
    o.append(f'<text transform="translate(26,{(YS(20) + YS(140)) / 2:.1f}) rotate(-90)" font-size="24" text-anchor="middle" font-weight="600" fill="var(--ink2)">% del patrón mensual</text>')
    fuera = None
    puestos = []
    for i, c in enumerate(sorted(PTS, key=lambda c: c["casa"])):
        x, y = c["x"], c["y"]
        if x > XMAX:
            fuera = c
            continue
        cx, cy = XS(x), YS(y)
        tip = f"<b>{c['casa']}</b> · {c['marca']}<br>Consumo: {num(x, 2)} kWh/kWp·día<br>Generación: {num(y, 1)} % del patrón<br>" + ("<i>Posible ausencia</i>" if c["aus"] else "")
        att = f'class="pp hv" style="--d:{0.3 + 0.1 * (i % 2):.1f}s" data-m="{DM_[c["marca"]]}" data-tip="{esc_tip(tip)}"'
        if c["aus"]:
            o.append(f'<path d="M{cx:.1f} {cy - 15:.1f} L{cx + 15:.1f} {cy:.1f} L{cx:.1f} {cy + 15:.1f} L{cx - 15:.1f} {cy:.1f} Z" fill="{COL_M[c["marca"]]}" stroke="var(--card)" stroke-width="3" stroke-linejoin="round" {att}/>')
        else:
            o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="10" fill="{COL_M[c["marca"]]}" stroke="var(--card)" stroke-width="3" {att}/>')
        puestos.append((c["casa"], cx, cy, y))
    # etiquetas: las más bajas (menos de 75 %) y las tres más altas, con anti-solape sencillo
    bajas = [p_ for p_ in puestos if p_[3] < 75]
    altas = sorted(puestos, key=lambda t_: -t_[3])[:3]
    ocupado = [(cx - 14, cy - 14, cx + 14, cy + 14) for _, cx, cy, _ in puestos]
    def choca(r, lista): return any(not (r[2] < s[0] or r[0] > s[2] or r[3] < s[1] or r[1] > s[3]) for s in lista)
    for nombre, cx, cy, y in sorted(bajas + altas, key=lambda t_: t_[3]):
        w = 12.5 * len(nombre) + 6
        for dx, anc, dy in ((16, "start", 7), (-16, "end", 7), (16, "start", -16), (-16, "end", -16), (16, "start", 30), (-16, "end", 30)):
            xl = cx + dx if anc == "start" else cx + dx - w
            r = (xl, cy + dy - 22, xl + w, cy + dy + 4)
            if r[0] > 90 and r[2] < 1040 and not choca(r, ocupado):
                ocupado.append(r)
                o.append(tx(cx + dx, cy + dy, nombre, 22, anc, 700, "var(--ink)", 'pointer-events="none" class="fi" style="--d:1.4s"'))
                break
    if fuera:
        cy = YS(fuera["y"])
        tip = f"<b>{fuera['casa']}</b> · {fuera['marca']}<br>Consumo: {num(fuera['x'], 2)} kWh/kWp·día (fuera de escala)<br>Generación: {num(fuera['y'], 1)} % del patrón<br>"
        o.append(f'<circle cx="1028" cy="{cy:.1f}" r="10" fill="{COL_M[fuera["marca"]]}" stroke="var(--card)" stroke-width="3" class="pp hv" style="--d:0.4s" data-m="{DM_[fuera["marca"]]}" data-tip="{esc_tip(tip)}"/>')
        o.append(tx(1028, cy + 42, f"{fuera['casa']}: {num(fuera['x'], 1)} (fuera de escala)", 22, "end", 700, "var(--ink)", 'pointer-events="none"'))
        o.append(tx(1028, cy + 68, f"consumo real: {num(fuera['cons_dia'])} kWh/día con {num(fuera['kwp'], 2)} kWp", 19, "end", 400, "var(--ink2)", 'pointer-events="none"'))
    # leyenda
    x_ = 94
    for m, clave, w_ in (("Deye", "deye", 110), ("Livoltek", "liv", 140), ("Huawei", "hua", 130)):
        o.append(f'<g class="lgd" data-flip="#disp|{clave}" style="cursor:pointer"><rect x="{x_}" y="6" width="{w_}" height="38" fill="transparent" rx="0" /><circle cx="{x_ + 20}" cy="26" r="9" fill="{COL_M[m]}" stroke="var(--card)" stroke-width="2" />'
                 + tx(x_ + 38, 34, m, 22, "start", 600, "var(--ink2)") + "</g>")
        x_ += w_ + 2
    o.append(f'<circle cx="{x_ + 20}" cy="26" r="9" fill="var(--gris)" stroke="var(--card)" stroke-width="2" />' + tx(x_ + 38, 34, "Sin dato", 22, "start", 600, "var(--ink2)"))
    x_ += 150
    o.append(f'<path d="M{x_ + 14} 12 L{x_ + 28} 26 L{x_ + 14} 40 L{x_} 26 Z" fill="var(--gris)" stroke="var(--card)" stroke-width="2" stroke-linejoin="round"/>' + tx(x_ + 40, 34, "posible ausencia", 22, "start", 600, "var(--ink2)"))
    o.append(tx(1036, 36, f"r = {con_signo(CORR_D['consumo'], 2)}", 28, "end", 700, "var(--ink)"))
    o.append("</svg>")
    return "".join(o)


p = pants[13]
# gráfica
p = re_una(p, r'<div id="disp" data-deye="1" data-liv="1">.*?</svg></div>', f'<div id="disp" data-deye="1" data-liv="1" data-hua="1">{svg_dispersion()}</div>', nombre="dispersión: svg")
# tablas
filas_b = "".join(f'<tr><td>{b["et"]}</td><td>{b["n"]}</td><td>{num(b["pct"], 1)}{NB}%</td><td>{num(b["llena"])}{NB}%</td></tr>' for b in BAND)
tab_b = f'<table class="t"><tr><th>kWh/kWp·día</th><th>Casas</th><th>% patrón</th><th>Días llena</th></tr>{filas_b}</table>'
p = re_una(p, r'<table class="t"><tr><th>kWh/kWp·día</th>.*?</table>', tab_b, nombre="dispersión: tabla por consumo")
tab_c = ('<table class="t"><tr><th></th><th>Nov</th><th>Dic</th></tr>\n'
         f'<tr><td>Consumo por kWp</td><td>{con_signo(CORR_N["consumo"], 2)}</td><td>{con_signo(CORR_D["consumo"], 2)}</td></tr>\n'
         f'<tr><td>SOC promedio</td><td>{con_signo(CORR_N["soc"], 2)}</td><td>{con_signo(CORR_D["soc"], 2)}</td></tr>\n'
         f'<tr><td>Días con batería llena</td><td>{con_signo(CORR_N["llena"], 2)}</td><td>{con_signo(CORR_D["llena"], 2)}</td></tr></table>')
p = re_una(p, r'<table class="t"><tr><th></th><th>Oct</th><th>Nov</th></tr>.*?</table>', tab_c, nombre="dispersión: tabla Pearson")
# título
b_ = {b["et"]: b for b in BAND}
p = re_una(p, r'<h1 class="rev" data-d="240">.*?</h1>',
           f'<h1 class="rev" data-d="240">El desempeño <span class="res ">sube con el consumo{UL}</span>: {num(b_["2,5 a 3,5"]["pct"])}{NB}% del patrón en casas que consumen de 2,5 a 3,5 kWh/kWp·día y {num(b_["Más de 4,5"]["pct"])}{NB}% en las de más de 4,5</h1>', nombre="dispersión: título")
# banda y pie
C101 = CASAS["Casa 101"]; C93 = CASAS["Casa 93p"]
mar = GEN["dic58"]["marcas"]
n_hua = sum(1 for c in PTS if c["marca"] == "Huawei")
p = banda(p, f"El desempeño sigue al consumo, no a la marca: Deye y Livoltek quedan en {num(mar['Deye'])} % y {num(mar['Livoltek'])} % de la meta, y Huawei en {num(mar['Huawei'])} % con solo {n_hua} casas, una de ellas con posible ausencia. "
             f"La Casa 93p va aparte ({num(C93['pct'])} % del patrón: desde el 8 dic casi no registra consumo). La Casa 101 sale de escala: consume {num(C101['cons_dia'])} kWh/día con {num(C101['kwp'], 2)} kWp "
             f"({num(C101['consumo'] / C101['diseno'], 1)} veces su diseño) y genera {num(C101['pct'])} % del patrón. Sin ella, r = {con_signo(CORR_D['sin101'], 2)}.")
p = pie(p, f"% del patrón = generación ÷ meta del mes. Cada punto es una casa; rombo = posible ausencia; clic en la marca de la leyenda para filtrar. "
           f"Casa 101 en el borde por estar fuera de escala; sin ella, r = {con_signo(CORR_D['sin101'], 2)}.")
bajas75 = sorted([c for c in PTS if c["y"] < 75], key=lambda c: c["y"])
def det_(c):
    ex = "posible ausencia" if c["aus"] else f"batería llena el {num(c['llena'])} % de los días, consumo {num(c['x'], 1)} kWh/kWp·día"
    return f"{c['casa']} ({num(c['y'])} %, {ex})"
cc = GEN["dic58"]["ciudades"]
p = nota(p, f"{len(bajas75)} casas bajo 75 % del patrón: " + "; ".join(det_(c) for c in bajas75) + ". Generación ÷ meta por ciudad: "
            + ", ".join(f"{k.capitalize()} {num(v)} %" for k, v in cc.items()) + ". La meta de cada ciudad usa su propio patrón y su factor del mes (en la costa el factor de diciembre, 0,9573, es mayor que el de noviembre, 0,8561, por eso su % baja frente a noviembre). "
            "Haz clic en «Deye», «Livoltek» o «Huawei» dentro de la gráfica para filtrar por marca.")
pants[13] = p

# ----------------------------------------------------------------------------------------------
# 16 (plantilla 15). Mantenimiento · impacto en el rendimiento descontando el clima (datos al 27 dic)
# ----------------------------------------------------------------------------------------------
IMP = json.loads((Path(__file__).resolve().parent / "datos" / "impacto_mantenimiento_dic.json").read_text(encoding="utf8"))
IZ, IC_ = IMP["zonas"], IMP["casas"]
MESES_ = {11: "nov", 12: "dic"}


def fecha_corta(iso):
    d = dt.date.fromisoformat(iso)
    return f"{d.day} {MESES_[d.month]}"


def XI(v): return 500 + 11.9 * v


def svg_impacto():
    o = ['<svg viewBox="0 0 1000 580" width="1000" height="580" xmlns="http://www.w3.org/2000/svg" >']
    for v in (-20, -10, 0, 10, 20, 30, 40):
        col, w_ = ("var(--ink2)", 2.5) if v == 0 else ("var(--rule)", 1.5)
        o.append(f'<line x1="{XI(v):.1f}" y1="6" x2="{XI(v):.1f}" y2="516" stroke="{col}" stroke-width="{w_}" />' + tx(XI(v), 546, ("+" if v > 0 else MENOS if v < 0 else "") + str(abs(v)), 23, "middle"))
    o.append(tx(980, 574, "% de cambio del rendimiento por kWh/m², después frente a antes", 21, "end"))
    carriles = [("CALI", "Cali", "var(--blue)", 6, 226, 116, [116, 141, 91, 166], True),
                ("TURBACO", "Turbaco", "var(--org)", 226, 396, 311, [311, 336, 286, 361], True),
                ("BARRANQUILLA", "Barranquilla", "var(--com)", 396, 516, 456, [456, 481, 431], False)]
    for ciudad, nombre, col, y0, y1, yc, filas, con_ic in carriles:
        z = IZ[ciudad]
        o.append(f'<line x1="0" y1="{y1}" x2="1000" y2="{y1}" stroke="var(--rule)" stroke-width="1.5" />')
        o.append(tx(0, yc - 4, nombre, 31, "start", 700, col) + tx(0, yc + 26, f"{z['con_datos']} de {z['ejecutadas']} casas", 22, "start", 400, "var(--mut)"))
        top_, bot_ = y0 + 8, y1 - 12
        if con_ic and "ic" in z:
            a, b = XI(z["ic"][0]), XI(z["ic"][1])
            o.append(f'<rect x="{a:.1f}" y="{top_}" width="{b - a:.1f}" height="{bot_ - top_ - 4 if ciudad == "CALI" else bot_ - top_}" fill="rgba(253,228,82,.11)" rx="6" class="fi" style="--d:.5s" />')
        xm = XI(z["d_pr_med"])
        ic_txt = f"<br><i>intervalo del 95 %: {con_signo(z['ic'][0], 1)} % a {con_signo(z['ic'][1], 1)} %</i>" if "ic" in z else "<br><i>pocas casas: sin intervalo</i>"
        tip = f"<b>{nombre}: mediana {con_signo(z['d_pr_med'], 1)} %</b><br>{z['mejoran']} de {z['con_datos']} casas mejoran{ic_txt}"
        ya, yb = top_ + 4, bot_ - 2
        o.append(f'<line x1="{xm:.1f}" y1="{ya}" x2="{xm:.1f}" y2="{yb}" stroke="var(--solar)" stroke-width="4.5" stroke-linecap="round" class="fi hv" style="--d:.6s" data-tip="{esc_tip(tip)}"/>')
        o.append(tx(xm + 12, ya + 18, f"mediana {con_signo(z['d_pr_med'], 1)} %", 24, "start", 700, "var(--solar)", 'class="fi" style="--d:.8s"'))
        usado = {f: [] for f in filas}
        for k, (c, r) in enumerate(sorted(((c, r) for c, r in IC_.items() if r["ciudad"] == ciudad), key=lambda t_: t_[1]["d_pr"])):
            x = XI(r["d_pr"] * 100)
            fila = next((f for f in filas if all(abs(x - u) >= 23 for u in usado[f])), filas[-1])
            usado[fila].append(x)
            t_ = (f"<b>{c}</b> · visita {fecha_corta(r['fecha'])}<br>{con_signo(r['d_pr'] * 100, 1)} % el rendimiento por kWh/m²<br>"
                  f"<i>{r['n_ant']} {'día' if r['n_ant'] == 1 else 'días'} antes y {r['n_des']} después sin batería llena · irradiación {con_signo(r['d_ghi'] * 100, 1)} %</i>")
            o.append(f'<circle cx="{x:.1f}" cy="{fila}.0" r="11" fill="{col}" fill-opacity=".88" stroke="var(--paper)" stroke-width="2" class="pp hv" style="--d:{0.3 + 0.1 * (k // 5):.1f}s" data-tip="{esc_tip(t_)}"/>')
    o.append("</svg>")
    return "".join(o)


def fila_z(nombre, ciudad):
    z = IZ[ciudad]
    return (f'<tr><td>{nombre}</td><td>{z["con_datos"]} de {z["ejecutadas"]}</td><td>{con_signo(z["d_ghi"], 1)}{NB}%</td><td>{con_signo(z["d_yield"], 1)}{NB}%</td>'
            f'<td><b>{con_signo(z["d_pr_med"], 1)}{NB}%</b></td><td>{z["mejoran"]} de {z["con_datos"]}</td></tr>')


p = pants[14]
TT = IMP["total"]
tab_i = ('<table class="t"><tr><th>Zona</th><th>Casas</th><th>Irradiación</th><th>Rend. bruto</th><th>Corregido</th><th>Mejoran</th></tr>'
         + fila_z("Cali", "CALI") + fila_z("Turbaco", "TURBACO") + fila_z("Barranquilla", "BARRANQUILLA")
         + f'<tr class="tot"><td>Total</td><td>{TT["con_datos"]} de {IMP["ejecutadas"]}</td><td></td><td></td><td>{con_signo(TT["d_pr_med"], 1)}{NB}%</td><td>{TT["mejoran"]} de {TT["con_datos"]}</td></tr></table>')
p = re_una(p, r'<table class="t"><tr><th>Zona</th>.*?</table>', tab_i, nombre="impacto: tabla")
p = cambia_svg(p, 0, svg_impacto())
zc, zt, zb = IZ["CALI"], IZ["TURBACO"], IZ["BARRANQUILLA"]
lo_c, hi_c = round(zc["sens_14_todos"]["med"]), round(zc["d_pr_med"])
p = re_una(p, r'<h1 class="rev" data-d="240">.*?</h1>',
           f'<h1 class="rev" data-d="240">Descontado el clima, el rendimiento sube <span class="res ">entre {lo_c} y {hi_c}{NB}%{UL}</span> en Cali tras el mantenimiento; en Turbaco no se ve cambio y en Barranquilla son pocas casas</h1>', nombre="impacto: título")
p = re_una(p, r'(?<=Casas sin mantenimiento</div>).*?(?=</div></div></div><div class="band)',
           f'En Turbaco ({zt["ctrl_n"]}) y Barranquilla ({zb["ctrl_n"]}) quedaron casas sin intervenir: en las mismas fechas su cambio fue <b>{con_signo(zt["ctrl_med"], 1)}{NB}%</b> y <b>{con_signo(zb["ctrl_med"], 1)}{NB}%</b>. '
           f'En Cali las {zc["ejecutadas"]} casas recibieron mantenimiento: no hay control, y el clima se descuenta con la irradiación de cada casa.', nombre="impacto: casas sin mantenimiento")
p = banda(p, f"En Cali el mantenimiento sube el rendimiento entre {lo_c} % y {hi_c} % ({zc['mejoran']} de {zc['con_datos']} casas), pero solo cuenta en los días en que la batería no se llena: en Cali se llena antes de las 3 p. m. en "
             f"{num(zc['dias_bateria_llena_pct'])} % de los días y ahí manda el consumo. En Turbaco las visitas fueron del 1 al 11 de diciembre y con datos al 27 dic el cambio ({con_signo(zt['d_pr_med'], 1)} %) es parecido al de las casas sin mantenimiento "
             f"({con_signo(zt['ctrl_med'], 1)} %); en Barranquilla son 3 casas: aún no alcanza para concluir.")
p = pie(p, "Rendimiento = generación por balance de medidores ÷ kWp; corregido = ÷ irradiación del día en la casa (satélite GOES-19, kWh/m²). Antes: desde el 4 nov; después: hasta el 27 dic; sin el día de la visita ni los días con batería llena antes de las 3 p. m.; "
           "mínimo 3 días por lado. Plan MP 8 meses al 17 dic (fecha de ejecución real).")
sin_c = ", ".join(zc["sin_datos"])
p = nota(p, f"La lámina mide si los {IMP['ejecutadas']} mantenimientos ejecutados (18 nov al 11 dic) cambiaron el rendimiento de cada sistema, descontando el clima de su zona. Método: para cada casa se compara el rendimiento por kWh/m² de irradiación "
            "(rendimiento = generación del balance de medidores ÷ kWp; irradiación satelital GOES-19 en las coordenadas de la casa) antes de la visita (desde el 4 de noviembre) y después (hasta el 27 de diciembre), sin el día de la visita y sin los días en que la batería "
            f"se llena antes de las 3 p. m., porque ahí la producción la limita el consumo y no el equipo. Mínimo 3 días por lado: {TT['con_datos']} de las {IMP['ejecutadas']} casas lo cumplen. El análisis usa las 53 casas del cierre de noviembre (las 5 casas nuevas de diciembre no entran). "
            f"Cali: {con_signo(zc['d_pr_med'], 1)} % de mediana ({zc['mejoran']} de {zc['con_datos']} casas mejoran; intervalo del 95 %: {con_signo(zc['ic'][0], 1)} % a {con_signo(zc['ic'][1], 1)} %). Con la prueba más simple, 14 días antes y 14 después con todos los días, "
            f"Cali queda en {con_signo(zc['sens_14_todos']['med'], 1)} % ({zc['sens_14_todos']['mejoran']} de {zc['sens_14_todos']['n']} casas mejoran): por eso el titular dice entre {lo_c} y {hi_c} %. "
            f"El clima: la irradiación mediana pasó de {num(zc['h_ant'], 2)} a {num(zc['h_des'], 2)} kWh/m² por día en Cali, de {num(zt['h_ant'], 2)} a {num(zt['h_des'], 2)} en Turbaco y de {num(zb['h_ant'], 2)} a {num(zb['h_des'], 2)} en Barranquilla; "
            f"el rendimiento bruto se movió {con_signo(zc['d_yield'], 1)} %, {con_signo(zt['d_yield'], 1)} % y {con_signo(zb['d_yield'], 1)} %: parte del cambio bruto es clima. "
            f"Turbaco: {con_signo(zt['d_pr_med'], 1)} % ({zt['mejoran']} de {zt['con_datos']} casas mejoran), frente a {con_signo(zt['ctrl_med'], 1)} % de las {zt['ctrl_n']} casas sin mantenimiento; las visitas fueron del 1 al 11 de diciembre y quedan "
            f"{num(zt['n_des'])} días después en mediana (la Casa 382p no alcanza el mínimo). Barranquilla: solo las 3 casas de Terra del 30 de noviembre ({con_signo(zb['d_pr_med'], 1)} %; con la prueba de 14 días {con_signo(zb['sens_14_todos']['med'], 1)} %): "
            f"el signo cambia según la prueba, no es concluyente. Casas de Cali sin días suficientes sin batería llena: {sin_c}. "
            "Limitaciones: antes y después no separa el mantenimiento de la lluvia que limpia los paneles ni de cambios de consumo; en Cali no hay casas de control; el plan de mantenimientos es el del 17 dic.")
pants[14] = p

# ----------------------------------------------------------------------------------------------
# 18 (plantilla 17). Anexo A · cómo se calculó cada indicador
# ----------------------------------------------------------------------------------------------
def par(p, etiqueta, texto):
    pat = r'(<b style="color:var\(--orgd\)">' + re.escape(etiqueta) + r'</b>) .*?(?=</div>)'
    return re_una(p, pat, f'<b style="color:var(--orgd)">{etiqueta}</b> {texto}', nombre=f"anexo A: {etiqueta}")


def clave_casa(c):
    m = re.search(r"\d+", c); return (int(m.group()), c)


p = pants[16]
NUEVAS_ = sorted(DATA["nuevas"], key=clave_casa)
_d = [str(CASAS[c]["dias"]) for c in NUEVAS_]
dias_n = ", ".join(_d[:-1]) + " y " + _d[-1]
nombres_n = ", ".join(c.replace("Casa ", "") for c in NUEVAS_[:-1]) + " y " + NUEVAS_[-1].replace("Casa ", "")
AUS_ = sorted([c for c, v in CASAS.items() if v["ausencia"]], key=clave_casa)
aus_txt = ", ".join(c.replace("Casa ", "") for c in AUS_)
p = par(p, "Fuente.", "Telemetría de Metrum en solo lectura. Energía: cierres acumulados de las 00:00 de Bogotá, con tolerancia de ±30 min. SOC: bloques de 15 min. Cortes: huecos de tensión del medidor de red. "
        "Diciembre es un mes parcial: del 1 al 27 dic (el último cierre de las 00:00 es el del 28 dic).")
p = par(p, "Meta de generación.", f"kWp × yield patrón × factor del mes ÷ 365, por cada día con dato. Patrón: 1.188 kWh/kWp·año en Cali y 1.323 en la costa. Factor de diciembre: {num(FACT_DIC['cali'], 4)} en Cali y {num(FACT_DIC['costa'], 4)} en la costa "
        "(noviembre: 0,9424 y 0,8561; octubre: 1,0078 y 0,8764). Alerta al 90 %.")
p = par(p, "Población.", f"Septiembre 39 casas, octubre 50, noviembre 53 y diciembre {len(CASAS)} (entran las Casas {nombres_n}, con {dias_n} días de datos). "
        "Los dos pilotos y la Casa 1 de Barranquilla quedan fuera del cierre. Para comparar con noviembre se usan las mismas 53 casas.")
p = par(p, "Impacto del mantenimiento.", "Rendimiento = generación ÷ kWp; corregido por clima = rendimiento ÷ irradiación del día en la casa (satélite GOES-19). Se compara el periodo desde el 4 de nov hasta la visita con el de la visita hasta el 27 de dic, "
        f"sin el día de la visita ni los días con batería llena antes de las 3 p. m.; mínimo 3 días por lado ({TT['con_datos']} de {IMP['ejecutadas']} casas). Control: casas sin mantenimiento de la misma ciudad.")
p = par(p, "Índice de respaldo.", "Horas sin red en que la batería sostuvo la casa ÷ horas sin red, solo en cortes de más de 2 min. Meta 90 %. De julio a octubre se usan las cifras del cierre mensual; noviembre y diciembre, el mismo criterio.")
p = par(p, "VTI: corte sin hueco.", f"Cortes de cualquier duración. «Sin hueco» = la casa no perdió la tensión en ningún momento del corte. «Con VTI» = cortes posteriores a la fecha de instalación de cada casa (el día de la instalación no cuenta); al 27 dic son {N_VTI} casas. "
        "Fechas de instalación según el listado del equipo (Casa 12: 26 nov; Casa 300: 1 dic). Datos del 1 jul al 27 dic.")
p = par(p, "Posible ausencia.", f"Tres días seguidos o más con demanda bajo 50 % de la mediana de su propio periodo; con menos de 5 días de datos no se evalúa. Diciembre: Casas {aus_txt}.")
p = par(p, "Límites.", "El consumo de diseño es el de Casas V5 («Consumo Mensual Diseño»), ajustado a los días con datos de cada casa; el consumo real es el promedio diario de diciembre por esos días (anexo C). La comparación «mismos cortes» no controla marca ni ubicación. "
        "Las Casas 37 y 86 CR tienen 22 y 25 días de datos; la 86 CR no tiene marca de inversor en Metrum («Sin dato»). La Casa 93p casi no registra consumo desde el 8 dic y se revisa aparte.")
p = pie(p, f"Telemetría de Metrum (solo lectura): cierres diarios de las 00:00 de Bogotá, {len(CASAS)} sistemas, 1–27 dic. 2026.")
p = nota(p, "Todas las definiciones son las del equipo (reglas aprendidas del reporte diario y del cierre mensual). El patrón de yield es el de la zona; el factor del mes ajusta la meta por estacionalidad: el de la costa sube de 0,8561 en noviembre a 0,9573 en diciembre, "
            "por eso la meta de las casas de la costa es mayor este mes. La meta del cierre de octubre usó el patrón anual; desde noviembre el primario es el mensual y el anual queda como referencia. Las definiciones de los VTI son las de las láminas 6 a 12.")
pants[16] = p

# === ENSAMBLADO ===
# ----------------------------------------------------------------------------------------------
# Numeración, cabecera y escritura
# ----------------------------------------------------------------------------------------------
pants_final = list(pants[:11]) + [P_NO_RESUELVE] + list(pants[11:])      # la lámina «Lo que no resuelve» entra después de la Casa 155
TOTAL = len(pants_final)
for i, pa in enumerate(pants_final, 1):
    pants_final[i - 1] = re.sub(r"Cierre operativo noviembre 2026 · <b>\d+</b>/\d+", f"Cierre operativo diciembre 2026 · <b>{i}</b>/{TOTAL}", pa)
cabeza = una(cabeza, "<title>Cierre operativo noviembre 2026</title>", "<title>Cierre operativo diciembre 2026</title>", nombre="título del documento")
cabeza = una(cabeza, "Cierre operativo de noviembre de 2026 del portafolio Sunny", "Cierre operativo de diciembre de 2026 (1 al 27 dic.) del portafolio Sunny", nombre="descripción")
salida_html = cabeza + "".join(pants_final) + cola
for patron in ("noviembre 2026 ·", "@@"):
    if patron in salida_html:
        print(f"AVISO: queda «{patron}» en la salida")
if "flota" in re.sub(r"class=\"[^\"]*\"|\.flota[^{]*\{[^}]*\}|@keyframes flota[^}]*\}[^}]*\}", "", salida_html):
    print("AVISO: aparece la palabra «flota»")
Path(SALIDA).write_text(salida_html, encoding="utf8")
print(f"OK: {SALIDA} ({len(salida_html) / 1e6:.2f} MB, {TOTAL} láminas)")
if PENDIENTES:
    print("Láminas con contenido de noviembre aún sin actualizar:", ", ".join(map(str, PENDIENTES)))
