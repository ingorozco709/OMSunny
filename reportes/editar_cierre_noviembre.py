#!/usr/bin/env python3
"""Aplica a la presentación interactiva «Cierre operativo noviembre 2026» los cambios pedidos el 17-dic-2026.

Uso:  python3 editar_cierre_noviembre.py ORIGINAL.html SALIDA.html

No toca Metrum ni recalcula nada: solo edita el HTML. Cada reemplazo exige que su anclaje coincida
exactamente las veces esperadas; si no, se detiene sin escribir la salida.
"""
import re
import sys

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
             "respaldo, evolución con los VTI, batería, generación, consumo y decisiones.", nombre="meta description")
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
# 8. Eliminar las hojas de Equipos (17, 18) y de Seguimiento (19) (punto 11); «Decisiones» se conserva
# ----------------------------------------------------------------------------------------------
for i in (16, 17, 18):
    assert re.search(r'data-sec="(Equipos|Seguimiento)"', pants[i][:80]), i
    assert "Seguimiento</div>" in pants[i] or "Equipos</div>" in pants[i] or "Calidad de datos</div>" in pants[i], i
assert 'class="kick rev" data-d="0">Decisiones' in pants[19]
pants = pants[:16] + pants[19:]
assert len(pants) == 21

# la lámina de decisiones queda sola en su sección: se llama «Decisiones»
p = pants[16]
p = una(p, '<div class="pant" data-sec="Seguimiento"><section class="slide  t-l" data-sec="Seguimiento">',
        '<div class="pant" data-sec="Decisiones"><section class="slide  t-l" data-sec="Decisiones">', nombre="sección decisiones")
# Casa 205 (inversor cambiado en diciembre por garantía) y Casa 101 (visita)
p = una(p, ": visitar nueve casas, fijar una meta de noches en el piso y adoptar el patrón mensual",
        ": visitar ocho casas, fijar una meta de noches en el piso y adoptar el patrón mensual", nombre="decisiones: título")
p = una(p, "Visita técnica a las Casas 205 y 101 (Terra by Kaia): revisar la transferencia con la batería cargada",
        "Casa 205: inversor cambiado en diciembre por garantía (falla al pasar a offgrid). Casa 101 (Terra by Kaia): visita técnica para revisar la transferencia con la batería cargada",
        nombre="decisiones: fila 1")
p = una(p, "2,35 h sin tensión (42 % del mes)",
        "2,35 h sin tensión (42 % del mes): 1,93 h la 205 y 0,41 h la 101", nombre="decisiones: impacto 1")
p = una(p, "<b>Aprobar visitas técnicas a 9 casas:</b> 205, 101, 18Ap, 10p, 15p, 23p, 60p, 415p y 435p.",
        "<b>Aprobar visitas técnicas a 8 casas:</b> 101, 18Ap, 10p, 15p, 23p, 60p, 415p y 435p. El inversor de la 205 ya se cambió en diciembre por garantía.",
        nombre="decisiones: decisión 1")
p = una(p, "tres son de respaldo (láminas 5 y 17), una de generación (lámina 14), una de medición (lámina 18) y una de los VTI (láminas 6 a 12).",
        "tres son de respaldo (lámina 5), una de generación (lámina 14), una de medición (contadores Deye congelados) y una de los VTI (láminas 6 a 12).",
        nombre="decisiones: notas refs")
p = una(p, "sin visitas no se cierran los casos de la 205, la 101 y la 18Ap;",
        "sin visitas no se cierran los casos de la 101 y la 18Ap (la 205 quedó resuelta con el cambio del inversor en diciembre, por garantía);",
        nombre="decisiones: notas 205")
pants[16] = p

# referencia a la lámina de decisiones (era la 20, ahora la 17); está en las notas de la lámina de respaldo
for i, p in enumerate(pants):
    if "Las decisiones del comité están en la lámina 20." in p:
        pants[i] = una(p, "Las decisiones del comité están en la lámina 20.", "Las decisiones del comité están en la lámina 17.", nombre="ref lámina 20")
        break
else:
    sys.exit("no se encontró la referencia a la lámina 20")

# ----------------------------------------------------------------------------------------------
# 9. Numeración de pie de página: N/24 -> N'/21
# ----------------------------------------------------------------------------------------------
salida = cabeza + "".join(pants)
viejos = re.findall(r"<b>(\d+)</b>/24", salida)
assert len(viejos) == 20, len(viejos)     # 20 láminas con pie (la portada no lo lleva)


def nuevo_n(m):
    n = int(m.group(1))
    return f"<b>{n if n <= 16 else n - 3}</b>/21"


salida = re.sub(r"<b>(\d+)</b>/24", nuevo_n, salida)
assert "/24" not in re.sub(r"base64,[A-Za-z0-9+/=]+", "", salida)

open(SALIDA, "w", encoding="utf8").write(salida)
print("OK ->", SALIDA, f"({len(salida):,} caracteres)")
