#!/usr/bin/env python3
"""Aplica a la presentación interactiva «Cierre operativo noviembre 2026» los cambios pedidos el 17-dic-2026.

Uso:  python3 editar_cierre_noviembre.py ORIGINAL.html SALIDA.html

No toca Metrum: solo edita el HTML. La desviación del consumo frente al diseño (anexo C) se calcula con las cifras del propio
documento (kWh/día y días de cada casa) y con datos/consumo_diseno_v5.json (columna «Consumo Mensual Diseño» de Casas_V5.xlsx). Cada reemplazo exige que su anclaje coincida
exactamente las veces esperadas; si no, se detiene sin escribir la salida.
"""
import datetime as dt
import json
import re
import sys
from pathlib import Path

ENTRADA, SALIDA = sys.argv[1], sys.argv[2]
html = open(ENTRADA, encoding="utf8").read()


NBSP = "\u00a0"


def _flex(viejo):
    """Patrón del texto viejo que tolera espacios normales o no separables (el documento usa NBSP entre cifra y unidad)."""
    return "[ \u00a0\u202f]".join(re.escape(parte) for parte in viejo.split(" "))


def _unir_unidades(nuevo):
    """Mantiene unida la cifra con su unidad (espacio no separable), como hace el documento original."""
    return re.sub(r"(\d) (?=%|kWh|kWp|kW\b|h\b|min\b|s\b|pp\b|de 50|de 29)", "\\1" + NBSP, nuevo)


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


# ----------------------------------------------------------------------------------------------
# Partir el documento en láminas (cada una es <div class="pant" ...> ... </aside></div>)
# ----------------------------------------------------------------------------------------------
marca = '<div class="pant"'
corte = [m.start() for m in re.finditer(re.escape(marca), html)]
assert len(corte) == 24, f"se esperaban 24 láminas y hay {len(corte)}"
cabeza = html[: corte[0]]
pants = [html[a:b] for a, b in zip(corte, corte[1:] + [len(html)])]
cola = ""  # lo que sigue a la última lámina viaja dentro de pants[-1]; no se edita

# ----------------------------------------------------------------------------------------------
# 0. Cabecera: título/descripción y CSS de la banda inferior (una sola columna)
# ----------------------------------------------------------------------------------------------
cabeza = una(cabeza, "respaldo, evolución con los VTI, batería, generación, consumo, equipos y decisiones.",
             "respaldo, evolución con los VTI, batería, generación y consumo.", nombre="meta description")
cabeza = una(cabeza, "grid-template-columns:1fr 1fr;column-gap:36px}", "grid-template-columns:1fr;column-gap:36px}",
             nombre="CSS .band una columna")
# la banda ahora ocupa todo el ancho: un poco más alta y con texto algo mayor
cabeza = una(cabeza, ".band{position:absolute;left:96px;right:96px;top:868px;height:150px;",
             ".band{position:absolute;left:96px;right:96px;top:868px;height:156px;", nombre="CSS .band alto")
cabeza = una(cabeza, ".band .t{font-size:24px;line-height:1.25;color:var(--tx)}",
             ".band .t{font-size:25px;line-height:1.26;color:var(--tx)}", nombre="CSS .band .t")

# ----------------------------------------------------------------------------------------------
# 1. Portada (punto 1)
# ----------------------------------------------------------------------------------------------
p = pants[0]
p = una(p, "Cali, Turbaco, Barranquilla y Cartagena. Lectura para el comité técnico.</div>",
        "Cali, Turbaco, Barranquilla y Cartagena.</div>", nombre="portada: lectura para el comité")
p = una(p, "Fuente: telemetría de Metrum (solo lectura). Mismo análisis del cierre de octubre con una estructura nueva: "
           "resumen ejecutivo, respaldo, batería, generación, equipos, seguimiento y decisiones. Fuera del cierre: "
           "los dos pilotos y la Casa 1 de Barranquilla (en pruebas).",
        "Fuente: telemetría de Metrum.", nombre="portada: fuente")
pants[0] = p

# ----------------------------------------------------------------------------------------------
# 2. Resumen ejecutivo (puntos 2, 3 y 4)
# ----------------------------------------------------------------------------------------------
p = pants[1]
ini = p.index('<div class="content"><div class="rev card kp" data-d="360"')
fin = p.index('<div class="rev " data-d="1080" style="left:1130px;top:0px;width:598px;height:600px;">')
tarjetas_viejas = p[ini:fin]
assert tarjetas_viejas.count('class="rev card kp"') == 6

ICONO = {
    "ok": '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12.5l5 5L20 6.5"/></svg>',
    "warn": '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4l9 16H3z"/><path d="M12 10v4.5M12 17.6v.1"/></svg>',
    "bad": '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M6 6l12 12M18 6L6 18"/></svg>',
    "na": '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"><path d="M5 12h14"/></svg>',
}


def chip(clase, texto):
    return f'<span class="chip {clase}">{ICONO[clase]}<span>{texto}</span></span>'


def cnt(valor, dec, texto, sufijo=""):
    return (f'<span class="cnt" data-to="{valor}" data-dec="{dec}" data-pre="" data-suf="{sufijo}" data-sg="0" '
            f'data-dur="1400" data-delay="250">{texto}</span>')


def tarjeta(d, x, y, ancho, lab, sub, num_html, barra_html, chip_html, l1, l2):
    return (f'<div class="rev card kp" data-d="{d}" style="left:{x}px;top:{y}px;width:{ancho}px;height:292px;padding:16px 20px">'
            f'<div class="lab">{lab}</div><div class="note" style="font-size:20px;margin:3px 0 0">{sub}</div>\n'
            f'{num_html}\n{barra_html}<div style="margin:0 0 6px">{chip_html}</div>\n'
            f'<div style="font-size:21px;line-height:1.22;color:var(--tx2)">{l1}</div>\n'
            f'<div style="font-size:20px;line-height:1.22;color:var(--tx3)">{l2}</div></div>')


def num(cnt_html, unidad):
    u = f'<span style="font-size:32px;margin-left:6px;color:var(--tx2);font-weight:600">{unidad}</span>' if unidad else ""
    return f'<div class="num" style="font-size:76px;margin-top:2px">{cnt_html}{u}</div>'


def barra(color, w, marca=None):
    m = f'<u style="left:{marca}%"></u>' if marca is not None else ""
    return f'<div class="pb" style="--c:{color}"><i style="--w:{w}"></i>{m}</div>'


def viejas(nombre):
    """Extrae el HTML de una de las tarjetas originales por su etiqueta."""
    m = re.search(r'<div class="rev card kp"[^>]*><div class="lab">' + re.escape(nombre) + r'</div>.*?</div></div>(?=<div class="rev card kp"|$)',
                  tarjetas_viejas, re.S)
    assert m, nombre
    return m.group(0)


def mover(card_html, d, x, y, ancho):
    card_html = re.sub(r'data-d="\d+" style="left:\d+px;top:\d+px;width:\d+px;height:292px',
                       f'data-d="{d}" style="left:{x}px;top:{y}px;width:{ancho}px;height:292px', card_html, count=1)
    return card_html


GAP, W = 14, 300           # 4 columnas de 300 px x 2 filas: ocho indicadores del mismo tamaño
X = [0, W + GAP, 2 * (W + GAP), 3 * (W + GAP)]

resp = mover(viejas("Respaldo"), 360, X[0], 0, W)
cob = mover(viejas("Cobertura solar"), 600, X[3], 0, W)
expo = mover(viejas("Exportación"), 720, X[0], 308, W)
noches = mover(viejas("Noches al piso"), 840, X[1], 308, W)


def num_chico(cnt_html, unidad):
    """Cifra algo menor (62 px) para que «24.603 kWh» quepa en una tarjeta de 300 px sin descuadrar la barra."""
    return ('<div class="num" style="font-size:62px;margin-top:2px;height:76px;padding-top:14px;box-sizing:border-box">'
            + cnt_html + '<span style="font-size:24px;margin-left:6px;color:var(--tx2);font-weight:600">' + unidad + '</span></div>')


GEN = tarjeta(
    480, X[1], 0, W, "Generación", "Energía generada en el mes",
    num_chico(cnt(24603, 0, "24.603"), "kWh"),
    barra("var(--solar)", 0.789, 83.3),
    chip("warn", "Sobre la alerta"),
    '<b style="font-size:27px;color:var(--tx)">94,7 %</b> de la meta',
    "Meta 25.980 kWh · Oct 80,0 %")

YIELD = tarjeta(
    540, X[2], 0, W, "Yield", "kWh/kWp·año, proyectado",
    num(cnt(1066, 0, "1.066"), ""),
    barra("var(--solar)", 0.789, 83.3),
    chip("warn", "Sobre la alerta"),
    "Patrón del mes: 1.126",
    "94,7 % del patrón · alerta 90 %")

VTI = tarjeta(
    960, X[2], 308, W, "VTI instalados", "Casas con VTI al 16 dic",
    num(cnt(41, 0, "41"), "de 50"),
    barra("var(--bess)", 0.82, 100),
    chip("warn", "Faltan 9"),
    "Meta: 50 VTI instalados",
    "40 en las 53 + Casa 300 (dic)")

MTTO = tarjeta(
    1080, X[3], 308, W, "Mantenimientos", "Ejecutados en noviembre",
    num(cnt(27, 0, "27"), "de 29"),
    barra("var(--com)", 0.931),
    chip("warn", "Faltaron 2"),
    "29 programados en el mes",
    "37 en total al 17 dic")

nuevas = "".join([resp, GEN, YIELD, cob, expo, noches, VTI, MTTO])
p = p[:ini] + '<div class="content">' + nuevas + p[fin:]

# panel «Lo que dicen los datos»: más angosto y con letra algo menor
p = una(p, '<div class="rev " data-d="1080" style="left:1130px;top:0px;width:598px;height:600px;">',
        '<div class="rev " data-d="1200" style="left:1276px;top:0px;width:452px;height:600px;">', nombre="panel resumen")
p = una(p, '<div style="font-size:23px;line-height:1.27;color:var(--tx2)">\n<div class="cn">',
        '<div style="font-size:21px;line-height:1.26;color:var(--tx2)">\n<div class="cn">', nombre="fuente panel")
p = una(p, '<div class="band rev" data-d="1200">', '<div class="band rev" data-d="1320">', nombre="retardo banda")
p = una(p, "Seis indicadores con su meta y su valor de octubre;",
        "Ocho indicadores con su meta y, cuando existe, su valor de octubre; VTI: 41 instalados frente a la meta de 50 (al 16 dic): 40 en las 53 casas del cierre más la Casa 300, instalada en diciembre y fuera de las 53 por ser nueva; las otras 13 casas del cierre no tienen VTI; "
        "generación: 24.603 kWh, 94,7 % de la meta del mes (25.980 kWh); yield (indicador propio): 1.066 kWh/kWp·año frente a un patrón del mes de 1.126 "
        "(Σ generación ÷ Σ kWp·días × 365), 94,7 % del patrón; mantenimientos: 27 ejecutados en noviembre de 29 programados (Plan de Mantenimiento Preventivo, corte 17 dic; Casas 111 y 18PR se reprogramaron al 1-2 dic) y 37 acumulados al 17 dic;", nombre="notas resumen")
pants[1] = p

p = pants[1]
p = una(p, "entran las Casas 63 BAQ, 124 y 230), 1–30 nov. 2026.",
        "entran las Casas 63 BAQ, 124 y 230), 1–30 nov. 2026. VTI: 40 casas del cierre más la Casa 300 (instalada en diciembre), al 16 dic; meta de 50. "
        "Mantenimientos: Plan de Mantenimiento Preventivo (fecha de ejecución real), corte 17 dic.", nombre="pie lámina 2")
pants[1] = p

# ----------------------------------------------------------------------------------------------
# 3. «Qué hacemos» fuera de todas las láminas (punto 5): una columna de la banda inferior
# ----------------------------------------------------------------------------------------------
patron_qh = r'<div class="c"><div class="lab">Qué hacemos</div><div class="t">((?:(?!</div>).)*)</div></div>'
total = 0
for i, p in enumerate(pants):
    hallados = re.findall(patron_qh, p, re.S)
    total += len(hallados)
    pants[i] = re.sub(patron_qh, "", p, flags=re.S)
assert total == 18, f"se esperaban 18 bloques «Qué hacemos» y hay {total}"

# ----------------------------------------------------------------------------------------------
# 4. Lámina 5: la Casa 205 (punto 6)
# ----------------------------------------------------------------------------------------------
p = pants[4]
p = una(p, "la 101, los primeros 24 min 44 s. Las otras 6 casas del conjunto sostuvieron el corte.</div>",
        "la 101, los primeros 24 min 44 s. Las otras 6 casas del conjunto sostuvieron el corte. "
        "La 205 tenía una falla del inversor al pasar a offgrid que impedía el respaldo: el inversor se cambió en diciembre por garantía.</div>",
        nombre="lámina 5: casos 205 y 101")
p = una(p, "la 205 no tenía pérdidas en octubre.",
        "la 205 no tenía pérdidas en octubre. Su inversor tenía una falla al pasar a offgrid y se cambió en diciembre por garantía.",
        nombre="lámina 5: banda")
p = una(p, "dos son de causa distinta (batería en el piso vs. no transferir con batería llena)",
        "dos son de causa distinta (batería en el piso vs. no transferir con batería llena; en la 205, falla del inversor al pasar a offgrid, "
        "con el inversor cambiado en diciembre por garantía)", nombre="lámina 5: notas")
pants[4] = p

# ----------------------------------------------------------------------------------------------
# 5. Lámina 7: cómo funciona el VTI (puntos 7, 8 y 9)
# ----------------------------------------------------------------------------------------------
p = pants[6]

# ---- 5.1 CSS: el esquema pasa de cuatro a cinco momentos ------------------------------------------------------
# 1 red bien · 2 se va la red completa · 3 se va anormal o desbalanceada · 4 vuelve anormal · 5 vuelve normal
def reemplaza_tramo(cab, ini, fin, nuevo_tramo, nombre):
    assert cab.count(ini) == 1, f"CSS {nombre}: inicio {cab.count(ini)}"
    i = cab.index(ini)
    assert cab.count(fin) == 1, f"CSS {nombre}: fin {cab.count(fin)}"
    j = cab.index(fin)
    assert i < j, nombre
    return cab[:i] + nuevo_tramo + cab[j:]


def lista(tpl, pasos):
    return ",".join(tpl.format(n=n) for n in pasos)


B = "{opacity:1}"
# (A) cables, batería, brazo del conmutador, luces y LED del VTI
css_a = "\n".join([
    '#vd .gin-ok{opacity:1}#vd .gin-off,#vd .xmark{opacity:0}',
    '#vd[data-step="2"] .gin-ok{opacity:0}#vd[data-step="2"] .gin-off,#vd[data-step="2"] .xmark{opacity:1}',
    '#vd[data-step="3"] .gin-ok,#vd[data-step="4"] .gin-ok{animation:titila 1.1s steps(1,end) infinite}',
    '#vd .bin-on{opacity:0}#vd .bin-off{opacity:1}',
    lista('#vd[data-mode="con"][data-step="{n}"] .bin-on', (2, 3, 4)) + "{opacity:1}",
    lista('#vd[data-mode="con"][data-step="{n}"] .bin-off', (2, 3, 4)) + "{opacity:0}",
    '#vd .sw-arm{transform-origin:560px 335px;transition:transform .7s var(--entrada)}#vd[data-mode="con"] .sw-arm{transition:transform .2s ease-out}',
    lista('#vd[data-mode="con"][data-step="{n}"] .sw-arm', (2, 3, 4)) + "{transform:rotate(-31.4deg)}",
    '#vd[data-mode="sin"][data-step="3"] .sw-arm,#vd[data-mode="sin"][data-step="4"] .sw-arm{animation:dudar .55s ease-in-out infinite}',
    '@keyframes dudar{0%,100%{transform:rotate(0)}25%{transform:rotate(-15deg)}50%{transform:rotate(-2deg)}75%{transform:rotate(-24deg)}}',
    # sin VTI, red completa: se apaga todo (0 V) unos segundos y luego entra la batería
    '@keyframes entra{0%,52%{transform:rotate(0)}70%,100%{transform:rotate(-31.4deg)}}',
    '@keyframes bat-on{0%,64%{opacity:0}76%,100%{opacity:1}}',
    '@keyframes bat-off{0%,64%{opacity:1}76%,100%{opacity:0}}',
    '@keyframes casa-on{0%,70%{opacity:.1}82%,100%{opacity:1}}',
    '@keyframes cero-v{0%,66%{opacity:1}78%,100%{opacity:0}}',
    '#vd[data-mode="sin"][data-step="2"] .sw-arm{animation:entra 4.4s ease-in-out forwards}',
    '#vd[data-mode="sin"][data-step="2"] .bin-on{animation:bat-on 4.4s forwards}',
    '#vd[data-mode="sin"][data-step="2"] .bin-off{animation:bat-off 4.4s forwards}',
    '#vd .gout-on{opacity:1}#vd .gout-off{opacity:0}',
    '#vd[data-mode="sin"][data-step="2"] .gout-on{animation:casa-on 4.4s forwards}',
    '#vd[data-mode="sin"][data-step="3"] .gout-on,#vd[data-mode="sin"][data-step="4"] .gout-on{animation:titila 1s steps(1,end) infinite}',
    '#vd .lz{fill:#FDE452;transition:opacity .35s}',
    '#vd[data-mode="sin"][data-step="2"] .lz{animation:casa-on 4.4s forwards}',
    '#vd[data-mode="sin"][data-step="3"] .lz,#vd[data-mode="sin"][data-step="4"] .lz{animation:titila 1.05s steps(1,end) infinite}',
    '#vd[data-mode="sin"][data-step="3"] .lz.l2,#vd[data-mode="sin"][data-step="4"] .lz.l2{animation-delay:.25s}',
    '#vd[data-mode="sin"][data-step="3"] .lz.l3,#vd[data-mode="sin"][data-step="4"] .lz.l3{animation-delay:.55s}',
    '#vd[data-mode="sin"][data-step="3"] .lz.l4,#vd[data-mode="sin"][data-step="4"] .lz.l4{animation-delay:.8s}',
    '#vd .lzg{filter:drop-shadow(0 0 10px rgba(253,228,82,.6))}',
    '#vd .z0{opacity:0}#vd[data-mode="sin"][data-step="2"] .z0{animation:cero-v 4.4s forwards}',
    '#vd .vti-led{fill:var(--com)}',
    lista('#vd[data-step="{n}"] .vti-led', (2, 3, 4)) + "{fill:var(--bess)}",
    '#vd[data-step="5"] .vti-led{fill:var(--solar);animation:pulso .5s infinite}',
]) + "\n"
cabeza = reemplaza_tramo(cabeza, '#vd .gin-ok{opacity:1}#vd .gin-off,#vd .xmark{opacity:0}\n', '#vd .stp{cursor:pointer}', css_a, "A")

# (B) círculo numerado activo de cada momento
css_b = "\n".join([
    ",".join(f'#vd[data-step="{n}"] .st{n} .sc' for n in range(1, 6))
    + "{background:var(--bess);color:#022E40;border-color:var(--bess);box-shadow:0 0 18px rgba(89,242,255,.5)}",
    ",".join(f'#vd[data-mode="sin"][data-step="{n}"] .st{n} .sc' for n in range(1, 6))
    + "{background:var(--x);border-color:var(--x);box-shadow:0 0 18px rgba(252,137,59,.5)}",
]) + "\n"
cabeza = reemplaza_tramo(cabeza, '#vd[data-step="1"] .st1 .sc,', '.stb{display:flex', css_b, "B")

# (C) texto visible de cada momento, según el modo
css_c = "\n".join(f'#vd[data-mode="{m}"][data-step="{n}"] .xt.{m}{n}{{display:block;animation:fi .5s ease}}'
                  for m in ("sin", "con") for n in range(1, 6)) + "\n"
cabeza = reemplaza_tramo(cabeza, '#vd[data-mode="sin"][data-step="1"] .xt.sin1{', '#vd[data-mode="sin"] .mtag.cn{display:none}', css_c, "C")

# ---- 5.2 Título, ayuda y botones de los cinco momentos ----------------------------------------------------------
p = re.sub(r"(<span class=\"res \">)cuatro momentos", r"\1cinco momentos", p, count=1)
p = una(p, "Elige el modo y toca los cuatro momentos; el esquema avanza solo",
        "Elige el modo y toca los cinco momentos; el esquema avanza solo", nombre="lámina 7: ayuda")
assert "cuatro momentos" not in p.split("<aside")[0]
p = una(p, 'data-steps="4" data-ms="3600"', 'data-steps="5" data-ms="5200"', nombre="lámina 7: pasos")
p = una(p, '<button type="button" class="" data-set="#vd|mode|sin">Sin VTI</button>',
        '<button type="button" class="" data-set="#vd|mode|sin">Sin VTI (análogo)</button>', nombre="lámina 7: botón análogo")
p = una(p, '<text x="522" y="273" font-size="19" fill="#8FB6BF" text-anchor="middle">sin VTI</text>',
        '<text x="522" y="273" font-size="19" fill="#8FB6BF" text-anchor="middle">análogo</text>', nombre="lámina 7: caja análogo")
# «0 V» sobre la casa cuando el sistema pasa por cero
p = una(p, '<text x="848" y="498" font-size="26" font-weight="700" fill="#EAFFFF" text-anchor="middle">Vivienda</text>',
        '<text x="848" y="498" font-size="26" font-weight="700" fill="#EAFFFF" text-anchor="middle">Vivienda</text>'
        '<g class="z0"><text x="848" y="190" font-size="36" font-weight="900" fill="#FC893B" text-anchor="middle">0 V</text></g>',
        nombre="lámina 7: 0 V")
# la espera de 2 s con aviso sonoro ya no es parte de la lógica: se quitan las ondas y la etiqueta «2 s»
p = re_una(p, r'<g class="cv waves"[^>]*>(?:<path[^>]*/>)+</g>', "", nombre="lámina 7: ondas")
p = re_una(p, r'<g class="cv badge"><rect[^>]*/><text[^>]*>2 s</text></g>', "", nombre="lámina 7: etiqueta 2 s")

botones = ["Red bien", "Se va la red", "Se va anormal", "Vuelve anormal", "Vuelve normal"]
html_botones = "".join(f'<div class="stb st{i}" data-set="#vd|step|{i}"><span class="sc">{i}</span><span class="tt">{t}</span></div>'
                       for i, t in enumerate(botones, 1))
p = re_una(p, r'<div class="stb st1".*?<span class="tt">Vuelve la red</span></div>(?=</div><div style="min-height:160px">)',
           html_botones, nombre="lámina 7: botones")

# ---- 5.3 Textos de los cinco momentos, con y sin VTI -----------------------------------------------------------------
sin = [
    ("Red bien", "El sistema opera en despacho normal."),
    ("Se va la red completa", "Los sistemas pasan por cero sin parpadear: los clientes ven unos segundos o minutos de interrupción y luego entra la batería a respaldar."),
    ("Se va la red anormal o desbalanceada", "El contactor empieza a entrar y salir: genera fluctuaciones y ruidos incómodos para el cliente e impide el paso a offgrid."),
    ("Vuelve la red anormal", "El contactor empieza a entrar y salir: genera fluctuaciones y ruidos incómodos para el cliente e impide el paso a offgrid."),
    ("Vuelve la red normal", "El sistema tarda unos segundos analizando, se sincroniza y empieza a operar en despacho normal."),
]
con = [
    ("Red bien", "El sistema opera en despacho normal."),
    ("Se va la red completa", "Los sistemas entran a respaldar instantáneamente y no pasan por cero: los clientes no ven interrupción."),
    ("Se va la red anormal o desbalanceada", "Los sistemas entran a respaldar instantáneamente y no pasan por cero: los clientes no ven interrupción."),
    ("Vuelve la red anormal", "Los sistemas entran a respaldar instantáneamente y no pasan por cero: los clientes no ven interrupción."),
    ("Vuelve la red normal", "El sistema tarda unos segundos analizando, se sincroniza y empieza a operar en despacho normal; el cliente no ve la interrupción."),
]


def xt(modo, n, titulo, cuerpo):
    color = "var(--orgd)" if modo == "sin" else "var(--bess)"
    return (f'<div class="xt {modo}{n}"><div style="font:700 27px/1.15 var(--ff);color:{color};margin-bottom:6px">{titulo}</div>'
            f'<div style="font-size:25px;line-height:1.3;color:var(--tx)">{cuerpo}</div></div>')


html_xt = "".join(xt("sin", i, t, c) for i, (t, c) in enumerate(sin, 1)) + "".join(xt("con", i, t, c) for i, (t, c) in enumerate(con, 1))
p = re_una(p, r'(?<=<div style="min-height:160px">)(?:<div class="xt [a-z]+\d">.*?</div></div>)+(?=</div><div class="kv")',
           html_xt, nombre="lámina 7: textos de los momentos")

p = re_una(p, r'<div class="t">Sin VTI, una caída parcial de la red hace dudar al conmutador.*?</div></div>',
           '<div class="t">Sin VTI, con la red completa fuera el sistema pasa por cero (segundos o minutos sin tensión) y, con la red anormal o las fases '
           'desbalanceadas, el contactor entra y sale: fluctuaciones, ruidos e impedimento del paso a offgrid. Con el VTI el respaldo entra '
           'instantáneamente y sin pasar por cero en ambos casos: el cliente no ve la interrupción ni percibe fluctuaciones o ruidos, y mejoran '
           'su experiencia y la seguridad del sistema y de las personas.</div></div>', nombre="lámina 7: banda")
p = re_una(p, r'(?<=<aside hidden>)Esquema conceptual del VTI \(descripción de Ingeniería de Sunny\)\. Los cuatro momentos:.*?(?=Cifras de abajo:)',
           "Esquema conceptual del VTI (descripción de Ingeniería de Sunny). Los cinco momentos, para el vigilante de tensión análogo (sin VTI) y para el VTI: "
           "1) red bien: el sistema opera en despacho normal; "
           "2) se va la red completa: sin VTI los sistemas pasan por cero y el cliente ve segundos o minutos de interrupción antes de que entre la batería; con VTI entran a respaldar instantáneamente, sin pasar por cero; "
           "3) se va la red de forma anormal o con fases desbalanceadas: sin VTI el contactor entra y sale, con fluctuaciones y ruidos incómodos que impiden el paso a offgrid; con VTI entran a respaldar instantáneamente, sin pasar por cero; "
           "4) vuelve la red anormal: sin VTI el contactor vuelve a entrar y salir, con fluctuaciones y ruidos; con VTI sigue el respaldo instantáneo, sin interrupción; "
           "5) vuelve la red normal: el sistema tarda unos segundos analizando, se sincroniza y vuelve al despacho normal; con VTI el cliente no ve la interrupción. "
           "El esquema alterna solo entre los cinco momentos hasta que el comité elige uno; el interruptor «Sin VTI (análogo) / Con VTI» muestra qué pasaba antes. "
           "Con el VTI mejoran la experiencia del cliente y la seguridad del sistema y de las personas. ", nombre="lámina 7: notas")
pants[6] = p

# ----------------------------------------------------------------------------------------------
# 6. Láminas 10 y 12: la Casa 205 en el capítulo del VTI (punto 6)
# ----------------------------------------------------------------------------------------------
p = pants[9]
p = una(p, "Las excepciones son las Casas 101 y 205, y las 13 casas sin VTI siguen con 75 % de sus cortes con hueco.",
        "Las excepciones son las Casas 101 y 205 (en la 205, por una falla del inversor al pasar a offgrid; se cambió en diciembre por garantía), "
        "y las 13 casas sin VTI siguen con 75 % de sus cortes con hueco.", nombre="lámina 10: banda")
p = una(p, "las dos que no son Casa 101 y Casa 205 (3 cortes cada una).",
        "las dos que no son Casa 101 y Casa 205 (3 cortes cada una); la 205 tenía una falla del inversor al pasar a offgrid y se cambió en diciembre por garantía.",
        nombre="lámina 10: notas")
pants[9] = p

p = pants[11]
p = una(p, '<div class="rw"><b>Casa 205</b>3 cortes de 56 a 57 s, batería entre 21 y 34 %</div>',
        '<div class="rw"><b>Casa 205</b>3 cortes de 56 a 57 s, batería entre 21 y 34 %; inversor cambiado en dic.</div>',
        nombre="lámina 12: Casa 205")
pants[11] = p

# ----------------------------------------------------------------------------------------------
# 7. Lámina 15: la Casa 101 fuera de escala (punto 10)
# ----------------------------------------------------------------------------------------------
p = pants[14]
p = una(p, '<text x="1028.0" y="417.0" font-size="22" text-anchor="end" font-weight="700" fill="var(--ink)" pointer-events="none">Casa 101: 14,3 (fuera de escala)</text>',
        '<text x="1028.0" y="417.0" font-size="22" text-anchor="end" font-weight="700" fill="var(--ink)" pointer-events="none">Casa 101: 14,3 (fuera de escala)</text>'
        '<text x="1028.0" y="443.0" font-size="19" text-anchor="end" fill="var(--ink2)" pointer-events="none">consumo real: 51 kWh/día con 3,57 kWp</text>',
        nombre="lámina 15: etiqueta 101")
p = una(p, "Consumo: 14,34 kWh/kWp·día (fuera de escala)&lt;br&gt;",
        "Consumo: 14,34 kWh/kWp·día (fuera de escala)&lt;br&gt;Real: 51,2 kWh/día con 3,57 kWp, carga continua de ~2,3 kW (3,6 veces su diseño)&lt;br&gt;",
        nombre="lámina 15: tooltip 101")
p = re_una(p, r'<div class="t">El desempeño sigue al consumo, no a la marca:.*?</div></div>',
           '<div class="t">El desempeño sigue al consumo, no a la marca: Deye y Livoltek quedan en 93 % y 96 % de la meta. La Casa 104 va aparte '
           '(consumo casi nulo, mediana de 4,4 kWh/día). La Casa 101 sale de escala: consume 51 kWh/día con 3,57 kWp (3,6 veces su diseño), '
           'una carga continua de unos 2,3 kW que confirma el contador del inversor, y genera lo normal (106 % del patrón). Sin ella, r = +0,74.</div></div>',
           nombre="lámina 15: banda")
p = una(p, "Correlaciones con el patrón mensual de cada mes.</span>",
        "Correlaciones con el patrón mensual de cada mes. Casa 101 en el borde por estar fuera de escala; sin ella, r = +0,74.</span>",
        nombre="lámina 15: pie")
pants[14] = p

# ----------------------------------------------------------------------------------------------
# 8. Eliminar las hojas de Equipos (17, 18), Seguimiento (19) y Decisiones (20) (punto 11 y petición posterior)
# ----------------------------------------------------------------------------------------------
for i in (16, 17, 18):
    assert re.search(r'data-sec="(Equipos|Seguimiento)"', pants[i][:80]), i
    assert "Seguimiento</div>" in pants[i] or "Equipos</div>" in pants[i] or "Calidad de datos</div>" in pants[i], i
assert 'class="kick rev" data-d="0">Decisiones' in pants[19]
assert 'data-sec="Anexos"' in pants[20][:80]
pants = pants[:16] + pants[20:]
assert len(pants) == 20

# referencias a la lámina de decisiones que ya no existe
hechos = 0
for i, p in enumerate(pants):
    if "Las decisiones del comité están en la lámina 20." in p:
        pants[i] = una(p, " Las decisiones del comité están en la lámina 20.", "", nombre="ref lámina 20")
        hechos += 1
assert hechos == 1, hechos
# la tarjeta de noches del resumen remitía a la «decisión 2» (meta por definir en el comité)
hechos = 0
for i, p in enumerate(pants):
    if "Meta por definir (decisión 2)" in p:
        pants[i] = una(p, "Meta por definir (decisión 2)", "Meta por definir", nombre="noches: decisión 2")
        hechos += 1
assert hechos == 1, hechos
for p in pants:
    assert "lámina 17" not in p.replace("láminas 6 a 12", ""), "queda una referencia a la lámina 17"

# ----------------------------------------------------------------------------------------------
# 8b. Anexo B: las 53 casas ordenadas por % del patrón, de mayor a menor (petición posterior)
# ----------------------------------------------------------------------------------------------
IDX_ANEXO = (17, 18, 19)
FILA = r'(?:<tr style="--i:\d+">.*?</tr>)+'
filas = []
for k, esperadas in zip(IDX_ANEXO, (18, 18, 17)):
    assert 'data-sec="Anexos"' in pants[k][:80] and "Indicadores de noviembre" in pants[k], k
    bloque = re.findall(r'<tr style="--i:\d+">.*?</tr>', pants[k], re.S)
    assert len(bloque) == esperadas, (k, len(bloque))
    filas += bloque
assert len(filas) == 53


def pct_patron(fila):
    celdas = re.findall(r"<td[^>]*>(.*?)</td>", fila, re.S)
    return float(celdas[6].replace(".", "").replace(",", "."))


# orden estable: ante un empate se conserva el orden previo (ciudad y número)
filas = sorted(filas, key=lambda f: -pct_patron(f))
valores = [pct_patron(f) for f in filas]
assert valores == sorted(valores, reverse=True) and len(filas) == 53
inicio = 0
for k, n in zip(IDX_ANEXO, (18, 18, 17)):
    trozo = [re.sub(r'<tr style="--i:\d+">', f'<tr style="--i:{j}">', f, count=1) for j, f in enumerate(filas[inicio:inicio + n])]
    inicio += n
    pants[k] = re_una(pants[k], FILA, "".join(trozo), nombre=f"anexo B filas {k}")
    pants[k] = una(pants[k], "Casas en orden de ciudad y número.", "Casas ordenadas por % del patrón, de mayor a menor.",
                   nombre=f"anexo B nota {k}")

# ----------------------------------------------------------------------------------------------
# 8c. Consumo frente al diseño con Casas V5: lámina 16, límites del anexo A y nuevo anexo C
# ----------------------------------------------------------------------------------------------
DISENO = json.loads((Path(__file__).resolve().parent / "datos" / "consumo_diseno_v5.json").read_text(encoding="utf8"))["casas"]
MENOS = "\u2212"


def num(x, dec=0):
    """Número con formato es-CO: punto de miles y coma decimal."""
    return f"{abs(x):,.{dec}f}".replace(",", "§").replace(".", ",").replace("§", ".")


def con_signo(x, dec=0):
    return ("+" if round(x, dec) >= 0 else MENOS) + num(x, dec)


def a_float(t):
    return float(t.replace(".", "").replace(",", "."))


# kWp del portafolio: el mismo total del anexo B (la suma de los kWp redondeados por casa daría 285,8)
KWP_TOTAL = re.findall(r"<td[^>]*>(.*?)</td>", re.search(r'<tr class="tot".*?</tr>', pants[19], re.S).group(0), re.S)[3]
assert KWP_TOTAL == "285,7", KWP_TOTAL
casas_c = []
for k in IDX_ANEXO:
    for fila in re.findall(r'<tr style="--i:\d+">.*?</tr>', pants[k], re.S):
        celdas = re.findall(r"<td[^>]*>(.*?)</td>", fila, re.S)
        nombre = re.sub(r"<svg.*?</svg>", "", celdas[0], flags=re.S)
        dias = int(celdas[4])
        real = a_float(celdas[7]) * dias                       # kWh/día medio de noviembre × días con datos
        diseno = DISENO[nombre] * dias / 30                    # diseño mensual (30 días) ajustado a los días con datos
        casas_c.append(dict(nombre=nombre, celda=celdas[0], conj=celdas[1], marca=celdas[2], kwp=a_float(celdas[3]),
                            dias=dias, kwhdia=celdas[7], real=real, dis=diseno, dev=real / diseno - 1))
assert len(casas_c) == 53 and {c["nombre"] for c in casas_c} == set(DISENO)

R = sum(c["real"] for c in casas_c)
D = sum(c["dis"] for c in casas_c)
SUP = sum(c["dev"] > 0 for c in casas_c)
SUP30 = sum(c["dev"] > 0.30 for c in casas_c)
assert (round(R), round(D), round((R / D - 1) * 100, 1), SUP, SUP30) == (36908, 31556, 17.0, 37, 17), (R, D, SUP, SUP30)

pants[16] = una(pants[16], "Las cifras frente al diseño (Casas V4) vienen del cierre ya entregado y no se recalcularon.",
                "El consumo de diseño es el de Casas V5 («Consumo Mensual Diseño»), ajustado a los días con datos de cada casa; "
                "el consumo real es el promedio diario de noviembre por esos días (anexo C).", nombre="anexo A: límites")

# anexo C: una fila por casa, de mayor a menor desviación; 18 + 18 + 17 filas como el anexo B
plantilla = pants[17]
assert 'data-d="0">Anexo B</div>' in plantilla and "(1 de 3)</h1>" in plantilla
t_ini = plantilla.index("<table")
t_fin = plantilla.index("</table>") + len("</table>")
ORDEN = sorted(casas_c, key=lambda c: -c["dev"])
ENCAB = ('<tr><th class="l">Casa</th><th class="l">Conjunto</th><th class="l">Marca</th><th>kWp</th><th>Días</th><th>kWh/día</th>'
         "<th>Consumo kWh</th><th>Diseño kWh</th><th>Desviación kWh</th><th>Desviación %</th></tr>")
mayor = ORDEN[0]
ASIDE_C = (f"Desviación = consumo medido ÷ consumo de diseño − 1. El diseño mensual de Casas V5 (columna «Consumo Mensual Diseño», meses de 30 días) "
           f"se ajusta a los días con datos de cada casa (24 días en la Casa 124, 12 en la 230, 18 en la 63 BAQ); el consumo medido es el promedio diario "
           f"de noviembre por esos días. Total de las 53 casas: {num(R)} kWh medidos frente a {num(D)} kWh de diseño "
           f"({con_signo((R / D - 1) * 100, 1)} %); {SUP} casas superan el diseño y {SUP30} por más de +30 %. "
           f"La mayor desviación es la {mayor['nombre']} ({con_signo(mayor['dev'] * 100)} %): su carga continua la confirma el contador del inversor. "
           "Las casas con maleta tienen posible ausencia, lo que baja su consumo.")
nuevas_c = []
inicio = 0
for n, cuantas in enumerate((18, 18, 17), start=1):
    trozo = ORDEN[inicio:inicio + cuantas]
    inicio += cuantas
    filas_html = ""
    for j, c in enumerate(trozo):
        sombra = ' style="background:var(--warnbg)"' if c["dev"] > 0.30 else ""
        filas_html += (f'<tr style="--i:{j}"><td>{c["celda"]}</td><td class="l">{c["conj"]}</td><td class="l">{c["marca"]}</td>'
                       f'<td>{num(c["kwp"], 2)}</td><td>{c["dias"]}</td><td>{c["kwhdia"]}</td><td>{num(c["real"])}</td><td>{num(c["dis"])}</td>'
                       f'<td>{con_signo(c["real"] - c["dis"])}</td><td{sombra}>{con_signo(c["dev"] * 100, 1)}</td></tr>')
    if n == 3:
        filas_html += (f'<tr class="tot" style="--i:{len(trozo)}"><td class="l">Portafolio</td><td class="l">53 casas</td><td class="l"></td>'
                       f'<td>{KWP_TOTAL}</td><td></td><td></td><td>{num(R)}</td><td>{num(D)}</td>'
                       f'<td>{con_signo(R - D)}</td><td>{con_signo((R / D - 1) * 100, 1)}</td></tr>')
    t = plantilla[:t_ini] + '<table class="t b an" style="--st:26ms">' + ENCAB + filas_html + "</table>" + plantilla[t_fin:]
    t = una(t, 'data-d="0">Anexo B</div>', 'data-d="0">Anexo C</div>', nombre="anexo C: etiqueta")
    t = una(t, 'Indicadores de noviembre <span class="res ">por casa<svg', 'Consumo de noviembre <span class="res ">frente al diseño<svg',
            nombre="anexo C: título")
    t = una(t, "(1 de 3)</h1>", f"({n} de 3)</h1>", nombre="anexo C: n de 3")
    t = re_una(t, r'<span class="src">.*?</span>',
               '<span class="src">Sombreado: más de +30 % sobre el diseño. Maleta: posible ausencia. Consumo = kWh/día medio de noviembre × días con datos; '
               "diseño = Casas V5, mensual × días con datos ÷ 30. Casas ordenadas por desviación, de mayor a menor.</span>", nombre="anexo C: pie")
    t = re_una(t, r"<b>\d+</b>/24</span>", "<b>@@NUM@@</b>/@@TOT@@</span>", nombre="anexo C: numeración")
    t = re_una(t, r"<aside hidden>.*?</aside>", f"<aside hidden>{ASIDE_C}</aside>", nombre="anexo C: notas")
    nuevas_c.append(t)
assert len(nuevas_c) == 3 and inicio == 53

# ----------------------------------------------------------------------------------------------
# 8d. Lámina 16: el consumo se compara con el diseño (Casas V5), ya no con octubre
# ----------------------------------------------------------------------------------------------
from collections import Counter

# Ciudad de cada conjunto según el atributo `city` de los dispositivos en Metrum (verificado el 17-dic): Castellana Real y Gerona Club House son de Barranquilla; el resto, Cali.
CIUDAD = {"Prado Verde Primavera": "Turbaco", "Terra by Kaia": "Barranquilla", "Castellana Real": "Barranquilla", "Gerona Club House": "Barranquilla",
          "Terranova": "Cartagena"}
for c in casas_c:
    c["ciudad"] = CIUDAD.get(c["conj"], "Cali")
assert Counter(c["ciudad"] for c in casas_c) == {"Cali": 26, "Turbaco": 16, "Barranquilla": 10, "Cartagena": 1}

DEV_TOT = (R / D - 1) * 100
c101 = next(c for c in casas_c if c["nombre"] == "Casa 101")
DEV_SIN101 = ((R - c101["real"]) / (D - c101["dis"]) - 1) * 100
BAJO = [c for c in casas_c if c["dev"] < 0]
assert (len(BAJO), round(DEV_SIN101, 1), round(c101["dev"] * 100, 1)) == (16, 13.6, 261.6)

# --- gráfico: una barra por casa, de la que más baja a la que más sube respecto al diseño
V_MAX, V_MIN, Y_TOP, Y_BOT = 100, -60, 46.0, 536.0
ESC = (Y_BOT - Y_TOP) / (V_MAX - V_MIN)
Y0 = Y_TOP + V_MAX * ESC
X_INI, X_FIN, BW = 76.0, 1107.6, 15.6
ASC = sorted(casas_c, key=lambda c: c["dev"])
PASO = (X_FIN - X_INI - BW) / (len(ASC) - 1)


def esc_tip(t):
    return t.replace("<", "&lt;").replace(">", "&gt;")


svg = ['<svg viewBox="0 0 1120 580" width="1120" height="580" xmlns="http://www.w3.org/2000/svg" >']
for v in range(V_MIN, V_MAX + 1, 20):
    y = Y0 - v * ESC
    trazo = 'stroke="var(--ink2)" stroke-width="2.5"' if v == 0 else 'stroke="var(--rule)" stroke-width="1.5"'
    etiqueta = "0" if v == 0 else (f"+{v}" if v > 0 else f"{MENOS}{abs(v)}")
    svg.append(f'<line x1="74.0" y1="{y:.1f}" x2="1110.0" y2="{y:.1f}" {trazo} />'
               f'<text x="62.0" y="{y + 8:.1f}" font-size="23" text-anchor="end" font-weight="400" fill="var(--mut)" >{etiqueta}</text>')
svg.append('<text x="62.0" y="20.0" font-size="22" text-anchor="end" font-weight="600" fill="var(--mut)" >%</text>')
for i, c in enumerate(ASC):
    pct = c["dev"] * 100
    tope = max(V_MIN, min(V_MAX, pct))
    alto = abs(tope) * ESC
    y = Y0 - alto if tope >= 0 else Y0
    relleno = "var(--org)" if pct < 0 else ("var(--blue)" if pct > 30 else "var(--blue2)")
    tip = esc_tip(f"<b>{c['nombre']}</b><br>{con_signo(pct, 1)} % frente al diseño<br><i>{num(c['real'])} kWh medidos · {num(c['dis'])} de diseño</i>")
    svg.append(f'<rect x="{X_INI + i * PASO:.1f}" y="{y:.1f}" width="{BW}" height="{alto:.1f}" fill="{relleno}" rx="3" class="by hv" '
               f'style="--d:{0.15 + i * 0.025:.3f}s" data-tip="{tip}"/>')
# la barra de la Casa 101 pasa de +100 %: se recorta con una raya blanca y se rotula
x101 = X_INI + (len(ASC) - 1) * PASO
svg.append(f'<path d="M{x101 - 3:.1f} {Y_TOP + 12:.1f} L{x101 + BW + 3:.1f} {Y_TOP + 4:.1f}" stroke="#fff" stroke-width="3.5" stroke-linecap="round" fill="none"/>'
           f'<text x="{x101 - 10:.1f}" y="{Y_TOP + 22:.1f}" font-size="22" text-anchor="end" font-weight="700" fill="var(--ink)" >'
           f'{con_signo(c101["dev"] * 100)} %</text>')
# línea de +30 %
y30 = Y0 - 30 * ESC
svg.append(f'<line x1="662.0" y1="{y30:.1f}" x2="1110.0" y2="{y30:.1f}" stroke="var(--solar)" stroke-width="2" stroke-dasharray="8 7" />'
           f'<text x="670.0" y="{y30 - 8:.1f}" font-size="22" text-anchor="start" font-weight="700" fill="var(--solar)" >+30 %</text>')
# recuadro con las seis mayores alzas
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
grafico = ('<div class="rev " data-d="360" style="left:0px;top:0px;width:1120px;height:580px;">' + "".join(svg) + "</div>")

# --- columna derecha: tabla por ciudad y la Casa 101
VECES101 = f"{c101['real'] / c101['dis']:.1f}".replace(".", ",")
filas_ciudad = ""
for ciudad in ("Cali", "Turbaco", "Barranquilla", "Cartagena"):
    g = [c for c in casas_c if c["ciudad"] == ciudad]
    gr, gd = sum(c["real"] for c in g), sum(c["dis"] for c in g)
    filas_ciudad += (f"<tr><td>{ciudad}</td><td>{len(g)}</td><td>{num(gd)}</td><td>{num(gr)}</td><td>{con_signo((gr / gd - 1) * 100, 1)} %</td></tr>")
derecha = ('<div class="rev " data-d="480" style="left:1150px;top:0px;width:578px;height:590px;">'
           '<div class="lab" style="margin-bottom:6px">Frente al diseño, noviembre (kWh)</div>'
           '<table class="t"><tr><th>Ciudad</th><th>Casas</th><th>Diseño</th><th>Medido</th><th>Desv.</th></tr>' + filas_ciudad +
           f'<tr class="tot"><td>Total</td><td>53</td><td>{num(D)}</td><td>{num(R)}</td><td>{con_signo(DEV_TOT, 1)} %</td></tr></table>'
           '<div class="note" style="margin-top:6px">Diseño de Casas V5, ajustado a los días con datos de cada casa.</div>'
           '<div class="card" style="margin-top:16px;padding:14px 18px;font-size:23px;line-height:1.3"><div class="lab" style="margin-bottom:6px">La Casa 101</div>'
           f'Consume {VECES101} veces su diseño ({num(c101["real"])} kWh frente a {num(c101["dis"])}). '
           f'Sin ella, el portafolio queda en <b>{con_signo(DEV_SIN101, 1)} %</b>.</div></div>')

p = pants[15]
titulo = (f'<h1 class="rev" data-d="240">El consumo está <span class="res ">{num(DEV_TOT, 1)} % sobre el diseño'
          '<svg viewBox="0 0 250 16" preserveAspectRatio="none" aria-hidden="true"><path d="M3 10 C 38 3, 80 14, 126 7 S 205 12, 247 5"/></svg></span>'
          f': {SUP} de 53 casas lo superan y {SUP30} por más de +30 %</h1>')
p = re_una(p, r'<h1 class="rev" data-d="240">.*?</h1>', titulo, nombre="lám. 16: título")
p = re_una(p, r'<div class="content">.*?(?=<div class="band rev")', '<div class="content">' + grafico + derecha + "</div>", nombre="lám. 16: contenido")
p = re_una(p, r'<div class="t">El aumento es general.*?</div>',
           f'<div class="t">Las casas consumen más de lo que se diseñó: {con_signo(DEV_TOT, 1)} % en conjunto ({con_signo(DEV_SIN101, 1)} % sin la Casa 101). '
           'Un consumo mayor al previsto va junto con las noches en el piso: en noviembre la batería llegó al piso en 69,8 % de ellas.</div>',
           nombre="lám. 16: banda")
p = re_una(p, r'<span class="src">Consumo = demanda del medidor solar.*?</span>',
           '<span class="src">Consumo = demanda del medidor solar, cierres diarios: promedio diario × días con datos. Diseño = «Consumo Mensual Diseño» de Casas V5 '
           f'ajustado a los días con datos. La barra de la Casa 101 está recortada en +100 % (real: {con_signo(c101["dev"] * 100)} %). Detalle por casa en el anexo C.</span>',
           nombre="lám. 16: pie")
p = re_una(p, r"<aside hidden>.*?</aside>",
           "<aside hidden>La lámina compara el consumo de noviembre con el consumo de diseño de Casas V5, no con octubre. "
           f"Total: {num(R)} kWh medidos frente a {num(D)} kWh de diseño ({con_signo(DEV_TOT, 1)} %); {SUP} de 53 casas superan el diseño, {SUP30} por más de +30 % "
           f"y {len(BAJO)} quedan por debajo (la menor es la {baja['nombre']}, {con_signo(baja['dev'] * 100, 1)} %). "
           f"La Casa 101 ({con_signo(c101['dev'] * 100)} %) tiene una carga continua que confirma el contador del inversor; sin ella el total sería {con_signo(DEV_SIN101, 1)} %. "
           "El diseño mensual se ajusta a los días con datos (24 días en la 124, 12 en la 230, 18 en la 63 BAQ). La comparación con octubre ya no se muestra.</aside>",
           nombre="lám. 16: notas")
pants[15] = p

# resumen: el indicador de consumo del punto 4 pasa a decir lo mismo que la lámina 16
pants[1] = una(pants[1], "El consumo subió 13,7 %;", f"El consumo está {num(DEV_TOT, 1)} % sobre el diseño;", nombre="resumen: consumo")

# ----------------------------------------------------------------------------------------------
# 8e. Lámina nueva (16): impacto de los mantenimientos en el rendimiento, descontando el clima de cada zona
#     Cifras de datos/impacto_mantenimiento.json (analisis_impacto_mantenimiento.py: Metrum + irradiancia satelital GOES-19 + Plan MP 8 meses)
# ----------------------------------------------------------------------------------------------
IMP = json.loads((Path(__file__).parent / "datos" / "impacto_mantenimiento.json").read_text(encoding="utf8"))
ZN = IMP["zonas"]
assert IMP["ejecutadas"] == 37 and IMP["total"]["con_datos"] == 27 and IMP["total"]["mejoran"] == 18
assert [(z, ZN[z]["con_datos"], ZN[z]["ejecutadas"], ZN[z]["mejoran"]) for z in ("CALI", "TURBACO", "BARRANQUILLA")] == \
    [("CALI", 18, 26, 13), ("TURBACO", 6, 8, 2), ("BARRANQUILLA", 3, 3, 3)]
assert round(ZN["CALI"]["d_pr_med"], 1) == 10.0 and round(ZN["CALI"]["sens_14_todos"]["med"], 1) == 3.9 and round(ZN["TURBACO"]["d_pr_med"], 1) == -2.1
MES3 = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
NOMBRE_ZONA = {"CALI": "Cali", "TURBACO": "Turbaco", "BARRANQUILLA": "Barranquilla"}
COLOR_ZONA = {"CALI": "var(--blue)", "TURBACO": "var(--org)", "BARRANQUILLA": "var(--com)"}
pc = lambda v, d=1: f"{con_signo(v, d)} %"          # «+10,0 %»

# --- gráfico: un punto por casa, tres carriles (una zona cada uno), eje = cambio del rendimiento corregido por clima
GW, GH = 1000, 580
VX0, VX1, PX0, PX1 = -20, 40, 262.0, 976.0
ESX = (PX1 - PX0) / (VX1 - VX0)
xv = lambda v: PX0 + (v - VX0) * ESX
CARRIL = {"CALI": (6, 226), "TURBACO": (226, 396), "BARRANQUILLA": (396, 516)}
sv = [f'<svg viewBox="0 0 {GW} {GH}" width="{GW}" height="{GH}" xmlns="http://www.w3.org/2000/svg" >']
for v in range(VX0, VX1 + 1, 10):
    trazo = 'stroke="var(--ink2)" stroke-width="2.5"' if v == 0 else 'stroke="var(--rule)" stroke-width="1.5"'
    et = "0" if v == 0 else (f"+{v}" if v > 0 else f"{MENOS}{abs(v)}")
    sv.append(f'<line x1="{xv(v):.1f}" y1="6" x2="{xv(v):.1f}" y2="516" {trazo} />'
              f'<text x="{xv(v):.1f}" y="546" font-size="23" text-anchor="middle" font-weight="400" fill="var(--mut)" >{et}</text>')
sv.append('<text x="980" y="574" font-size="21" text-anchor="end" font-weight="400" fill="var(--mut)" >% de cambio del rendimiento por kWh/m², después frente a antes</text>')
orden_z = [z for z in ("CALI", "TURBACO", "BARRANQUILLA")]
nd = 0
for z in orden_z:
    top, bot = CARRIL[z]
    cy = (top + bot) / 2
    info = ZN[z]
    casas_z = sorted(((c, r) for c, r in IMP["casas"].items() if r["ciudad"] == z), key=lambda t: t[1]["d_pr"])
    assert len(casas_z) == info["con_datos"]
    sv.append(f'<line x1="0" y1="{bot}" x2="{GW}" y2="{bot}" stroke="var(--rule)" stroke-width="1.5" />')
    sv.append(f'<text x="0" y="{cy - 4:.0f}" font-size="31" text-anchor="start" font-weight="700" fill="{COLOR_ZONA[z]}" >{NOMBRE_ZONA[z]}</text>'
              f'<text x="0" y="{cy + 26:.0f}" font-size="22" text-anchor="start" font-weight="400" fill="var(--mut)" >{info["con_datos"]} de {info["ejecutadas"]} casas</text>')
    if "ic" in info:                                   # intervalo del 95 % de la mediana (bootstrap de casas)
        lo, hi = info["ic"]
        sv.append(f'<rect x="{xv(lo):.1f}" y="{top + 8}" width="{xv(hi) - xv(lo):.1f}" height="{bot - top - 16}" fill="rgba(253,228,82,.11)" rx="6" class="fi" style="--d:.5s" />')
    med = info["d_pr_med"]
    tip_med = (f"<b>{NOMBRE_ZONA[z]}: mediana {pc(med)}</b><br>{info['mejoran']} de {info['con_datos']} casas mejoran"
               + (f"<br><i>intervalo del 95 %: {pc(info['ic'][0])} a {pc(info['ic'][1])}</i>" if "ic" in info else "<br><i>pocas casas: sin intervalo</i>"))
    sv.append(f'<line x1="{xv(med):.1f}" y1="{top + 12}" x2="{xv(med):.1f}" y2="{bot - 12}" stroke="var(--solar)" stroke-width="4.5" stroke-linecap="round" class="fi hv" '
              f'style="--d:.6s" data-tip="{esc_tip(tip_med)}"/>')
    ancla, dx = ("start", 12) if xv(med) < 800 else ("end", -12)
    sv.append(f'<text x="{xv(med) + dx:.1f}" y="{top + 30}" font-size="24" text-anchor="{ancla}" font-weight="700" fill="var(--solar)" class="fi" style="--d:.8s">mediana {pc(med)}</text>')
    colocados = []
    for c, r in casas_z:                               # enjambre: el primer desplazamiento vertical libre
        x = xv(r["d_pr"] * 100)
        for dy in (0, 25, -25, 50, -50, 75, -75):
            if all((x - px) ** 2 + (cy + dy - py) ** 2 >= 25.5 ** 2 for px, py in colocados):
                break
        colocados.append((x, cy + dy))
        f_ = dt.date.fromisoformat(r["fecha"])
        tip = (f"<b>{c}</b> · visita {f_.day} {MES3[f_.month - 1]}<br>{pc(r['d_pr'] * 100)} el rendimiento por kWh/m²<br>"
               f"<i>{r['n_ant']} días antes y {r['n_des']} después sin batería llena · irradiación {pc(r['d_ghi'] * 100)}</i>")
        sv.append(f'<circle cx="{x:.1f}" cy="{cy + dy:.1f}" r="11" fill="{COLOR_ZONA[z]}" fill-opacity=".88" stroke="var(--paper)" stroke-width="2" class="pp hv" '
                  f'style="--d:{0.3 + 0.03 * nd:.2f}s" data-tip="{esc_tip(tip)}"/>')
        nd += 1
sv.append("</svg>")
grafico_m = f'<div class="rev " data-d="360" style="left:0px;top:0px;width:{GW}px;height:{GH}px;">' + "".join(sv) + "</div>"

# --- columna derecha: tabla por zona y casas de control
def fila_z(z):
    i = ZN[z]
    return (f"<tr><td>{NOMBRE_ZONA[z]}</td><td>{i['con_datos']} de {i['ejecutadas']}</td><td>{pc(i['d_ghi'])}</td><td>{pc(i['d_yield'])}</td>"
            f"<td><b>{pc(i['d_pr_med'])}</b></td><td>{i['mejoran']} de {i['con_datos']}</td></tr>")

TOT = IMP["total"]
tabla_m = ('<table class="t"><tr><th>Zona</th><th>Casas</th><th>Irradiación</th><th>Rend. bruto</th><th>Corregido</th><th>Mejoran</th></tr>'
           + "".join(fila_z(z) for z in orden_z)
           + f'<tr class="tot"><td>Total</td><td>{TOT["con_datos"]} de {IMP["ejecutadas"]}</td><td></td><td></td><td>{pc(TOT["d_pr_med"])}</td><td>{TOT["mejoran"]} de {TOT["con_datos"]}</td></tr></table>')
CT, CB = ZN["TURBACO"], ZN["BARRANQUILLA"]
derecha_m = ('<div class="rev " data-d="480" style="left:1030px;top:0px;width:698px;height:590px;">'
             '<div class="lab" style="margin-bottom:6px">Después frente a antes, mediana de las casas</div>' + tabla_m +
             '<div class="note" style="margin-top:6px">Irradiación: cambio medido por satélite en cada casa. Corregido = rendimiento por kWh/m² de irradiación.</div>'
             '<div class="card" style="margin-top:16px;padding:14px 18px;font-size:23px;line-height:1.3"><div class="lab" style="margin-bottom:6px">Casas sin mantenimiento</div>'
             f'En Turbaco ({CT["ctrl_n"]}) y Barranquilla ({CB["ctrl_n"]}) quedaron casas sin intervenir: en las mismas fechas su cambio fue '
             f'<b>{pc(CT["ctrl_med"])}</b> y <b>{pc(CB["ctrl_med"])}</b>. En Cali las 26 casas recibieron mantenimiento: no hay control, '
             'y el clima se descuenta con la irradiación de cada casa.</div></div>')

p16 = pants[15]                                          # la lámina de consumo, ya reescrita en 8d, sirve de plantilla de estilos
p16 = re_una(p16, r'<div class="pant" data-sec="Consumo"><section class="slide  t-l" data-sec="Consumo"><div class="kick rev" data-d="0">Consumo</div>',
             '<div class="pant" data-sec="Mantenimiento"><section class="slide  t-l" data-sec="Mantenimiento"><div class="kick rev" data-d="0">Mantenimiento</div>', nombre="lám. mtto: sección")
titulo_m = ('<h1 class="rev" data-d="240">Descontado el clima, el rendimiento sube <span class="res ">entre 4 y 10 %'
            '<svg viewBox="0 0 250 16" preserveAspectRatio="none" aria-hidden="true"><path d="M3 10 C 38 3, 80 14, 126 7 S 205 12, 247 5"/></svg></span>'
            ' en Cali tras el mantenimiento; en Turbaco no se ve cambio y en Barranquilla son pocas casas</h1>')
p16 = re_una(p16, r'<h1 class="rev" data-d="240">.*?</h1>', titulo_m, nombre="lám. mtto: título")
p16 = re_una(p16, r'<div class="content">.*?(?=<div class="band rev")', '<div class="content">' + grafico_m + derecha_m + "</div>", nombre="lám. mtto: contenido")
CAL = ZN["CALI"]
p16 = re_una(p16, r'<div class="t">Las casas consumen.*?</div>',
             f'<div class="t">En Cali el mantenimiento sube el rendimiento entre {num(CAL["sens_14_todos"]["med"])} % y {num(CAL["d_pr_med"])} % (13 de 18 casas), '
             f'pero solo cuenta en los días en que la batería no se llena: en Cali se llena antes de las 3 p. m. en {num(CAL["dias_bateria_llena_pct"])} % de los días y ahí manda el consumo. '
             'En Turbaco las visitas fueron del 1 al 11 de diciembre y en Barranquilla son 3 casas: aún no alcanza para concluir.</div>', nombre="lám. mtto: banda")
p16 = re_una(p16, r'<span class="src">Consumo = demanda.*?</span>',
             '<span class="src">Rendimiento = generación por balance de medidores ÷ kWp; corregido = ÷ irradiación del día en la casa (satélite GOES-19, kWh/m²). Antes: desde el 4 de nov; '
             'después: hasta el 16 de dic; sin el día de la visita ni los días con batería llena antes de las 3 p. m.; mínimo 3 días por lado. '
             'Mantenimientos: Plan MP 8 meses, fecha de ejecución real.</span>', nombre="lám. mtto: pie")
det_cali = "; ".join(f"{c}" for c in CAL["sin_datos"])
p16 = re_una(p16, r"<aside hidden>.*?</aside>",
             "<aside hidden>La lámina mide si los 37 mantenimientos ejecutados (18 nov al 11 dic) cambiaron el rendimiento de cada sistema, descontando el clima de su zona. "
             "Método: para cada casa se compara el rendimiento por kWh/m² de irradiación (rendimiento = generación del balance de medidores ÷ kWp; irradiación satelital GOES-19 en las coordenadas de la casa) "
             "antes de la visita (desde el 4 de noviembre) y después (hasta el 16 de diciembre), sin el día de la visita y sin los días en que la batería se llena antes de las 3 p. m., "
             "porque ahí la producción la limita el consumo y no el equipo. Mínimo 3 días por lado: "
             f"{TOT['con_datos']} de las {IMP['ejecutadas']} casas lo cumplen. "
             f"Cali: {pc(CAL['d_pr_med'])} de mediana ({CAL['mejoran']} de {CAL['con_datos']} casas mejoran; intervalo del 95 %: {pc(CAL['ic'][0])} a {pc(CAL['ic'][1])}). "
             f"Con la prueba más simple, 14 días antes y 14 después con todos los días, Cali queda en {pc(CAL['sens_14_todos']['med'])} ({CAL['sens_14_todos']['mejoran']} de {CAL['sens_14_todos']['n']} casas mejoran): "
             f"por eso el titular dice entre {num(CAL['sens_14_todos']['med'])} y {num(CAL['d_pr_med'])} %. "
             f"El clima: la irradiación mediana pasó de {num(CAL['h_ant'], 2)} a {num(CAL['h_des'], 2)} kWh/m² por día en Cali, de {num(CT['h_ant'], 2)} a {num(CT['h_des'], 2)} en Turbaco y de {num(CB['h_ant'], 2)} a {num(CB['h_des'], 2)} en Barranquilla; "
             f"el rendimiento bruto se movió {pc(CAL['d_yield'])}, {pc(CT['d_yield'])} y {pc(CB['d_yield'])}: parte del cambio bruto es clima. "
             f"Turbaco: {pc(CT['d_pr_med'])} ({CT['mejoran']} de {CT['con_datos']} casas mejoran), frente a {pc(CT['ctrl_med'])} de las {CT['ctrl_n']} casas sin mantenimiento; las visitas fueron del 1 al 11 de diciembre y quedan 3 a 13 días después. "
             f"Barranquilla: solo las 3 casas de Terra del 30 de noviembre ({pc(CB['d_pr_med'])}; con la prueba de 14 días {pc(CB['sens_14_todos']['med'])}): el signo cambia según la prueba, no es concluyente. "
             f"Casas de Cali sin días suficientes sin batería llena: {det_cali}. "
             "Limitaciones: antes y después no separa el mantenimiento de la lluvia que limpia los paneles ni de cambios de consumo; en Cali no hay casas de control.</aside>", nombre="lám. mtto: notas")
p16 = re_una(p16, r"<b>\d+</b>/24", "<b>16</b>/@@TOT@@", nombre="lám. mtto: numeración")
pants.insert(15, p16)
assert len(pants) == 21

# anexo A: cómo se calculó el impacto del mantenimiento (la columna izquierda tiene espacio tras «Población»)
ia = [i for i, q in enumerate(pants) if "Población.</b>" in q]
assert len(ia) == 1
pants[ia[0]] = una(pants[ia[0]], "quedan fuera del cierre.</div></div>",
                   'quedan fuera del cierre.</div><div class="rev" data-d="1020" style="margin-bottom:18px"><b style="color:var(--orgd)">Impacto del mantenimiento.</b> '
                   "Rendimiento = generación ÷ kWp; corregido por clima = rendimiento ÷ irradiación del día en la casa (satélite GOES-19). "
                   "Se compara el periodo desde el 4 de nov hasta la visita con el de la visita hasta el 16 de dic, sin el día de la visita ni los días con batería llena antes de las 3 p. m.; "
                   f"mínimo 3 días por lado ({TOT['con_datos']} de {IMP['ejecutadas']} casas). Control: casas sin mantenimiento de la misma ciudad.</div></div>",
                   nombre="anexo A: impacto del mantenimiento")

# ----------------------------------------------------------------------------------------------
# 8f. Se elimina la lámina 12 («VTI · Lo que no resuelve»: el corte del 4 dic en Cali): el cierre es de noviembre (a pedido del usuario, 17-dic)
# ----------------------------------------------------------------------------------------------
i12 = [i for i, q in enumerate(pants) if "El 4 dic en Cali un corte de 3 h 17 min" in q and "Lo que no resuelve" in q]
assert i12 == [11], i12
del pants[11]
assert len(pants) == 20
# las referencias al capítulo del VTI pasan de «láminas 6 a 12» a «6 a 11»
n_ref = 0
for i, q in enumerate(pants):
    pants[i], k = re.subn(r"láminas[\s\u00a0]6[\s\u00a0]a[\s\u00a0]12", "láminas 6 a 11", q)
    n_ref += k
assert n_ref == 4, n_ref

# ----------------------------------------------------------------------------------------------
# 9. Numeración de pie de página: secuencial (20 láminas, con la de mantenimiento en la 15, + 3 del anexo C al final)
# ----------------------------------------------------------------------------------------------
TOTAL = len(pants) + len(nuevas_c)
assert TOTAL == 23, TOTAL
assert not re.search(r"<b>\d+</b>/(?:24|@@TOT@@)", pants[0])          # la portada no lleva pie
for j in range(1, len(pants)):
    pants[j], k = re.subn(r"<b>\d+</b>/(?:24|@@TOT@@)", f"<b>{j + 1}</b>/{TOTAL}", pants[j])
    assert k == 1, (j, k)
salida = cabeza + "".join(pants)
assert "@@" not in re.sub(r"base64,[A-Za-z0-9+/=]+", "", salida.replace("@@NUM@@", "").replace("@@TOT@@", ""))

# el anexo C va al final, tras la última lámina (lo que sigue en el documento son controles y script)
ini_u = salida.rindex('<div class="pant"')
fin_u = salida.index("</aside></div>", ini_u) + len("</aside></div>")
nuevas = "".join(t.replace("@@NUM@@", str(len(pants) + i)).replace("@@TOT@@", str(TOTAL)) for i, t in enumerate(nuevas_c, start=1))
salida = salida[:fin_u] + nuevas + salida[fin_u:]
assert "@@" not in salida

open(SALIDA, "w", encoding="utf8").write(salida)
print("OK ->", SALIDA, f"({len(salida):,} caracteres)")
