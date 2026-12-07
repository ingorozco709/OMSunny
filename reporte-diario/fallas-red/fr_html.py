"""Paso 5. Genera el HTML de «Fallas de red y respaldo» a la fecha: trabajo/fallas_red_y_respaldo.html.

Parte de plantilla.html (el informe publicado el 25-nov, mismo diseño) y de trabajo/datos.json, y reemplaza las secciones con cifras
(respuesta, cuántas veces y cómo cayó, método y pie). Los textos que describen la clasificación del 25-nov (casos de Cali del 9 de julio
y del 3 de octubre, Turbaco del 19 de noviembre) son de ese informe y no cambian con los datos nuevos.
"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fr_rutas as rutas
import re, json

PLANTILLA = rutas.aqui('plantilla.html')
SALIDA = rutas.trabajo('fallas_red_y_respaldo.html')
D = json.load(open(rutas.trabajo('datos.json')))
html = open(PLANTILLA, encoding='utf-8').read()
# si la plantilla trae el envoltorio que agrega la herramienta al publicar (<!doctype>…<body>…</body></html>), se quita para que no quede duplicado
m = re.search(r'<body>\s*', html)
if m:
    html = html[m.end():]
    html, k = re.subn(r'\s*</body></html>\s*$', '\n', html); assert k == 1
assert html.lstrip().startswith('<title>Fallas de red y respaldo</title>')

def n(x): return f'{x:,}'.replace(',', '')                 # 2926 (sin separador de miles, como en el informe anterior)
def p(a, b, d=1): return f'{100*a/b:.{d}f}'.replace('.', ',') + ' %'
def w(a, b): return round(240 * a / b)                      # ancho de la barra: 2,4 px por punto porcentual

# ---- cifras
ev_corte, ev_sin = D['eventos_corte'], D['sin_corte_total']
ev_tot = D['eventos_total']
cortes, fallos, casas = D['cortes'], D['fallos'], D['casas']
dg = D['deg']; g = D['g']
assert dg['eventos'] == 42 and g['eventos'] + 32 == ev_corte
deg_ev, deg_c, deg_f = dg['eventos'], dg['cortes'], dg['fallos']
lt10, rep = D['lt10'], D['rep']
nuevo = D['new']; bq = D['bq_rafaga']
fecha_corte = D['W1_txt']                                   # p. ej. «7 dic 11:23»
dia_mes = ' '.join(fecha_corte.split(' ')[:2])               # «7 dic»
promedio = round(cortes / casas)
g4 = [x for x in D['grandes_nuevos'] if x['ciudad'] == 'CALI']
cali = g4[0] if g4 else None
assert D['senales_nuevas'] == 0, 'hay señales de red degradada en el tramo nuevo: revisar la clasificación'
assert not D['faltan_old'], D['faltan_old']

def hm(min_):
    h, m = divmod(int(min_), 60)
    return f'{h} h {m:02d} min' if h else f'{m} min'

# ---- encabezado
html = html.replace('31 may – 25 nov 2026 · 52 casas', f'31 may – {dia_mes} 2026 · {casas} casas')
assert f'· {casas} casas' in html

# ---- respuesta
MES = {'ene': 'enero', 'feb': 'febrero', 'mar': 'marzo', 'abr': 'abril', 'may': 'mayo', 'jun': 'junio', 'jul': 'julio', 'ago': 'agosto', 'sep': 'septiembre', 'oct': 'octubre', 'nov': 'noviembre', 'dic': 'diciembre'}
def dia_largo(txt):                                         # «4 dic 05:14» -> «4 de diciembre»
    d, m = txt.split(' ')[:2]
    return f'{d} de {MES[m]}'
cal = (f'<li><b>Qué cambió desde el 25 de noviembre:</b> {nuevo["eventos"]} eventos y {nuevo["cortes"]} cortes más, todos de golpe: en ese tiempo los medidores de red no registraron fases ausentes ni tensión baja por fase. '
       f'Con ellos, el respaldo en las caídas de golpe pasó de 27,4 % a {p(g["fallos"], g["cortes"])}. '
       f'Pesa la ráfaga de Barranquilla del 27 y 28 de noviembre: {bq["eventos"]} eventos y {bq["cortes"]} cortes de {bq["mediana_s"]:.0f} s de mediana, con respaldo fallido en {p(bq["fallos"], bq["cortes"], 0)}.'
       + (f' El {dia_largo(cali["ini"])}, un corte de Cali dejó sin red a {cali["casas"]} casas durante unas {hm(cali["dur_min"])}, y en {cali["fallos"]} de ellas el respaldo no funcionó.' if cali else '')
       + '</li>')
respuesta = f'''<section id="respuesta">
  <div class="kpis">
    <div class="kpi"><div class="v">{ev_tot}</div><div class="l">veces falló la red desde el 31 de mayo</div><small>{ev_corte} con corte ({cortes} cortes en total, sumando las {casas} casas) y {ev_sin} por fases sin llegar a corte total</small></div>
    <div class="kpi"><div class="v">{deg_ev}</div><div class="l">veces la red no cayó limpia</div><small>{p(deg_ev, ev_tot)} de las veces: {dg["F"]} por fases o bajando la tensión y {dg["NR"]} con otras señales de red degradada. Las otras {g["eventos"]} ({p(g["eventos"], ev_tot, 0)}) cayeron de golpe</small></div>
    <div class="kpi k-warn"><div class="v">{100*fallos/cortes:.0f} %</div><div class="l">de los cortes, el respaldo no funcionó</div><small>{fallos} de {cortes} cortes, sumando las {casas} casas</small></div>
  </div>
  <ul class="pts">
    <li><b>Sí, la red cae por fases o bajando la tensión, pero pocas veces:</b> {dg["F"]} de {ev_tot}; si se cuentan también las otras señales de red degradada, {deg_ev} ({p(deg_ev, ev_tot)}). El caso más grande fue el de Cali el 9 de julio: durante 3 h 29 min una o dos fases estuvieron ausentes sin que la red llegara a cortarse, y 18 de 22 casas se quedaron sin tensión en algún momento.</li>
    <li><b>Cuando la red se degrada, el respaldo falla más:</b> no funcionó en {p(deg_f, deg_c)} de esos cortes ({deg_f} de {deg_c}), frente a {p(g["fallos"], g["cortes"])} cuando la red cae de golpe. Si cayó por fases o bajando la tensión, {p(dg["F_fallos"], dg["F_cortes"])} ({dg["F_fallos"]} de {dg["F_cortes"]}). Un solo corte largo de Cali (3 de octubre, 8 h 51 min) pesa 21 de esos {deg_f} fallos; sin él, 34 %.</li>
    <li><b>Aun así, 9 de cada 10 respaldos que no funcionaron fueron en caídas de golpe.</b> Pesan más los cortes cortos (los de menos de 10 s fallan {p(lt10[1], lt10[0], 0)}), los cortes repetidos ({p(rep[1], rep[0], 0)}) y lo que pasa al volver la red: en {p(D["volver"], cortes, 0)} de los cortes la casa queda sin tensión unos segundos ({D["deye"][1]:.0f} s con Deye, {D["livoltek"][1]:.0f} s con Livoltek).</li>
    {cal}
  </ul>
</section>'''
html, k = re.subn(r'<section id="respuesta">.*?</section>', lambda m: respuesta, html, count=1, flags=re.S); assert k == 1

# ---- cuántas veces y cómo cayó
def fila(cls, nom, sub, ev, ev_sub, co, no_pct, clase_color, extra='', hijo=False, tot=False):
    cl = 'tipo-row' + (' hijo' if hijo else '') + (' tot' if tot else '')
    sw = f'<i class="sw {clase_color}"></i>' if clase_color and not tot else ''
    sub_h = f'<small>{sub}</small>' if sub else ''
    ev_h = f'<b>{ev}</b>' + (f'<small>{ev_sub}</small>' if ev_sub else '')
    return (f'<div class="{cl}"><div class="t-nom"><b>{sw}{nom}</b>{sub_h}</div><div class="t-ev"><span class="k">Eventos de red</span>{ev_h}</div>'
            f'<div class="t-co"><span class="k">Cortes (suma de las casas)</span><b>{co}</b></div>'
            + (f'<div class="t-no"><span class="k">El respaldo no funcionó</span>{no_pct}</div>' if no_pct else '<div class="t-no"></div>') + '</div>')
def barra(color, a, b, extra=''):
    return f'<div class="ib {color}"><i style="width:{w(a, b)}px"></i><span>{p(a, b)}{extra}</span></div>'
filas = [
    fila('g', 'De golpe', 'Sin señales de fases ausentes ni de tensión baja.', g['eventos'], f'{p(g["eventos"], ev_tot)} de los eventos', g['cortes'], barra('c-abr', g['fallos'], g['cortes']), 'c-abr'),
    fila('d', 'Red degradada', 'La red no cae limpia. Incluye los dos grupos de abajo.', deg_ev, f'{p(deg_ev, ev_tot)} de los eventos', deg_c, barra('c-neu', deg_f, deg_c), 'c-neu'),
    fila('f', 'Por fases o bajando la tensión', 'La red se fue cayendo: fases ausentes o tensión baja antes del corte, o sin llegar a un corte total.', dg['F'], f'{dg["F_con"]} con corte y {dg["F_sin"]} sin corte total', dg['F_cortes'], barra('c-pre', dg['F_fallos'], dg['F_cortes']), 'c-pre', hijo=True),
    fila('o', 'Otras señales', 'La red se cortó y la anomalía apareció después o fue de otro tipo: regreso con tensión baja, neutro faltante o secuencia de fases anómala.', dg['NR'], '', dg['NR_cortes'], barra('c-post', dg['NR_fallos'], dg['NR_cortes'], ' *'), 'c-post', hijo=True),
    fila('t', 'Total', '', ev_tot, '', cortes, barra('c-neu', fallos, cortes), '', tot=True),
]
cuantas = f'''<section id="cuantas">
  <h2>Cuántas veces y cómo cayó la red</h2>
  <div class="tipos"><div class="tipos-head"><span>Cómo cayó la red</span><span class="r">Eventos de red</span><span class="r">Cortes (suma de las casas)</span><span>El respaldo no funcionó</span></div>{"".join(filas)}</div>
  <p class="note">En los 10 eventos sin corte total no hay cortes que contar: 19 de las 31 casas afectadas perdieron la tensión en algún momento. Por eso no aparecen en la última columna.</p>
  <p class="note">* En «otras señales», 21 de los fallos son de un solo corte largo de Cali (3 de octubre, 8 h 51 min): el respaldo falló durante el corte, antes de que apareciera la tensión baja al volver la red. Sin ese corte, «otras señales» es 33 % y toda la red degradada, 34 %.</p>
</section>'''
html, k = re.subn(r'<section id="cuantas">.*?</section>', lambda m: cuantas, html, count=1, flags=re.S); assert k == 1

# ---- método y límites
metodo = f'''<section id="metodo">
  <h2>Cómo se midió</h2>
  <div class="card">
    <ul class="pts">
      <li>Un corte es cada vez que a una casa se le va la red. Se suman las {casas} casas: {cortes} cortes desde el 31 de mayo, unos {promedio} por casa en promedio. Un evento de red agrupa los cortes de varias casas de una misma ciudad que empiezan con menos de 3 min de diferencia ({ev_corte} eventos): un corte que afecta a 24 casas de Cali es 1 evento y 24 cortes. La Casa 230 (Terra) entra desde esta versión, con todo su historial (su primer corte fue el 25 de noviembre).</li>
      <li>La forma en que cayó la red sale de los eventos de los medidores de red (tensión baja o ausente por fase, neutro faltante, secuencia de fases invertida) y de la tensión por fase antes y después del corte. Los {deg_ev} eventos con red degradada son los del informe anterior (31 de mayo al 25 de noviembre); en los eventos posteriores se revisaron las {casas} casas y no hay ninguna señal de fases ausentes, tensión baja por fase, neutro faltante ni secuencia de fases anómala.</li>
      <li>El respaldo no funcionó cuando la casa se quedó a oscuras en vez de seguir alimentada por la batería. Es el mismo criterio del reporte diario: <i>Sin respaldo</i>, <i>Retardo de transferencia</i> o <i>Caída durante el respaldo</i>.</li>
      <li>Con este método se reprodujeron los totales del informe anterior (25 de noviembre, 52 casas: 430 eventos con corte, 2305 cortes y 655 respaldos que no funcionaron) y el reporte diario del 7 de diciembre (104 cortes en 20 eventos); coinciden.</li>
    </ul>
  </div>
  <h3>Límites</h3>
  <ul class="pts">
    <li>Hay pocos casos por fases: {dg["F"]} eventos en más de seis meses, y uno de ellos (Turbaco, 19 de noviembre) tiene 16 de los {dg["F_cortes"]} cortes. Los porcentajes de ese grupo tienen mucho margen.</li>
    <li>«De golpe» quiere decir «sin señales». Antes del 21 de octubre la tensión por fase se guardaba cada 15 min, así que una caída lenta y corta pudo no quedar registrada.</li>
    <li>El resultado dice si la casa perdió la tensión, no por qué: no separa un problema de configuración del inversor de uno de cableado o de la red.</li>
  </ul>
</section>'''
html, k = re.subn(r'<section id="metodo">.*?</section>', lambda m: metodo, html, count=1, flags=re.S); assert k == 1

# ---- pie
pie = (f'<footer>\n  Fuente: Metrum (eventos y telemetría de los medidores de red, medidores solares e inversores de las {casas} casas del reporte diario; solo lectura). '
       f'Datos hasta el {fecha_corte} (hora de Bogotá). El respaldo se calculó con las reglas del reporte diario, aplicadas a todos los cortes desde el 31 de mayo.\n</footer>')
html, k = re.subn(r'<footer>.*?</footer>', lambda m: pie, html, count=1, flags=re.S); assert k == 1

open(SALIDA, 'w', encoding='utf-8').write(html)
print('escrito', SALIDA, len(html), 'bytes')
