# Genera el HTML del reporte diario. Se ejecuta dentro de reporte_diario.py (comparte sus funciones y constantes).

EXTRA_CSS = """
table.dt th{font-size:9.5px;letter-spacing:0;line-height:1.5;padding:10px 8px 8px;min-width:70px;white-space:nowrap}
table.dt th:first-child{min-width:120px}
table.dt td,table.dt th{padding-inline:6px;font-size:12.5px} table.dt th{white-space:normal;line-height:1.25;vertical-align:bottom}
table.dt td.n{white-space:nowrap} table.dt td small{white-space:nowrap}
tr.ciudad td{background:var(--line2);font-family:var(--f-d);font-weight:600;font-size:14px;letter-spacing:.02em}
.status.ok{background:var(--isl-bg);color:var(--good);border-color:var(--good)} .status.ok i{background:var(--good)}
.status.warn{background:var(--warn-bg);color:var(--warn-ink);border-color:var(--warn)} .status.warn i{background:var(--warn)}
.bar{display:block;height:9px;background:var(--accent);border-radius:2px;min-width:2px} .bar.crit{background:var(--crit)} .bar.warn{background:var(--ser)}
ul.pts{margin:0;padding:0;list-style:none;display:flex;flex-direction:column;gap:10px}
ul.pts li{display:flex;gap:10px;align-items:flex-start;font-size:14.5px;max-width:none}
ul.pts li .pill{flex:none;margin-top:2px}
details{border:1px solid var(--line);border-radius:6px;padding:10px 14px;background:var(--surface)}
details summary{cursor:pointer;font-weight:600}
table.dt th{font-size:9.5px;letter-spacing:0;line-height:1.5;padding:10px 8px 8px;min-width:70px;white-space:nowrap}
table.dt th:first-child{min-width:120px}
h1 .gh{font-size:.42em;font-weight:500;color:var(--muted);white-space:nowrap}
.sema{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px}
.sm-card{background:var(--surface);border:1px solid var(--line);border-left:6px solid var(--line);border-radius:6px;padding:12px 14px;min-width:0;display:flex;flex-direction:column;gap:2px}
.sm-card.g{border-left-color:var(--good)} .sm-card.w{border-left-color:var(--warn)} .sm-card.c{border-left-color:var(--crit)} .sm-card.n{border-left-color:var(--muted)}
.sm-card .t{display:flex;gap:8px;align-items:center;font-weight:600;font-size:13.5px}
.sm-card .ic{display:inline-flex;align-items:center;justify-content:center;width:20px;height:20px;border-radius:50%;font-size:12px;font-weight:700;color:#fff;background:var(--muted)}
.sm-card.g .ic{background:var(--good)} .sm-card.w .ic{background:var(--warn);color:#2a1d00} .sm-card.c .ic{background:var(--crit)}
.sm-card .v{font-family:var(--f-d);font-size:36px;font-weight:700;line-height:1.05;font-variant-numeric:tabular-nums}
.sm-card small{color:var(--muted);font-size:11.5px;font-family:var(--f-m);white-space:normal}
svg rect.tl.g{fill:var(--good)} svg rect.tl.g.lite{fill:var(--good);opacity:.55} svg rect.tl.w{fill:var(--warn)} svg rect.tl.c{fill:var(--crit)} svg rect.tl.n{fill:var(--muted);opacity:.5}
h3 .h3s{font-family:var(--f-b);font-size:12.5px;font-weight:400;color:var(--muted);margin-left:6px}
svg text.soc-t.out{fill:var(--ink2)} svg text.soc-t.sm{font-size:8.5px;letter-spacing:-.2px}
svg text.soc-t{font-family:var(--f-m);font-size:9.5px;font-weight:600;fill:#fff;pointer-events:none}
svg .bat{fill:none;stroke:#fff;stroke-width:1;pointer-events:none} svg .bat-f{fill:#fff;pointer-events:none} svg .bat.out{stroke:var(--ink2)} svg .bat-f.out{fill:var(--ink2)}
.legend svg.bat-lg{vertical-align:-1px} .legend svg.bat-lg .bat{stroke:var(--ink2)} .legend svg.bat-lg .bat-f{fill:var(--ink2)}
svg rect.tl{stroke:var(--surface);stroke-width:1} svg rect.tl:hover{stroke:var(--ink);stroke-width:1.5}
svg .pat{stroke:var(--ink2);stroke-width:1.6} svg .lim{stroke:var(--warn);stroke-width:1.6;stroke-dasharray:5 4}
svg circle.yd{stroke:var(--surface);stroke-width:2} svg circle.yd.ok{fill:var(--accent)} svg circle.yd.w{fill:var(--warn)} svg circle.yd:hover{stroke:var(--ink)}
.legend i.lg{width:14px;height:10px;border-radius:2px;display:inline-block} .legend i.lg.g{background:var(--good)} .legend i.lg.g.lite{opacity:.55} .legend i.lg.w{background:var(--warn)} .legend i.lg.c{background:var(--crit)} .legend i.lg.n{background:var(--muted);opacity:.5}
.legend i.dotl{width:10px;height:10px;border-radius:50%;display:inline-block} .legend i.dotl.ok{background:var(--accent)} .legend i.dotl.w{background:var(--warn)}
.sm-card .v .de{font-size:16px;font-weight:600;color:var(--ink2)}
.sm-card .kv{display:flex;justify-content:space-between;gap:8px;font-size:12.5px;border-top:1px solid var(--line2);padding-top:3px;margin-top:3px} .sm-card .kv span{color:var(--ink2)} .sm-card .kv b{font-variant-numeric:tabular-nums}
svg rect.gb.gen{fill:var(--accent)} svg rect.gb.con{fill:var(--muted);opacity:.55}
svg rect.hb.g{fill:var(--good)} svg rect.hb.a{fill:var(--accent)} svg rect.hb.w{fill:var(--warn)} svg rect.hb.c{fill:var(--crit)}
svg polyline.sl{fill:none;stroke:var(--muted);stroke-width:1.2;opacity:.45;stroke-linejoin:round} svg polyline.sl:hover{opacity:1;stroke-width:2}
svg polyline.sl.hi{stroke:var(--crit);stroke-width:2.4;opacity:1}
svg rect.band{fill:var(--crit-bg);opacity:.7}
.legend i.lg.gen{background:var(--accent)} .legend i.lg.con{background:var(--muted);opacity:.55} .legend i.lg.gris{background:var(--muted);opacity:.45;height:3px} .legend i.lg.band{background:var(--crit-bg);border:1px solid var(--line)}
svg line.dl2{stroke:var(--accent);stroke-width:2.2} svg line.dl2.r{stroke:var(--crit)}
svg line.mn{stroke:var(--ink);stroke-width:2} svg line.mn.r{stroke:var(--crit)}
svg circle.d0{fill:var(--surface);stroke:var(--ink2);stroke-width:2}
svg circle.d1{fill:var(--accent);stroke:var(--surface);stroke-width:1.5} svg circle.d1.r{fill:var(--crit)}
svg text.soc-n{font-family:var(--f-m);font-size:11px;fill:var(--ink2)}
svg rect.hit,svg rect.hitb{fill:transparent} svg g.hg:hover rect.hitb{fill:var(--line2);opacity:.7} svg g.dm:hover rect.hit{fill:var(--line2);opacity:.7}
.legend i.dotl.hueco{background:var(--surface);border:2px solid var(--ink2);box-sizing:border-box} .legend i.lg.marca{width:3px;height:12px;background:var(--ink)}
svg rect.hm.g{fill:var(--good)} svg rect.hm.w{fill:var(--warn)} svg rect.hm.c{fill:var(--crit)} svg rect.hm.n{fill:var(--line2)} svg rect.hm.sd{fill:var(--muted);opacity:.5}
svg text.hmt{font-family:var(--f-m);font-size:10px;font-weight:600;fill:#fff;pointer-events:none} svg text.hmt.w{fill:#2a1d00} svg text.hmt.n{fill:var(--muted)} svg text.hmt.sd{fill:var(--ink)}
.causa-f{margin-top:12px;padding:8px 12px;border-left:3px solid var(--crit);background:var(--crit-bg);border-radius:0 4px 4px 0;font-size:13.5px;color:var(--ink2);min-width:0;overflow-wrap:anywhere} .causa-f .causa-t{font-weight:600;color:var(--crit-ink);margin-bottom:4px} .causa-f div+div{margin-top:3px} .causa-f b{color:var(--ink)} .causa-f .note{margin-top:6px}
svg circle.yd.t{fill:var(--accent);opacity:.55}
.legend i.lg.vacia{background:var(--line2);border:1px solid var(--line)} .legend i.lg.a{background:var(--accent)} .legend i.dotl.t{background:var(--accent);opacity:.55}
.soc-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:6px 22px}
.soc-row{display:flex;align-items:center;gap:8px;font-size:12.5px}
.soc-row .sn{width:74px;flex:none;white-space:nowrap}
.soc-row .soc{flex:1;min-width:0}
"""

# Tooltips en pantallas táctiles: el <title> de las gráficas solo sale con el cursor; en el celular, al tocar una barra, un punto o una celda
# se muestra el mismo texto en un recuadro flotante (se oculta al tocar en otro lado o a los 8 s). En equipos con cursor no hace nada.
TOUCH_JS = """(function(){
if(!window.matchMedia||!window.matchMedia('(hover: none)').matches)return;
var tip=document.createElement('div');
tip.setAttribute('role','tooltip');
tip.style.cssText='position:fixed;z-index:9999;display:none;max-width:min(86vw,360px);padding:8px 10px;border-radius:6px;background:var(--ink,#14212b);color:var(--surface,#fff);font:12.5px/1.4 var(--f-b,sans-serif);box-shadow:0 2px 10px rgba(0,0,0,.3);pointer-events:none';
document.body.appendChild(tip);
var timer=null;
function texto(el){
  while(el&&el!==document.body){
    if(el.getAttribute&&el.getAttribute('title'))return el.getAttribute('title');
    var t=el.querySelector&&el.querySelector(':scope > title');
    if(t&&t.textContent)return t.textContent;
    el=el.parentNode;
  }
  return '';
}
function ocultar(){tip.style.display='none';if(timer){clearTimeout(timer);timer=null;}}
document.addEventListener('click',function(e){
  var tx=texto(e.target);
  if(!tx){ocultar();return;}
  tip.textContent=tx;tip.style.display='block';
  var w=tip.offsetWidth,h=tip.offsetHeight,vw=window.innerWidth;
  var x=Math.min(Math.max(8,e.clientX-w/2),vw-w-8);
  var y=e.clientY-h-14; if(y<8)y=e.clientY+18;
  tip.style.left=x+'px';tip.style.top=y+'px';
  if(timer)clearTimeout(timer);timer=setTimeout(ocultar,8000);
},true);
window.addEventListener('scroll',ocultar,{passive:true});
})();"""

try:                         # mapa de los sistemas (mapa_sistemas.py): opcional; si el módulo falla, el reporte sale sin él
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    import mapa_sistemas as MAPA
except Exception as _e_mapa:
    MAPA = None
    print(f"aviso: el mapa de sistemas no está disponible ({_e_mapa})", file=sys.stderr)
try:                         # mapa único con zoom (mapa_zoom.py): opcional; si falla, el reporte usa los recuadros de mapa_sistemas.py
    import mapa_zoom as MAPAZ
except Exception as _e_mz:
    MAPAZ = None
    print(f"aviso: el mapa con zoom no está disponible ({_e_mz})", file=sys.stderr)

MICRO_CORTE_MAX = 60    # s: un hueco de tensión a mitad del corte (tipo "durante": ni al caer ni al volver la red) de hasta esta duración (1 min incluido) es un "micro corte" y su franja roja lleva una etiqueta oculta (cursor o toque) con los segundos que duró; el medidor da la hora en segundos enteros, así que 59 s y 60 s no se distinguen

def es_micro_corte(h):
    """Interrupción intermedia (la casa sin tensión con la red ya caída) de MICRO_CORTE_MAX segundos o menos; se juzga por la duración total del hueco."""
    return h.get("tipo") == "durante" and int(round(h.get("h_d", h["d"]))) <= MICRO_CORTE_MAX     # en segundos enteros, los mismos que muestra la etiqueta: el hueco de 60,003 s de la Casa 63 cuenta como 60 s

def etiqueta_micro_corte(h):
    return f"Micro corte · {max(1, int(round(h.get('h_d', h['d']))))} s"

YIELD_ALERTA = 0.90  # por debajo de esta fracción del yield patrón de la región: alerta "baja vs patrón" y línea punteada de la gráfica de yield
VISUAL = True       # panel gráfico "Vista rápida" (semáforo, línea de tiempo, baterías y yield); False lo quita

# logo del portafolio Sunny (Powered by Promigas) para el fondo oscuro: logo_sunny.svg (vectorial, nítido en cualquier tamaño; lo genera
# logo_a_vectorial.py desde logo_sunny_original.png) o, si falta, logo_sunny.png (logo_a_oscuro.py); va embebido como data URI en la esquina
# superior derecha del encabezado de los reportes
def _logo_html():
    import base64
    for nombre, mime in (("logo_sunny.svg", "image/svg+xml"), ("logo_sunny.png", "image/png")):
        try:
            with open(os.path.join(HERE, nombre), "rb") as f:
                datos = f.read()
        except OSError:
            continue
        return f'<img class="logo" src="data:{mime};base64,{base64.b64encode(datos).decode()}" alt="Sunny, powered by Promigas" width="235" height="84">'
    return ""
LOGO = _logo_html()

# ------------------------------------------------------------------ medidores circulares del resumen (meta frente a realidad)
import math
G_A0, G_BARRIDO = 135.0, 270.0     # el medidor abre por abajo: arranca a las 7:30 del reloj y barre 270° en sentido horario
G_GRAVE = 0.75                     # por debajo de esta fracción de la meta el medidor pasa de ámbar a naranja (YIELD_ALERTA, 90 %, es el paso de verde a ámbar)

METAS = {                          # metas de los indicadores del resumen; None = sin meta definida (el medidor solo muestra la realidad)
    "sin_cortes": 100.0,           # % de sistemas sin cortes de red (propuesta, por confirmar)
    "respaldo": 99.0,              # % del tiempo de corte con tensión en la casa: el umbral de «Respaldo total» del reporte
    "generacion": "patron",        # kWh: meta = el 100 % del yield patrón del mes, sistema por sistema (Σ kWp × patrón de su región × factor del mes ÷ 365) × los días de la ventana (instrucción del usuario, 27-nov); alerta en el 90 %
    "yield": "patron",             # kWh/kWp·año: yield patrón del mes de la región (Cali / costa: patrón anual × factor del mes) ponderado por la kWp de cada región
    "cobertura": 90.0,             # % de cobertura solar (generación FV ÷ consumo de los clientes): meta dada por el usuario
    "exportacion": 1.0,            # kWh por día de todo el portafolio (meta del usuario, 22 oct); el medidor la multiplica por los días de la ventana y el acumulado del mes queda como texto
}

EXTRA_CSS += """
.gauges{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
@media (min-width:1500px){.gauges{grid-template-columns:repeat(6,minmax(0,1fr))}}
@media (max-width:640px){.gauges{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:440px){.gauges{grid-template-columns:minmax(0,1fr)}}
.gcard{--gc:var(--accent);background:var(--surface);border:1px solid var(--line);border-radius:6px;padding:12px 14px 14px;margin:0;min-width:0;
  display:grid;grid-template-columns:minmax(0,1fr);grid-template-areas:"t" "fig" "st" "rm" "d";justify-items:center;align-content:start;row-gap:6px}
.gcard.g-good{--gc:var(--good)} .gcard.g-warn{--gc:var(--warn)} .gcard.g-ser{--gc:var(--ser)} .gcard.g-crit{--gc:var(--crit)} .gcard.g-neu{--gc:var(--accent)}
.gcard h3{grid-area:t;justify-self:start;font-size:18px;line-height:1.2}
.g-fig{grid-area:fig;width:100%;max-width:215px;margin:0}
.g-fig svg{display:block;width:100%;height:auto}
.g-st{grid-area:st;display:inline-flex;align-items:center;gap:7px;font-size:13.5px;font-weight:600;color:var(--ink);text-align:center}
.g-st i{font-style:normal;font-size:14px;line-height:1;color:var(--gc)}
.g-rm{grid-area:rm;display:grid;grid-template-columns:1fr 1fr;gap:6px 20px;margin:0;width:100%;max-width:300px}
.g-rm>div{display:flex;flex-direction:column;gap:1px;min-width:0}
.g-rm dt{display:flex;align-items:center;gap:6px;font-family:var(--f-m);font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted)}
.g-rm dd{margin:0;font-size:15px;font-weight:600;color:var(--ink);font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
.g-rm dd small{font-size:12px;font-weight:400;color:var(--ink2);white-space:nowrap}
.k-real{width:9px;height:9px;border-radius:50%;background:var(--gc);display:inline-block}
.k-meta{width:3px;height:12px;border-radius:1px;background:var(--ink);display:inline-block}
.g-d{grid-area:d;margin:0;font-size:12.5px;line-height:1.4;color:var(--ink2);text-align:center;max-width:34ch}
.g-ley{margin:0;font-size:12.5px;color:var(--muted);display:flex;flex-wrap:wrap;gap:4px 18px}
.g-ley span{display:inline-flex;align-items:center;gap:6px}
.g-ley .k-al{width:3px;height:10px;border-radius:1px;background:var(--muted);display:inline-block}
.gsvg .g-track{fill:none;stroke:var(--gc);stroke-opacity:.2;stroke-linecap:round}
.gsvg .g-val{fill:none;stroke:var(--gc);stroke-linecap:round}
.gsvg .g-mk{stroke:var(--ink);stroke-width:2.5;stroke-linecap:round}
.gsvg .g-mk-bg{stroke:var(--surface);stroke-width:6.5;stroke-linecap:round}
.gsvg .g-al{stroke:var(--muted);stroke-width:1.6;stroke-linecap:round}
.gsvg .g-v{font-family:var(--f-d);font-weight:700;fill:var(--ink)}
.gsvg .g-v2{font-family:var(--f-d);font-weight:600;font-size:19px;fill:var(--ink2)}
.gsvg .g-u{font-family:var(--f-m);font-size:12px;fill:var(--ink2)}
.gsvg .g-e{font-family:var(--f-m);font-size:10.5px;fill:var(--muted)}
@media (max-width:440px){
  .gcard{grid-template-columns:136px minmax(0,1fr);grid-template-areas:"fig t" "fig st" "fig rm" "d d";justify-items:start;align-items:center;column-gap:12px;padding:12px 14px}
  .g-rm{grid-template-columns:1fr 1fr;gap:4px 10px;max-width:none}
  .g-rm dd{font-size:13px}
  .g-st{text-align:left}
  .g-d{text-align:left;max-width:none}
}
"""

def _pt(cx, cy, r, ang):
    a = math.radians(ang)
    return cx + r * math.cos(a), cy + r * math.sin(a)

def _arco(cx, cy, r, a0, a1):
    x0, y0 = _pt(cx, cy, r, a0); x1, y1 = _pt(cx, cy, r, a1)
    return f"M{x0:.2f} {y0:.2f}A{r:g} {r:g} 0 {1 if a1 - a0 > 180 else 0} 1 {x1:.2f} {y1:.2f}"

def _medidor(titulo, centro, unidad, f_real, f_meta, f_alerta, estado, icono, estado_txt, real_txt, meta_txt, desc, tip, escala=("0", ""), meta_nota=""):
    """Tarjeta con un medidor circular. El arco coloreado es la realidad; la marca clara, la meta; la marca tenue, el umbral de alerta.
    f_real, f_meta y f_alerta son fracciones (0 a 1) de la escala del medidor; None = no se dibuja."""
    cx, cy, r, w = 110.0, 100.0, 76.0, 13.0
    s = [f'<svg viewBox="0 0 220 180" class="gsvg" role="img" aria-label="{esc(titulo)}: real {esc(real_txt)}, meta {esc(meta_txt)}. {esc(estado_txt)}"><title>{esc(tip)}</title>']
    s.append(f'<path class="g-track" d="{_arco(cx, cy, r, G_A0, G_A0 + G_BARRIDO)}" stroke-width="{w:g}"/>')
    if f_real is not None and f_real > 0.004:
        s.append(f'<path class="g-val" d="{_arco(cx, cy, r, G_A0, G_A0 + G_BARRIDO * min(1.0, f_real))}" stroke-width="{w:g}"/>')
    for f, cls, largo in ((f_alerta, "g-al", 8.5), (f_meta, "g-mk", 12.0)):
        if f is None:
            continue
        a = G_A0 + G_BARRIDO * min(1.0, max(0.0, f))
        x0, y0 = _pt(cx, cy, r - largo, a); x1, y1 = _pt(cx, cy, r + largo, a)
        if cls == "g-mk":
            s.append(f'<line class="g-mk-bg" x1="{x0:.2f}" y1="{y0:.2f}" x2="{x1:.2f}" y2="{y1:.2f}"/>')
        s.append(f'<line class="{cls}" x1="{x0:.2f}" y1="{y0:.2f}" x2="{x1:.2f}" y2="{y1:.2f}"/>')
    grande, chico = (centro if isinstance(centro, tuple) else (centro, ""))
    tam = 40 if len(grande) <= 4 else (34 if len(grande) == 5 else 29)
    s.append(f'<text class="g-v" x="{cx:g}" y="{cy + 10:g}" text-anchor="middle" style="font-size:{tam}px">{esc(grande)}' + (f'<tspan class="g-v2">{esc(chico)}</tspan>' if chico else '') + '</text>')
    if unidad:
        s.append(f'<text class="g-u" x="{cx:g}" y="{cy + 31:g}" text-anchor="middle">{esc(unidad)}</text>')
    xa, ya = _pt(cx, cy, r, G_A0); xb, yb = _pt(cx, cy, r, G_A0 + G_BARRIDO)
    s.append(f'<text class="g-e" x="{xa:.1f}" y="{ya + 24:.1f}" text-anchor="middle">{esc(escala[0])}</text><text class="g-e" x="{xb:.1f}" y="{yb + 24:.1f}" text-anchor="middle">{esc(escala[1])}</text>')
    s.append('</svg>')
    meta_html = f'<dd>{esc(meta_txt)}' + (f' <small>{esc(meta_nota)}</small>' if meta_nota else '') + '</dd>'
    st_html = (('<div class="g-st">' + (f'<i aria-hidden="true">{icono}</i>' if icono else '') + f'<span>{esc(estado_txt)}</span></div>') if estado_txt else '')
    return (f'<figure class="gcard g-{estado}" title="{esc(tip)}"><h3>{esc(titulo)}</h3><div class="g-fig">{"".join(s)}</div>' + st_html +
            f'<dl class="g-rm"><div><dt><span class="k-real"></span>Real</dt><dd>{esc(real_txt)}</dd></div><div><dt><span class="k-meta"></span>Meta</dt>{meta_html}</div></dl>'
            f'<p class="g-d">{esc(desc)}</p></figure>')

def _estado_ratio(r):
    """Estado de un indicador contra su meta: verde desde YIELD_ALERTA (90 %) de la meta, ámbar hasta G_GRAVE (75 %), naranja por debajo."""
    return ("good", "✓") if r >= YIELD_ALERTA else (("warn", "▲") if r >= G_GRAVE else ("ser", "✕"))


def _kwh(x, n=1):
    return "—" if x is None else dec(x, n)


def _dia(d0):
    d = fecha_bog(d0)
    return f"{DIAS[d.weekday()][:3]} {d.day} {MESES[d.month-1]}"


def _pl(n, uno, varios):
    return f"{n} {uno if n == 1 else varios}"


ALIAS_CIUDAD = {}      # reporte de un solo conjunto (--zona): el nombre que se muestra en lugar de la ciudad es el del conjunto; vacío en los demás reportes


def _nc(c):
    """Nombre de la ciudad para mostrar: el del conjunto en un reporte de un solo conjunto (--zona), si no la ciudad con mayúscula inicial."""
    return ALIAS_CIUDAD.get(c) or c.title()


def _nc_corto(c):
    """Etiqueta corta de la ciudad (columnas del mapa de calor): «B/quilla», los 9 primeros caracteres o, en un reporte de un solo conjunto, la primera palabra del conjunto."""
    if ALIAS_CIUDAD.get(c):
        return ALIAS_CIUDAD[c].split()[0][:9]
    return "B/quilla" if c.upper().startswith("BARRANQ") else c.title()[:9]


def _pill(nivel, txt):
    return f'<span class="pill {nivel}">{esc(txt)}</span>'


MODO_ES = {"normal": "operando", "throttled": "operando", "standby": "en espera", "activating": "activando", "shutting_down": "apagándose", "fault": "falla", "alarm": "alarma"}   # invrun -> texto
CODIGO_ACTIVO_MS = 15 * 60000    # un código de evento del inversor en los 15 min anteriores al corte cuenta como una falla en curso


def _nota_abierto(c):
    """Nota de un corte abierto (sin `pr` al corte del reporte): su veredicto es provisional; si el inversor dejó de reportar se dice desde cuándo (con «sin dato» la causa ya lo dice)."""
    if c.get("sin_reporte") and not c.get("sin_dato"):
        return f"provisional: el corte sigue abierto y el inversor dejó de reportar a las {hb(c['sin_reporte'])}"
    return "provisional: el corte sigue abierto"


def _estado_mapa(R, W1, solo_bat=False):
    """Niveles de un sistema para el mapa ({"e": nivel, "y": nivel, "b": nivel}) y el texto del cursor. Niveles: c (rojo), s (naranja), w (ámbar), o (gris) y g (verde).
    Vista «Estado» (e), decisión del usuario del 4-nov: un solo estado por sistema, al momento del reporte y sin combinar: g = operativo; s = off-grid (el inversor sin entrada de red: corte de red en curso o
    inversor aislado); o = desconectado (el inversor sin datos hace más de 2 h al corte, o el gateway offline); c = falla (el inversor en modo falla o alarma, o con un código de evento en los 15 min anteriores
    al corte). Si coinciden varias condiciones manda la primera de: desconectado (no se sabe más), falla y off-grid. Los cortes de red de la ventana, la batería en reserva y la falta de producción no son estados
    de esta vista: están en «Puntos más relevantes», en «Batería» y en «Rendimiento». Vista «Rendimiento» (y): yield frente al patrón de la región (YIELD_ALERTA y G_GRAVE). Vista «Batería» (b): SOC al corte."""
    s = R["sys"]
    soc, fl, ratio = R.get("soc_ult"), R.get("flag"), R.get("ratio")
    ui, gw, ru = (R.get("ult") or {}).get("inv"), R.get("gw"), R.get("run_ult")
    modo = ru[1] if ru else None
    cods = sorted({v for t, v in (R.get("codigos") or []) if W1 - t <= CODIGO_ACTIVO_MS})
    gw_off = bool(gw and gw[1] == "offline" and (ui is None or gw[0] >= ui))      # el gateway quedó offline después del último dato del inversor
    if ui is None or W1 - ui > 2 * 3600000 or gw_off:
        ne = "o"
        est = "desconectado (" + (f"gateway offline desde {hbd(gw[0])}" if gw_off else (f"último dato del inversor {hbd(ui)}" if ui else "sin registro del inversor"))
        if R.get("en_curso") and (R.get("sin_reporte") or ui):        # el inversor calló con la red en 0 V: el sistema sigue sin red desde su último dato (corte en curso), aunque el mapa lo pinte como desconectado
            est += f"; su último dato, {hbd(R.get('sin_reporte') or ui)}, marcaba la red en 0 V: corte de red en curso"
        est += ")"
    elif modo in ("fault", "alarm") or cods:
        ne = "c"
        det = "; ".join(x for x in ((f"inversor en modo {MODO_ES[modo]} ({hbd(ru[0])})" if modo in ("fault", "alarm") else ""), (("código de evento " + ", ".join(cods)) if cods else "")) if x)
        est = f"falla ({det})"
    elif R.get("en_curso") or R.get("aislado"):
        ne = "s"
        est = "off-grid (" + ((f"corte de red en curso: el inversor dejó de reportar a las {hb(R['sin_reporte'])} con la red en 0 V" + ("; el medidor de la casa marca tensión" if R.get("bess") else "") if R.get("sin_reporte")
                               else "corte de red en curso: el inversor no tiene entrada de red" + ("; la batería respalda la casa" if R.get("bess") else "")) if R.get("en_curso")
                              else "inversor aislado: sin entrada de red (menos de 5 V) mientras el medidor de red marca tensión; hay que revisar el inversor o su breaker de entrada") + ")"
    else:
        ne = "g"
        est = "operativo" + (f" (inversor {MODO_ES.get(modo, modo)})" if modo and MODO_ES.get(modo, modo) != "operando" else "")
    reserva = bool(soc and soc[1] <= RESERVA)
    if solo_bat or (ratio is None and not (fl and fl[1] == "sin producción")):
        ny = "o"
    elif fl and fl[1] == "sin producción":
        ny = "c"
    else:
        ny = "g" if ratio >= YIELD_ALERTA else ("w" if ratio >= G_GRAVE else "s")
    nb = "o" if not soc else ("s" if soc[1] <= RESERVA else ("w" if soc[1] <= 50 else "g"))
    zona_txt = (MAPA.titulo if MAPA else str.title)(s.get("zona_gw") or s["zona"] or "")
    tip = f"{s['casa']} · {zona_txt} ({s['ciudad'].title()})" if zona_txt else f"{s['casa']} ({s['ciudad'].title()})"
    tip += " · solo baterías" if solo_bat else ""
    tip += "\nEstado: " + est
    if solo_bat:
        tip += "\nRendimiento: sin FV"
    elif ratio is not None:
        tip += f"\nRendimiento: {100 * ratio:.0f} % del patrón" + (f" ({fl[1]})" if fl and fl[0] == "warn" else "")
    else:
        tip += "\nRendimiento: " + (fl[1] if fl else "sin dato")
    tip += "\nBatería: " + (f"{soc[1]:.0f} %" + (" · en reserva" if reserva else "") + (f" ({hbd(soc[0])})" if W1 - soc[0] > 30 * 60000 else "") if soc else "sin dato")
    return {"e": ne, "y": ny, "b": nb}, tip


def generar(RS, W0, W1, ini, fin, es_lunes, dias, args, t_cons, RB=()):
    # RB: casas que solo tienen baterías (sin FV). Entran en la tabla propia, en baterías en reserva y en los
    # eventos del inversor, pero no en generación, yield, cobertura, exportación ni en los totales de cortes.
    RB = sorted(RB, key=lambda R: (ordenar_ciudad(R["sys"]["ciudad"]), num_casa(R["sys"]["casa"])))
    css = open(os.path.join(HERE, "estilos.css"), encoding="utf8").read() + EXTRA_CSS + (MAPA.CSS if MAPA else "") + (MAPAZ.CSS if MAPAZ else "")
    n_sys = len(RS)
    ciudades = sorted({R["sys"]["ciudad"] for R in RS}, key=ordenar_ciudad)
    # reporte de un solo conjunto (--zona, solo con --solo-interrupciones): el conjunto ocupa el lugar de la ciudad en todos los rótulos
    ZONA_REP = None
    ALIAS_CIUDAD.clear()
    if getattr(args, "zona", None):
        _zs = sorted({R["sys"]["zona"] for R in RS if R["sys"].get("zona")})
        ZONA_REP = (MAPA.titulo if MAPA else str.title)(_zs[0]) if _zs else str(args.zona)
        ALIAS_CIUDAD.update({c: ZONA_REP for c in ciudades})
    ndias = len(dias)
    nombre_dias = [_dia(d0) for d0, _ in dias]
    # mes de cada día completo de la ventana: el patrón de yield y la meta de generación se ajustan con el factor mensual de la región (FACTOR_MES, instrucción del usuario, 27-nov)
    meses_v = [fecha_bog(d0).month for d0, _ in dias]
    _mu = list(dict.fromkeys(meses_v))                                   # meses distintos, en orden
    mes_largo = " y ".join(MESES_LARGO[m - 1] for m in _mu)             # «noviembre» u «octubre y noviembre»
    mes_corto = "–".join(MESES[m - 1] for m in _mu)                     # «nov» u «oct–nov»
    _pm_cali, _pm_costa = patron_ventana("CALI", meses_v), patron_ventana("TURBACO", meses_v)
    _txt_fac = f"en {mes_largo} el factor es {dec(_pm_cali / YIELD_PATRON['CALI'], 2)} en Cali y {dec(_pm_costa / YIELD_PATRON['COSTA'], 2)} en la costa, así que el patrón del mes queda en {dec(_pm_cali, 0)} y {dec(_pm_costa, 0)} kWh/kWp·año"
    # periodos de los datos: la ventana del reporte (no empieza ni termina a medianoche) y los días completos (00:00–24:00, con cierre diario del medidor)
    def _rango(a, b):
        cierra_dia = fecha_bog(b).hour == 0 and fecha_bog(b).minute == 0
        return f"{hb(a)}–{'24:00' if cierra_dia else hb(b)}"
    vent_h = f"{hbd(W0)} →<br>{hbd(W1)}"
    per_dias = f"{nombre_dias[0]}<br>00:00–24:00" if ndias == 1 else f"{nombre_dias[0]} a {nombre_dias[-1]}<br>días completos"
    segs_ex = [(d0, max(d0, W0), min(d1, W1)) for d0, d1 in dias]
    if dias and W1 > dias[-1][1]:
        segs_ex.append((dias[-1][1], dias[-1][1], W1))       # hoy, hasta la hora de corte
    h_ini = f"{DIAS[ini.weekday()]} {ini.day} {MESES[ini.month-1]} {ini.strftime('%H:%M')}"
    h_fin = f"{DIAS[fin.weekday()]} {fin.day} {MESES[fin.month-1]} {fin.strftime('%H:%M')}"
    horas = (W1 - W0) / 3600000
    # rótulos según la ventana: 24 h (diario), fin de semana (lunes automático) o un periodo pedido a mano (--inicio con otra duración)
    if es_lunes:
        titulo, rot_kick, rot_h1 = f"Operación fin de semana {fin.day} {MESES[fin.month-1]}", "Fin de semana", "Operación del fin de semana"
    elif abs(horas - 24) < 1.5:
        titulo, rot_kick, rot_h1 = f"Operación diaria {fin.day} {MESES[fin.month-1]}", "Últimas 24 horas", "Operación de las últimas 24 horas"
    else:
        _fin_et = fin - dt.timedelta(minutes=1) if (fin.hour == 0 and fin.minute == 0) else fin
        _per = f"{ini.day} {MESES[ini.month-1]} al {_fin_et.day} {MESES[_fin_et.month-1]}"
        titulo, rot_kick, rot_h1 = f"Operación {_per}", f"Periodo de {horas:.0f} horas", f"Operación del {_per}"

    # ------------------------------------------------ eventos de red
    EV = eventos_de_red(RS)
    n_por_ciudad = {c: sum(1 for R in RS if R["sys"]["ciudad"] == c) for c in ciudades}
    con_cortes = [R for R in RS if R["cortes"]]
    en_curso = [R for R in RS if R["en_curso"]]
    total_cortes = sum(len(R["cortes"]) for R in RS)

    # ------------------------------------------------ generación FV
    cap_ok = lambda R: R["sys"]["cap"] and R["sys"]["cap"] > 0
    for R in RS:
        s = R["sys"]; vs = [v for v in R["pv"].values() if v is not None]
        R["pv_tot"] = sum(vs) if vs else None
        R["pv_n"] = len(vs)
        R["sy_anual"] = (R["pv_tot"] / max(1, R["pv_n"]) / s["cap"] * 365) if (R["pv_tot"] is not None and cap_ok(R)) else None
        # frente al yield patrón de su región (Cali / costa), definido por el usuario y ajustado al mes de los días con dato (factor mensual, 27-nov): yield anual proyectado del sistema ÷ patrón del mes
        R["patron"] = patron_ventana(s["ciudad"], [fecha_bog(d0).month for d0, v in R["pv"].items() if v is not None] or meses_v)
        R["ratio"] = (R["sy_anual"] / R["patron"]) if (R["sy_anual"] is not None and R["patron"]) else None
        # bajo consumo: el consumo del cliente (demanda del medidor solar) en los días evaluados cayó por debajo de CONSUMO_BAJO del habitual de la casa
        # (mediana de sus días previos, mínimo 3 días con dato)
        dem_v = list(R["dem"].values()); prev = [v for v in R.get("dem_hist", {}).values() if v]
        R["bajo_consumo"] = bool(dem_v and all(v is not None for v in dem_v) and len(prev) >= 3 and sum(dem_v) / ndias < CONSUMO_BAJO * st.median(prev))
        # producción limitada: sin exportación, con la batería llena el inversor limita la producción FV al consumo de la casa.
        # Batería llena antes de LLENO_ANTES_H (en al menos la mitad de los días evaluados) = "producción limitada";
        # entre LLENO_ANTES_H y LLENO_TARDE_H = "producción limitada en la tarde" (solo se pierde parte de la tarde).
        n_ll = len(R.get("lleno", {}))
        manana = [t for t in R.get("lleno", {}).values() if t is not None and fecha_bog(t).hour < LLENO_ANTES_H]
        tarde = [t for t in R.get("lleno", {}).values() if t is not None and LLENO_ANTES_H <= fecha_bog(t).hour < LLENO_TARDE_H]
        R["limitada"] = None
        if manana and len(manana) * 2 >= n_ll:
            R["limitada"] = ("", min(manana) if ndias == 1 else None, f"antes de las {LLENO_ANTES_H}:00")
        elif tarde and (len(manana) + len(tarde)) * 2 >= n_ll:
            R["limitada"] = (" en la tarde", min(tarde) if ndias == 1 else None, f"entre las {LLENO_ANTES_H}:00 y las {LLENO_TARDE_H}:00")
        flag = None
        if R["pv_tot"] is None:
            flag = ("off", "sin cierre diario del medidor")
        elif R["pv_tot"] == 0:
            flag = ("crit", "sin producción")
        elif R["ratio"] is not None and R["ratio"] < YIELD_ALERTA:
            causas = []
            if R["bajo_consumo"]:
                causas.append("bajo consumo")
            if R["limitada"]:
                suf, t_ll, rango = R["limitada"]
                causas.append(f"producción limitada{suf} (batería llena {hb(t_ll) if t_ll else rango})")
            flag = ("warn", "baja vs patrón" + "".join(", " + c for c in causas))
        R["flag"] = flag
    pv_total = sum(R["pv_tot"] for R in RS if R["pv_tot"] is not None)
    # patrón del portafolio Sunny: media de la generación total de los días previos con la misma lista de sistemas
    prev_tot = []
    keys_prev = sorted({k for R in RS for k in R["pv_hist"]})
    for k in keys_prev:
        v = [R["pv_hist"][k] for R in RS if R["pv_hist"].get(k) is not None]
        if len(v) >= max(5, n_sys // 2):
            prev_tot.append(sum(v))
    pv_med = st.median(prev_tot) * ndias if len(prev_tot) >= 3 else None      # mediana de la generación total de los días previos: solo como referencia secundaria
    # meta de generación (instrucción del usuario, 27-nov): el 100 % del yield patrón de cada región (que ya trae el recorte del 10 % del usuario) ajustado al mes con el factor mensual, sistema por sistema:
    # Σ kWp × patrón del mes ÷ 365 (kWh por día de todo el portafolio) × los días de la ventana. La alerta está en el 90 % de la meta (YIELD_ALERTA), igual que en el yield.
    _mg = [R for R in RS if cap_ok(R) and R.get("patron")]
    meta_gen_dia = sum(R["sys"]["cap"] * patron_ventana(R["sys"]["ciudad"], meses_v) / 365 for R in _mg) if _mg else None
    pv_pat = meta_gen_dia * ndias if meta_gen_dia else None

    # ------------------------------------------------ exportación
    exp_tot = sum(R["exp"]["total"] for R in RS if R["exp"].get("total") is not None)
    imp_tot = sum(R["imp"]["total"] for R in RS if R["imp"].get("total") is not None)
    for R in RS:
        g_ = R["pv_tot"]; dd_ = [v for v in R["dem"].values()]
        R["cons_cli"] = sum(dd_) if (dd_ and all(v is not None for v in dd_)) else None
        R["cob_sol"] = (100 * g_ / R["cons_cli"]) if (R["cons_cli"] and R["cons_cli"] > 0) else None
    _ok = [R for R in RS if R["cons_cli"] and R["cons_cli"] > 0 and R["pv_tot"] is not None]
    cob_flota = (100 * sum(R["pv_tot"] for R in _ok) / sum(R["cons_cli"] for R in _ok)) if _ok else None
    _n_cob = len(_ok)
    _txt_cob = f", calculada con los {_n_cob} de {len(RS)} sistemas que tienen datos de todos los días de la ventana" if _n_cob < len(RS) else ""
    _cy = [R for R in RS if R["pv_tot"] is not None and cap_ok(R)]
    yield_flota = (sum(R["pv_tot"] for R in _cy) / sum(max(1, R["pv_n"]) * R["sys"]["cap"] for R in _cy) * 365) if _cy else None
    sin_exp = [R for R in RS if R["exp"].get("total") is not None and R["exp"]["total"] < 0.05]

    # ------------------------------------------------ comunicación (último dato de cada dispositivo)
    stale = []
    for R in RS:
        for k, nom in (("inv", "inversor"), ("red", "medidor de red"), ("solar", "medidor solar")):
            t = R["ult"].get(k)
            if t is None:
                continue
            if W1 - t > 2 * 3600000:
                stale.append((R, nom, t))
        if R["gw"] and R["gw"][1] == "offline":
            stale.append((R, "gateway (offline)", R["gw"][0]))
    sin_datos_inv = [R for R in RS if R["ult"]["inv"] is None or W1 - R["ult"]["inv"] > 2 * 3600000]

    # ------------------------------------------------ puntos relevantes
    P = []
    # con MIN_INTERRUPCION_S > 0 el reporte solo trae las interrupciones de red de esa duración o más (del 26-nov al 2-dic fueron 2 min; desde el 2-dic el mínimo es 0 y entran todas): estos textos lo dicen cuando hay mínimo
    min_txt = f" de {fmt(MIN_INTERRUPCION_S)} o más" if MIN_INTERRUPCION_S else ""
    umbral_h = max(10, MIN_INTERRUPCION_S)            # mínimo de duración de los huecos de tensión sin corte de red que se listan
    nota_min = f"Solo se incluyen los cortes de {fmt(MIN_INTERRUPCION_S)} o más; un corte en curso siempre entra. " if MIN_INTERRUPCION_S else ""
    pocos_seg = "" if MIN_INTERRUPCION_S else ", incluidos los de pocos segundos"
    if en_curso:
        nombres = ", ".join(R["sys"]["casa"] for R in en_curso[:12]) + ("…" if len(en_curso) > 12 else "")
        bajos = [R for R in en_curso if R["soc_ult"] and R["soc_ult"][1] <= 35]
        txt = f"{_pl(len(en_curso), 'sistema sigue', 'sistemas siguen')} sin red al corte del reporte ({nombres})."
        callados = [R for R in en_curso if R.get("sin_reporte")]       # inversores que dejaron de reportar con la red en 0 V
        if callados:
            t_c = [R["sin_reporte"] for R in callados]
            txt += (f" {len(callados)} de ellos {'dejó' if len(callados) == 1 else 'dejaron'} de reportar con la entrada de red en 0 V (último dato {'a las ' + hb(t_c[0]) if len(set(t_c)) == 1 else 'entre las ' + hb(min(t_c)) + ' y las ' + hb(max(t_c))}): "
                    "desde esa hora no se confirma su estado.")
        if bajos:
            txt += " Con batería de 35 % o menos: " + ", ".join(f"{R['sys']['casa']} ({R['soc_ult'][1]:.0f} %" + (f", {hb(R['soc_ult'][0])}" if W1 - R['soc_ult'][0] > 30 * 60000 else "") + ")" for R in bajos) + "."
        P.append(("crit", "En curso", txt))
    ais = [R for R in RS if R["aislado"]]
    if ais:
        P.append(("crit", "Inversor aislado", f"{_pl(len(ais), 'inversor', 'inversores')} sin entrada de red (menos de 5 V) mientras su medidor de red marca tensión: " + ", ".join(f"{R['sys']['casa']} ({R['soc_ult'][1]:.0f} % de batería)" if R['soc_ult'] else R['sys']['casa'] for R in ais) + ". No es un corte de red; hay que revisar el inversor o su breaker de entrada."))
    if EV:
        sig = [e for e in EV if e["n"] >= 3 or (e["dur"] or 0) >= 60 or e["fin"] is None]
        micro = [e for e in EV if e not in sig]
        if ndias > 3:
            sig = sorted(sig, key=lambda e: (-e["n"], -(e["dur"] or 0)))
        resumen = []
        for e in sig[:6]:
            dur = "en curso" if e["fin"] is None else fmt(e["dur"] or 0)
            resumen.append(f"{_nc(e['ciudad'])} {hbd(e['ini'])} ({e['n']} de {n_por_ciudad.get(e['ciudad'], 0)} sistemas, {dur})")
        txt = f"{len(con_cortes)} de {n_sys} sistemas {'tuvo' if len(con_cortes) == 1 else 'tuvieron'} cortes de red{min_txt}: {_pl(total_cortes, 'corte', 'cortes')} en {_pl(len(EV), 'evento', 'eventos')}."
        if resumen:
            txt += " Principales: " + "; ".join(resumen) + ("." if len(sig) <= 6 else f"; y {len(sig)-6} más.")
        if micro:
            ns = len(set(id(R) for e in micro for R, c in e["m"]))
            txt += f" Además, {_pl(len(micro), 'microcorte', 'microcortes')} de menos de 1 min en {_pl(ns, 'sistema', 'sistemas')}."
        P.append(("warn" if sig else "ok", "Interrupciones", txt))
    else:
        P.append(("ok", "Interrupciones", f"Ningún sistema registró cortes de red{min_txt} en la ventana ({fmt((W1-W0)/1000)})."))
    # respaldo
    cs = [c for R in RS for c in R["cortes"] if c.get("dur") and not c.get("sin_dato")]
    cs_sd = [(R, c) for R in RS for c in R["cortes"] if c.get("sin_dato")]       # cortes abiertos de inversores que dejaron de reportar y sin huecos en el medidor solar: el respaldo no se puede medir
    txt_sd = (f"No se midió el respaldo de {_pl(len(cs_sd), 'corte abierto', 'cortes abiertos')} ({', '.join(R['sys']['casa'] for R, _ in cs_sd[:12])}{'…' if len(cs_sd) > 12 else ''}): el inversor dejó de reportar con la red en 0 V y el medidor solar no registró huecos, "
              "así que no se puede decir que la casa estuvo respaldada; no entran en el porcentaje.") if cs_sd else ""
    if cs:
        tot_dur = sum(c["dur"] for c in cs); tot_perc = sum(min(c["perc"], c["dur"]) for c in cs)
        cob = 100 * (1 - tot_perc / tot_dur) if tot_dur else None
        sinhueco = sum(1 for c in cs if c["perc"] == 0)
        largos = sorted(((c["perc"], R, c) for R in RS for c in R["cortes"] if c.get("dur") and c["perc"] >= 300), key=lambda x: -x[0])
        txt = f"La casa mantuvo tensión en {dec(cob, 1)} % del tiempo de corte; {sinhueco} de {_pl(len(cs), 'corte', 'cortes')} no {'dejó' if sinhueco == 1 else 'dejaron'} ningún hueco."
        if largos:
            txt += f" Huecos de 5 min o más en {len(set(id(R) for _, R, _ in largos))} sistemas; el mayor, {largos[0][1]['sys']['casa']} con {fmt(largos[0][0])}."
        if txt_sd:
            txt += " " + txt_sd
        P.append(("warn" if largos else "ok", "Respaldo", txt))
    elif cs_sd:
        P.append(("warn", "Respaldo", txt_sd))
    fuera = [(R, h) for R in RS for h in R["huecos_fuera"] if h["d"] >= umbral_h]
    if fuera:
        P.append(("warn", "Respaldo", f"{_pl(len(fuera), 'hueco', 'huecos')} de tensión de {fmt(umbral_h)} o más en {_pl(len(set(id(R) for R, _ in fuera)), 'casa', 'casas')} sin un corte de red asociado en los medidores de red (el mayor, {fmt(max(h['d'] for R, h in fuera))})."))
    # baterías
    TODOS = list(RS) + list(RB)
    agot = [(R, c) for R in TODOS for c in R["cortes"] if c.get("socmin") is not None and c["socmin"] <= RESERVA]
    if agot:
        P.append(("crit", "Baterías", f"{len(set(id(R) for R, _ in agot))} sistemas llegaron a la reserva (SOC de {RESERVA:.0f} % o menos) durante un corte: " + ", ".join(sorted({R['sys']['casa'] for R, _ in agot}, key=num_casa)) + "."))
    # baterías en reserva al último dato (tengan o no corte); la hora se muestra solo si el dato tiene más de 30 min
    en_reserva = sorted((R for R in TODOS if R["soc_ult"] and R["soc_ult"][1] <= RESERVA), key=lambda R: num_casa(R["sys"]["casa"]))
    if en_reserva:
        def _res(R):
            t, v = R["soc_ult"]
            return f"{R['sys']['casa']} ({v:.0f} %" + (f", {hb(t)}" if W1 - t > 30 * 60000 else "") + ")"
        P.append(("warn", "Baterías en reserva", f"Con batería en reserva al corte del reporte, {hb(W1)} (SOC de {RESERVA:.0f} % o menos): " + ", ".join(_res(R) for R in en_reserva) + "."))
    # carga de la batería desde la red (instrucción del usuario, 23-dic: «si identificas que algún sistema ha cargado las baterías de la red, genérame la alerta»)
    carga = sorted(((R, e) for R in TODOS for e in R.get("carga_red", [])), key=lambda x: (-x[1]["kwh"], x[1]["ini"]))
    carga_sin_evaluar = [R for R in TODOS if R.get("carga_red_info", {}).get("estado") != "ok"]
    def _soc_carga(e):
        return f"SOC {e['soc0']:.0f} → {e['soc1']:.0f} %" if (e["soc0"] is not None and e["soc1"] is not None) else ""
    def _per_carga(e):
        if e["ab_ini"] and e["ab_fin"]:
            return "durante toda la ventana"
        if e["ab_fin"]:
            return f"desde el {hbd(e['ini'])}, sigue al corte del reporte"
        if e["ab_ini"]:
            return f"hasta el {hbd(e['fin'])}, venía cargando desde antes de la ventana"
        return f"{hbd(e['ini'])} a {hb(e['fin']) if fecha_bog(e['ini']).date() == fecha_bog(e['fin']).date() else hbd(e['fin'])}"
    carga_nombres = lambda L: ", ".join(R["sys"]["casa"] for R in L[:8]) + ("…" if len(L) > 8 else "")
    if carga:
        _n_sis, _n_ep, _kwh_c = len({id(R) for R, _ in carga}), len(carga), sum(e["kwh"] for _, e in carga)
        _tot_c = f"{dec(_kwh_c, 1)} kWh de la red en total" + (f", {_n_ep} episodios" if _n_ep != _n_sis else "")
        _det_c = "; ".join(f"{R['sys']['casa']} ({dec(e['kwh'], 1)} kWh, {_per_carga(e)}" + (", " + _soc_carga(e) if _soc_carga(e) else "") + (", " + "; ".join(e["obs"]) if e["obs"] else "") + ")" for R, e in carga[:6]) + (f"; y {_n_ep - 6} más" if _n_ep > 6 else "")
        txt_carga = f"{_pl(_n_sis, 'sistema cargó', 'sistemas cargaron')} la batería con energía de la red ({_tot_c}): {_det_c}." + (f" No se pudo evaluar {_pl(len(carga_sin_evaluar), 'sistema', 'sistemas')} por falta de datos ({carga_nombres(carga_sin_evaluar)})." if carga_sin_evaluar else "")
        P.append(("warn", "Carga de batería desde la red", txt_carga))
    else:
        P.append(("ok", "Carga de batería desde la red", "Ningún sistema cargó la batería desde la red en la ventana." + (f" No se pudo evaluar {_pl(len(carga_sin_evaluar), 'sistema', 'sistemas')} por falta de datos del inversor o de los medidores ({carga_nombres(carga_sin_evaluar)})." if carga_sin_evaluar else "")))
    # inversores
    fallas = [(R, t, v) for R in TODOS for t, v in R["est"] if v in ("fault", "alarm")]
    cods = [(R, t, v) for R in TODOS for t, v in R["codigos"]]
    if fallas or cods:
        txt = []
        if fallas:
            txt.append(f"{len(set(id(R) for R, _, _ in fallas))} inversores reportaron estado de falla o alarma ({', '.join(sorted({R['sys']['casa'] for R, _, _ in fallas}, key=num_casa))})")
        if cods:
            from collections import Counter
            cc = Counter(v for _, _, v in cods)
            por_sys = Counter(R["sys"]["casa"] for R, _, _ in cods)
            txt.append("códigos de evento de inversor: " + ", ".join(f"{k} ×{n}" for k, n in cc.most_common(4)) + f" en {len(por_sys)} sistemas (más repetidos: " + ", ".join(f"{k} ×{n}" for k, n in por_sys.most_common(3)) + ")")
        P.append(("warn", "Inversores", "; ".join(txt) + "."))
    # rendimiento
    bajas = [R for R in RS if R["flag"] and R["flag"][0] in ("warn", "crit")]
    sinprod = [R for R in RS if R["flag"] and R["flag"][1] == "sin producción"]
    if pv_total:
        cmp_ = ""
        _med_txt = f"{'+' if pv_total >= pv_med else '−'}{dec(abs(100*(pv_total/pv_med-1)), 0)} % frente a la mediana de los días previos" if pv_med else ""
        if pv_pat:
            cmp_ = f" ({dec(100 * pv_total / pv_pat, 0)} % de la meta de {mes_largo}, {dec(pv_pat, 0)} kWh" + (f"; {_med_txt}" if _med_txt else "") + ")"
        elif _med_txt:
            cmp_ = f" ({_med_txt})"
        P.append(("ok" if not bajas else "warn", "Rendimiento", f"Generación FV del portafolio Sunny: {dec(pv_total, 0)} kWh en {ndias} {'día' if ndias == 1 else 'días'}{cmp_}. Yield proyectado a un año: {dec(yield_flota, 0) if yield_flota else '—'} kWh/kWp·año; cobertura solar: {dec(cob_flota, 0) if cob_flota is not None else '—'} %." + (f" {len(bajas)} sistemas con producción baja: " + ", ".join(f"{R['sys']['casa']} ({R['flag'][1]})" for R in sorted(bajas, key=lambda R: R['ratio'] if R['ratio'] is not None else 0)[:8]) + ("…" if len(bajas) > 8 else "") + "." if bajas else "")))
    # exportación
    if exp_tot:
        top = sorted((R for R in RS if R["exp"].get("total")), key=lambda R: -R["exp"]["total"])[:3]
        P.append(("ok", "Exportación", f"Energía activa exportada a la red: {dec(exp_tot, 1)} kWh en la ventana ({'; '.join(R['sys']['casa'] + ' ' + dec(R['exp']['total'], 1) + ' kWh' for R in top)} lideran). {len(sin_exp)} sistemas no exportaron."))
    # comunicación
    if sin_datos_inv or stale:
        P.append(("warn", "Comunicación", f"{len(sin_datos_inv)} sistemas sin datos del inversor en las últimas 2 h ({', '.join(R['sys']['casa'] for R in sin_datos_inv[:10])}{'…' if len(sin_datos_inv) > 10 else ''}); {len(stale)} dispositivos con último dato de más de 2 h."))
    else:
        P.append(("ok", "Comunicación", "Todos los inversores reportaron en las últimas 2 h."))
    _mi, _conf = cargar_exclusiones()[1], paneles_confirmados()          # _conf: casas cuyos paneles el usuario ya confirmó como conectados (no se vuelve a pedir)
    _bajos = sorted((R for R in RS if R["sys"]["casa"].strip().lower() in _mi and R["sys"]["casa"].strip().lower() not in _conf and R["pv_tot"] is not None and R["pv_tot"] < 5), key=lambda R: num_casa(R["sys"]["casa"]))
    if _bajos:
        P.append(("warn", "Casas en operación plena", "Estas casas se incluyen como operando plenamente, pero el contador de su inversor marca muy poca generación en la ventana: " + "; ".join(f"{R['sys']['casa']} {dec(R['pv_tot'], 1)} kWh" for R in _bajos) + ". Reducen el yield y la cobertura del portafolio Sunny; conviene confirmar que sus paneles estén conectados al inversor."))
    orden = {"crit": 0, "warn": 1, "ok": 2}
    P.sort(key=lambda p: orden[p[0]])
    PILL = {"crit": "crit", "warn": "warn", "ok": "okp"}

    # ------------------------------------------------ HTML
    def tabla(head, rows, ancho=900, cls="dt"):
        return f'<div class="scroll"><table class="{cls}" style="min-width:{ancho}px"><thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'

    # KPIs
    k_sis = f'<div class="kpi {"k-crit" if en_curso else ("k-warn" if con_cortes else "k-ok")}"><div class="v">{len(con_cortes)} <small>de {n_sys}</small></div><div class="l">sistemas con cortes de red en la ventana ({_pl(total_cortes, 'corte', 'cortes')} en {_pl(len(EV), 'evento', 'eventos')}).{" " + str(len(en_curso)) + " siguen sin red." if en_curso else ""}</div></div>'
    k_pv = f'<div class="kpi"><div class="v">{dec(pv_total, 0)} <small>kWh</small></div><div class="l">de generación FV del portafolio Sunny en {ndias} {"día" if ndias == 1 else "días"}{(" (meta " + dec(pv_pat, 0) + " kWh)") if pv_pat else ""}.</div></div>'
    k_exp = f'<div class="kpi"><div class="v">{dec(exp_tot, 0)} <small>kWh</small></div><div class="l">de energía activa exportada a la red entre el {hbd(W0)} y el {hbd(W1)}; importada {dec(imp_tot, 0)} kWh en el mismo periodo.</div></div>'
    cob_txt = "—"
    if cs:
        cob_txt = dec(cob, 1) + " %"
    k_res = f'<div class="kpi {"k-warn" if cs and cob is not None and cob < 99 else ""}"><div class="v">{cob_txt}</div><div class="l">del tiempo de corte con tensión en la casa (respaldo){"" if cs else (": sin dato" if cs_sd else ": sin cortes largos")}.</div></div>'
    k_yield = f'<div class="kpi"><div class="v">{dec(yield_flota, 0) if yield_flota else "—"} <small>kWh/kWp·año</small></div><div class="l">de yield proyectado a un año: generación diaria real de {len(_cy)} sistemas dividida entre su potencia pico instalada en DC (suma de kWp), por 365.</div></div>'
    k_cob = f'<div class="kpi"><div class="v">{dec(cob_flota, 0) if cob_flota is not None else "—"} <small>%</small></div><div class="l">de cobertura solar del portafolio Sunny: generación FV dividida entre el consumo de los clientes{_txt_cob}. La generación es el balance de medidores y el consumo es la demanda del medidor solar.</div></div>'
    # ---- resumen en medidores circulares: la realidad (arco) frente a la meta (marca)
    _tarj, _filas = [], []
    def _agrega(titulo, centro, unidad, f_real, f_meta, f_alerta, estado, icono, estado_txt, real_txt, meta_txt, desc, tip, escala, calculo, meta_nota=""):
        _tarj.append(_medidor(titulo, centro, unidad, f_real, f_meta, f_alerta, estado, icono, estado_txt, real_txt, meta_txt, desc, tip, escala, meta_nota))
        _filas.append(f'<tr><td><b>{esc(titulo)}</b></td><td class="n">{esc(real_txt)}</td><td class="n">{esc(meta_txt)}{(" (" + esc(meta_nota) + ")") if meta_nota else ""}</td><td>{(icono + " ") if icono else ""}{esc(estado_txt) if estado_txt else "Sin meta definida"}</td><td>{esc(calculo)}</td></tr>')
    _frac = lambda v, vmax: None if (v is None or not vmax) else max(0.0, min(1.0, v / vmax))
    # 1) sistemas sin cortes de red
    n_ok = n_sys - len(con_cortes)
    if en_curso:
        e_, i_, t_ = "crit", "✕", f"{_pl(len(en_curso), 'sigue', 'siguen')} sin red"
    elif con_cortes:
        e_, i_, t_ = "warn", "▲", _pl(len(con_cortes), "sistema con cortes", "sistemas con cortes")
    else:
        e_, i_, t_ = "good", "✓", "Ningún sistema con cortes"
    _agrega("Sistemas sin cortes de red", (str(n_ok), f" de {n_sys}"), "sistemas", _frac(n_ok, n_sys), 1.0, None, e_, i_, t_,
            f"{n_ok} de {n_sys}", f"{n_sys} de {n_sys}",
            f"{_pl(total_cortes, 'corte', 'cortes')} en {_pl(len(EV), 'evento', 'eventos')}." if total_cortes else "Sin cortes de red en la ventana.",
            f"{n_ok} de {n_sys} sistemas sin ningún corte de red. Meta: ninguno con corte.", ("0", str(n_sys)),
            "Sistemas sin ningún corte de red en la ventana ÷ sistemas del reporte. Meta (propuesta): que ningún sistema tenga cortes.", "propuesta")
    # 2) respaldo
    meta_rs = METAS["respaldo"]
    cob_r = cob if cs else None
    if cob_r is None:
        e_, i_, t_ = "neu", "", ("Sin dato del respaldo" if cs_sd else "Sin cortes largos en la ventana")
    elif cob_r >= meta_rs:
        e_, i_, t_ = "good", "✓", "Cumple la meta"
    else:
        e_, i_ = ("warn", "▲") if cob_r >= 90 else ("ser", "✕")
        t_ = f"{dec(meta_rs - cob_r, 1)} puntos por debajo de la meta"
    _agrega("Respaldo", (dec(cob_r, 1) if cob_r is not None else "—", ""), "%", _frac(cob_r, 100), meta_rs / 100, 0.90, e_, i_, t_,
            (dec(cob_r, 1) + " %") if cob_r is not None else "—", "≥ " + dec(meta_rs, 0) + " %", "Del tiempo de corte con tensión en la casa." + (f" Sin contar {_pl(len(cs_sd), 'corte abierto', 'cortes abiertos')} de inversores que dejaron de reportar." if cs_sd else ""),
            f"Respaldo: la casa mantuvo tensión en {dec(cob_r, 1) if cob_r is not None else '—'} % del tiempo de corte. Meta: {dec(meta_rs, 0)} % o más; entre 90 y {dec(meta_rs, 0)} % es retardo de transferencia y menos de 90 % es falla de respaldo.",
            ("0 %", "100 %"),
            f"Tiempo de corte con tensión en la casa ÷ tiempo total de corte, de todos los cortes de la ventana. Meta: {dec(meta_rs, 0)} % o más (umbral de «Respaldo total»); de 90 a {dec(meta_rs, 0)} % es retardo de transferencia y menos de 90 %, falla de respaldo." + (" No incluye los cortes abiertos de inversores que dejaron de reportar y no dejaron huecos en el medidor solar (sin dato)." if cs_sd else ""))
    # 3) generación FV frente a su patrón
    esc_gen = (pv_pat * 1.25) if pv_pat else max(pv_total * 1.25, 1.0)
    if pv_pat:
        r_ = pv_total / pv_pat; e_, i_ = _estado_ratio(r_); t_ = f"{dec(100 * r_, 0)} % de la meta"
    else:
        e_, i_, t_ = "neu", "", ""
    _agrega("Generación FV", (dec(pv_total, 0), ""), "kWh", _frac(pv_total, esc_gen), _frac(pv_pat, esc_gen), _frac(YIELD_ALERTA * pv_pat, esc_gen) if pv_pat else None, e_, i_, t_,
            dec(pv_total, 0) + " kWh", (dec(pv_pat, 0) + " kWh") if pv_pat else "sin patrón", f"Del portafolio Sunny en {ndias} {'día' if ndias == 1 else 'días'}.",
            f"Generación FV del portafolio Sunny: {dec(pv_total, 0)} kWh en {ndias} {'día' if ndias == 1 else 'días'}" + (f". Meta (patrón de {mes_largo}): {dec(pv_pat, 0)} kWh." if pv_pat else "."),
            ("0", dec(esc_gen, 0)),
            "Generación diaria de cada sistema (balance de medidores), sumada en el portafolio. Meta: el 100 % del yield patrón de cada región (Cali y costa) en el mes de la ventana, sistema por sistema: kWp × patrón × factor del mes ÷ 365 (el factor es la irradiación media del mes ÷ la del año), sumada en el portafolio y multiplicada por los días de la ventana; la marca tenue es el 90 % de la meta.",
            f"patrón de {mes_corto}" if pv_pat else "")
    # 4) yield proyectado frente al patrón de la región
    _cp = [R for R in _cy if R.get("patron")]
    pat_port = (sum(R["sys"]["cap"] * R["patron"] for R in _cp) / sum(R["sys"]["cap"] for R in _cp)) if _cp else None
    esc_y = (pat_port * 1.25) if pat_port else max((yield_flota or 0) * 1.25, 1.0)
    if yield_flota and pat_port:
        r_ = yield_flota / pat_port; e_, i_ = _estado_ratio(r_); t_ = f"{dec(100 * r_, 0)} % de la meta"
    else:
        e_, i_, t_ = "neu", "", ""
    _agrega("Yield proyectado", (dec(yield_flota, 0) if yield_flota else "—", ""), "kWh/kWp·año", _frac(yield_flota, esc_y), _frac(pat_port, esc_y), _frac(YIELD_ALERTA * pat_port, esc_y) if pat_port else None, e_, i_, t_,
            dec(yield_flota, 0) if yield_flota else "—", dec(pat_port, 0) if pat_port else "sin patrón", f"A un año, de {len(_cy)} sistemas (kWp en DC).",
            f"Yield proyectado a un año: {dec(yield_flota, 0) if yield_flota else '—'} kWh/kWp·año de {len(_cy)} sistemas" + (f". Meta (patrón de {mes_largo} de su región, ponderado por kWp): {dec(pat_port, 0)}." if pat_port else "."),
            ("0", dec(esc_y, 0)),
            "Generación diaria real de los sistemas ÷ su potencia pico instalada en DC (suma de kWp), por 365 (kWh/kWp·año). Meta: yield patrón anual de la región (Cali y costa) por el factor del mes y ponderado por la kWp de cada región; la marca tenue es el 90 % del patrón del mes.",
            f"patrón de {mes_corto}" if pat_port else "")
    # 5) cobertura solar
    meta_cb = METAS["cobertura"]
    if cob_flota is None:
        e_, i_, t_ = "neu", "", ""
    elif cob_flota >= meta_cb:
        e_, i_, t_ = "good", "✓", "Cumple la meta"
    else:
        e_, i_ = ("warn", "▲") if cob_flota >= 0.9 * meta_cb else ("ser", "✕")
        t_ = f"{dec(meta_cb - cob_flota, 1)} puntos por debajo de la meta"
    _agrega("Cobertura solar", (dec(cob_flota, 1) if cob_flota is not None else "—", ""), "% del consumo", _frac(cob_flota, 100), meta_cb / 100, 0.9 * meta_cb / 100, e_, i_, t_,
            (dec(cob_flota, 1) + " %") if cob_flota is not None else "—", "≥ " + dec(meta_cb, 0) + " %", "Generación FV ÷ consumo de los clientes.",
            f"Cobertura solar: {dec(cob_flota, 1) if cob_flota is not None else '—'} % del consumo de los clientes{_txt_cob}. Meta: {dec(meta_cb, 0)} % o más.", ("0 %", "100 %"),
            f"Generación FV ÷ consumo de los clientes{_txt_cob}. La generación es el balance de medidores y el consumo es la demanda del medidor solar. Meta: {dec(meta_cb, 0)} % o más; la marca tenue es el 90 % de la meta ({dec(0.9 * meta_cb, 0)} %), debajo de la cual el resultado pasa de ámbar a naranja.")
    # 6) energía activa exportada en la ventana frente a su meta diaria (1 kWh por día de todo el portafolio, del usuario); el acumulado del mes queda como texto
    meta_d = METAS["exportacion"]                             # kWh por día, de todo el portafolio
    fin_m = fin - dt.timedelta(minutes=1) if (fin.hour == 0 and fin.minute == 0) else fin
    mes0_ = ts_bog(fin_m.year, fin_m.month, 1)
    dias_tr = max((W1 - mes0_) / 86400000, 1 / 24)            # días transcurridos del mes hasta el cierre de la ventana
    dias_v = (W1 - W0) / 86400000                             # largo de la ventana en días: 1 en el diario, 3 el lunes
    h_v = int(round(dias_v * 24))
    dv_txt = dec(dias_v, 0) if abs(dias_v - round(dias_v)) < 0.01 else dec(dias_v, 1)
    meta_v = meta_d * dias_v                                  # meta de la ventana
    n_et = sum(1 for R in RS if R["exp"].get("total") is not None)
    _em = [(R["exp_mes"], R["sys"]["casa"]) for R in RS if R.get("exp_mes") is not None]
    exp_mes = sum(v for v, _ in _em) if _em else None
    esc_ex = max(meta_v, exp_tot) * 1.25
    if exp_tot > meta_v:
        e_, i_, t_ = "warn", "▲", f"Por encima de la meta de {h_v} h"
    else:
        e_, i_, t_ = "good", "✓", f"Dentro de la meta · {dec(100 * exp_tot / meta_v, 0)} % usado"
    top_ex = max(_em) if _em else None
    _off = [(R["sys"]["casa"], R["exp_ctr_fin_ts"]) for R in RS if R.get("exp_ctr_fin_ts")]
    nota_off = (" Sin dato al cierre de la ventana (se usa el último valor de su contador para el acumulado del mes; los totales de la ventana no los cuentan): " + "; ".join(f"{c} hasta el {hbd(ts)}" for c, ts in _off) + ".") if _off else ""
    mes_txt = f"{MESES[fin_m.month - 1]}"
    _ctx_mes = f"En {mes_txt}: {dec(exp_mes, 1)} kWh acumulados ({dec(exp_mes / dias_tr, 2)} kWh por día en promedio)." if exp_mes is not None else ""
    _agrega("Energía exportada", (dec(exp_tot, 1), ""), f"kWh en {h_v} h", _frac(exp_tot, esc_ex), _frac(meta_v, esc_ex), None, e_, i_, t_,
            dec(exp_tot, 1) + " kWh", "≤ " + dec(meta_v, 1) + " kWh", _ctx_mes,
            f"Energía activa exportada a la red en las últimas {h_v} h: {dec(exp_tot, 1)} kWh. Meta: {dec(meta_v, 1)} kWh o menos ({dec(meta_d, 0)} kWh por día de todo el portafolio)." + (" " + _ctx_mes if _ctx_mes else ""),
            ("0", dec(esc_ex, 1)),
            f"Energía activa exportada a la red (contador del medidor de red) entre el {hbd(W0)} y el {hbd(W1)}, suma de {n_et} sistemas con dato de la ventana. Meta (dada por el usuario): {dec(meta_d, 0)} kWh por día de todo el portafolio, por los días de la ventana ({dec(meta_d, 0)} × {dv_txt} {'día' if dias_v == 1 else 'días'} = {dec(meta_v, 1)} kWh). "
            f"Acumulado del mes (contador del medidor de red al cierre de la ventana menos el de las 00:00 del día 1): {dec(exp_mes, 1) if exp_mes is not None else '—'} kWh de {len(_em)} sistemas, {dec(exp_mes / dias_tr, 2) if exp_mes is not None else '—'} kWh por día en promedio; no pinta el arco."
            + f" En la ventana se importaron {dec(imp_tot, 0)} kWh." + (f" Mayor exportador del mes: {top_ex[1]}, {dec(top_ex[0], 1)} kWh." if top_ex else "") + nota_off,
            f"en {h_v} h")
    bloque_medidores = ('<section class="gsec"><div class="gauges">' + "".join(_tarj) + '</div>'
                        '<p class="g-ley"><span><i class="k-real" style="--gc:var(--ink2)"></i>arco: la realidad</span><span><i class="k-meta"></i>marca clara: la meta</span><span><i class="k-al"></i>marca tenue: umbral de alerta</span></p>'
                        '<details><summary>Metas y cálculo de cada indicador</summary><div style="margin-top:10px">'
                        + tabla('<th>Indicador</th><th class="n">Real</th><th class="n">Meta</th><th>Resultado</th><th>Cómo se calcula</th>', _filas, 900)
                        + '</div></details></section>')
    # puntos
    li = "".join(f'<li>{_pill(PILL[n], t)}<span>{esc(x)}</span></li>' for n, t, x in P)

    # alerta de carga de la batería desde la red: aparece solo si algún sistema la tuvo; va visible, debajo del encabezado
    sec_carga = ""
    if carga:
        _filas_c = []
        for R, e in sorted(carga, key=lambda x: (ordenar_ciudad(x[0]["sys"]["ciudad"]), num_casa(x[0]["sys"]["casa"]), x[1]["ini"])):
            _o = list(e["obs"]) + (["sigue cargando al corte del reporte"] if e["ab_fin"] else []) + (["venía cargando desde antes de la ventana"] if e["ab_ini"] else [])
            _soc = f'{e["soc0"]:.0f} → {e["soc1"]:.0f} %' if (e["soc0"] is not None and e["soc1"] is not None) else "—"
            _filas_c.append(f'<tr><td>{esc(R["sys"]["casa"])}<br><small>{esc(_nc(R["sys"]["ciudad"]))}</small></td><td class="n">{hbd(e["ini"])}</td><td class="n">{"al corte" if e["ab_fin"] else hbd(e["fin"])}</td>'
                            f'<td class="n">{fmt(e["dur"] * 60)}</td><td class="n">{dec(e["kwh"], 1)} kWh</td><td class="n">{dec(e["p"] / 1000, 1)} kW</td><td class="n">{_soc}</td><td>{esc("; ".join(_o)) if _o else "—"}</td></tr>')
        _head_c = '<th>Sistema</th><th>Inicio</th><th>Fin</th><th class="n">Duración</th><th class="n">Energía<br>de la red</th><th class="n">Potencia<br>media</th><th class="n">SOC<br>inicio → fin</th><th>Observación</th>'
        sec_carga = (f'<section><div class="callout" role="alert"><div>{_pill("warn", "Alerta")} <strong>Carga de batería desde la red</strong></div>'
                     f'<p style="margin:0">{esc(txt_carga)}</p>'
                     + tabla(_head_c, _filas_c, 820) +
                     f'<p class="note">Criterio: batería cargándose con {CARGA_RED_W} W o más mientras la casa importa de la red {CARGA_RED_W} W o más por encima de lo que consume, durante {CARGA_RED_MIN} min o más. '
                     f'La energía de la red es la menor de las dos potencias, minuto a minuto, y no incluye la carga con energía solar. No se distingue la causa (programada, protección por SOC bajo u otra). Detalle en «Límites del análisis».</p>'
                     '</div></section>')

    # eventos de red
    rows = []
    for e in EV:
        mem = e["m"]; nper = len(set(id(R) for R, c in mem if c["perc"] > 0))
        mx = max(mem, key=lambda m: m[1]["perc"])
        cobs = [c["cob"] for R, c in mem if c["cob"] is not None]
        fin_txt = "en curso" if e["fin"] is None else hbd(e["fin"])
        rows.append(f'<tr><td>{esc(_nc(e["ciudad"]))}</td><td>{hbd(e["ini"])}</td><td>{fin_txt}</td><td class="n">{e["n"]} de {n_por_ciudad.get(e["ciudad"], 0)}</td><td class="n">{fmt(e["dur"]) if e["dur"] else "—"}</td><td class="n">{nper} de {e["n"]}</td><td class="n">{fmt(mx[1]["perc"]) if mx[1]["perc"] else "—"}<small>{esc(mx[0]["sys"]["casa"]) if mx[1]["perc"] else ""}</small></td><td class="n">{(dec(st.median(cobs), 1) + " %") if cobs else "—"}</td></tr>')
    ev_head = '<th>Ciudad</th><th>Inicio</th><th>Fin</th><th class="n">Sistemas<br>afectados</th><th class="n">Duración<br>típica</th><th class="n">Casas con<br>hueco</th><th class="n">Mayor tiempo<br>sin tensión</th><th class="n">Respaldo<br>mediano</th>'
    sec_ev = tabla(ev_head, rows, 820) if rows else '<p class="note">Sin cortes de red en la ventana.</p>'

    # interrupciones y respaldo por sistema
    rows = []
    def soc_uno(x):
        return "—" if x is None else f"{x:.0f} %"
    def soc_txt(c):
        a, m, b = c.get("soc0"), c.get("socmin"), c.get("soc1")
        f = lambda x: "—" if x is None else f"{x:.0f}"
        return f"{f(a)} → {f(m)} → {f(b)} %"
    orden_sys = sorted(con_cortes, key=lambda R: (0 if R["en_curso"] else 1, -sum(c["dur"] or 0 for c in R["cortes"])))
    # una columna por corte: el último corte registrado de cada casa va completo; los anteriores (del más reciente al más antiguo, hasta MAX_PREV)
    # solo con la leyenda de su % de respaldo; los demás quedan en el desplegable de detalle
    MAX_PREV = 4
    n_prev = min(MAX_PREV, max((len(R["cortes"]) for R in con_cortes), default=1) - 1)
    def _pct(c):
        return "—" if c["cob"] is None else dec(c["cob"], 1) + " %"
    def _fin(c):
        if c["b"] is None:
            return "en curso"
        return hb(c["b"]) if fecha_bog(c["b"]).date() == fecha_bog(c["a"]).date() else hbd(c["b"])
    def _hora(c):
        """Hora de inicio del corte; con fecha si no es del día del reporte."""
        return (hb(c["a"]) if fecha_bog(c["a"]).date() == fin.date() else hbd(c["a"])) + ("≈" if c.get("estimado") else "")
    for R in orden_sys:
        s = R["sys"]; cc = sorted(R["cortes"], key=lambda c: c["a"])
        ultimo, previos = cc[-1], cc[-2::-1]       # previos: del más reciente al más antiguo
        ocultos = max(0, len(previos) - n_prev)
        tot = sum(c["dur"] or 0 for c in cc); perc = sum(c["perc"] for c in cc)
        estado = _pill("crit", "sin red") if R["en_curso"] else ""
        cls = "r0" if R["en_curso"] else ("r1" if perc >= 300 else "")
        cpeor = ultimo                      # el veredicto y su detalle son los del último corte, el mismo de la columna "Último corte"
        vr = cpeor.get("veredicto") or ""
        niv = {"Caída durante el respaldo": "crit", "Sin respaldo": "crit", "Retardo de transferencia": "warn", "Respaldo total con transferencia": "okp", "Respaldo total": "okp"}.get(vr, "off")
        vio = ("tiempo que vio la casa: " + (fmt(cpeor["perc"]) if cpeor.get("perc") else "0 s, sin hueco")) if (cpeor.get("perc") is not None and not cpeor.get("sin_dato")) else ""
        vr_det = " · ".join(x for x in (vio, "alimenta: " + cpeor["fuente"] if cpeor.get("fuente") else "", cpeor.get("causa") or "") if x)
        celda_resp = _pill(niv, vr) + (f"<small>{esc(vr_det)}</small>" if vr_det else "") + (f"<small>{esc(_nota_abierto(cpeor))}</small>" if cpeor.get("abierto") else "")
        celdas_prev = "".join(
            (f'<td class="n"><small title="{esc(hbd(previos[i]["a"]) + ("≈" if previos[i].get("estimado") else "") + " · " + fmt(previos[i]["dur"] or 0))}">{_pct(previos[i])}</small><small>{_hora(previos[i])}</small><small>sin red: {fmt(previos[i]["dur"] or 0)}</small><small>vio: {fmt(previos[i]["perc"]) if previos[i].get("perc") else "0 s"}</small></td>' if i < len(previos) else "<td></td>")
            for i in range(n_prev))
        soc_i = lambda x: "—" if x is None else f"{x:.0f}"
        celda_ult = (f'<td style="white-space:nowrap"><b>{hbd(ultimo["a"])}{"≈" if ultimo.get("estimado") else ""} → {_fin(ultimo)}</b>'
                     f'<small>{fmt(ultimo["dur"] or 0)}</small><small>SOC {soc_i(ultimo.get("soc0"))} → {soc_i(ultimo.get("soc1"))} %{(" (último dato " + hb(ultimo["sin_reporte"]) + ")") if ultimo.get("sin_reporte") else ""}</small><small>respaldo {_pct(ultimo)}</small></td>')
        rows.append(f'<tr class="{cls}"><td><b>{esc(s["casa"])}</b><small>{esc(_nc(s["ciudad"]))} · {esc(s["marca"].title())} {esc(s["modelo"])}</small></td><td class="n">{len(cc)}{f"<small>{ocultos} más en el detalle</small>" if ocultos else ""}</td><td class="n">{fmt(tot)}</td><td class="n">{fmt(perc) if perc else "—"}</td>{celda_ult}{celdas_prev}<td>{estado}</td><td>{celda_resp}</td></tr>')
    sis_head = ('<th>Sistema</th><th class="n">Cortes</th><th class="n">Tiempo<br>sin red</th><th class="n">Tiempo que<br>vio la casa</th>'
                + '<th>Último corte<br>inicio → fin · duración<br>SOC inicio → fin · respaldo</th>'
                + "".join(f'<th class="n">Anterior {i + 1}<br>% respaldo<br>hora · sin red · vio</th>' for i in range(n_prev))
                + '<th>Ahora</th><th>Veredicto de respaldo<br>(último corte)</th>')
    sec_sis = tabla(sis_head, rows, 800 + 70 * n_prev) if rows else ""
    # casas que solo tienen baterías (sin FV): se reportan aparte
    sec_bat = ""
    tit_bat = ""
    if RB:
        rows = []
        for R in RB:
            s = R["sys"]; cc = R["cortes"]
            if cc:
                mayor = max(cc, key=lambda c: c["dur"] or 0)
                perc = sum(c["perc"] for c in cc); cobs = [c["cob"] for c in cc if c["cob"] is not None]
                celdas = [str(len(cc)), fmt(sum(c["dur"] or 0 for c in cc)), fmt(perc) if perc else "—", (dec(min(cobs), 1) + " %") if cobs else "—", soc_txt(mayor)]
            else:
                celdas = ["0", "—", "—", "—", "—"]
            soc = R["soc_ult"]
            soc_act = f"{soc[1]:.0f} %<small>{hb(soc[0])}</small>" if soc else "—"
            estado = _pill("crit", "sin red") if R["en_curso"] else ""
            rows.append(f'<tr class="{"r0" if R["en_curso"] else ""}"><td><b>{esc(s["casa"])}</b><small>{esc(_nc(s["ciudad"]))} · {esc(s["marca"].title())} {esc(s["modelo"])}</small></td>' + "".join(f'<td class="n">{x}</td>' for x in celdas) + f'<td class="n">{soc_act}</td><td>{estado}</td></tr>')
        bat_head = '<th>Casa</th><th class="n">Cortes</th><th class="n">Tiempo<br>sin red</th><th class="n">Tiempo que<br>vio la casa</th><th class="n">Respaldo<br>(peor corte)</th><th class="n">SOC inicio → mín → fin<br>(mayor corte)</th><th class="n">SOC<br>actual</th><th>Ahora</th>'
        uno = len(RB) == 1
        sin_cortes = all(not R["cortes"] for R in RB)
        nota_bat = (f'SOC del último dato del inversor (hora debajo de cada valor). {", ".join(R["sys"]["casa"] for R in RB)} '
                    + ("solo tiene baterías instaladas" if uno else "solo tienen baterías instaladas")
                    + (": no cuenta" if uno else ": no cuentan") + " en generación, yield, cobertura ni exportación"
                    + ((", y no tuvo cortes de red" if uno else ", y no tuvieron cortes de red") if sin_cortes else "") + ".")
        tit_bat = "Casa solo con baterías (sin FV)" if uno else "Casas solo con baterías (sin FV)"
        sec_bat = tabla(bat_head, rows, 900) + f'<p class="note">{esc(nota_bat)}</p>'
    # detalle por corte
    def durante_txt(c):
        """Huecos de tensión a mitad del corte (ni al caer ni al volver la red): duración y hora de inicio de cada uno."""
        hs = [h for h in (c.get("hu") or []) if h.get("tipo") == "durante"]
        return "<br>".join((f'<span title="{esc(etiqueta_micro_corte(h))}">{fmt(h["d"])}</span>' if es_micro_corte(h) else fmt(h["d"])) + f'<small>{hb(h["a"])}</small>' for h in hs) if hs else "—"
    rows = []
    for R in con_cortes:
        for c in sorted(R["cortes"], key=lambda c: c["a"]):
            fin_c = "en curso" if c["b"] is None else hbd(c["b"])
            rows.append(f'<tr><td><b>{esc(R["sys"]["casa"])}</b><small>{esc(_nc(R["sys"]["ciudad"]))}</small></td><td>{hbd(c["a"])}{"≈" if c.get("estimado") else ""}</td><td>{fin_c}</td><td class="n">{fmt(c["dur"])}</td><td class="n">{fmt(c["caer"]) if c["caer"] else "—"}</td><td class="n">{durante_txt(c)}</td><td class="n">{fmt(c["volver"]) if c["volver"] else "—"}</td><td class="n">{fmt(c["perc"]) if c["perc"] else "—"}</td><td class="n">{(dec(c["cob"], 1) + " %") if c["cob"] is not None else "—"}</td><td class="n">{soc_txt(c)}</td></tr>')
    det_head = '<th>Sistema</th><th>Inicio</th><th>Fin</th><th class="n">Duración</th><th class="n">Hueco<br>al caer</th><th class="n">Hueco<br>durante</th><th class="n">Hueco<br>al volver</th><th class="n">Total que<br>vio la casa</th><th class="n">Respaldo</th><th class="n">SOC inicio → mín → fin</th>'
    sec_det = f'<details><summary>Detalle por corte ({len(rows)} filas)</summary><div style="margin-top:10px">{tabla(det_head, rows, 900)}</div></details>' if rows else ""

    # rendimiento
    rows = []
    for c in ciudades:
        _pt = patron_yield(c); _pm = patron_ventana(c, meses_v)
        rows.append(f'<tr class="ciudad"><td colspan="{5 + ndias}">{esc(_nc(c))}{f" · yield patrón de {mes_largo} {dec(_pm, 0)} kWh/kWp·año ({_pt} × {dec(_pm / _pt, 2)})" if _pt else ""}</td></tr>')
        for R in [R for R in RS if R["sys"]["ciudad"] == c]:
            s = R["sys"]
            cols = "".join(f'<td class="n">{_kwh(R["pv"].get(d0))}</td>' for d0, _ in dias)
            fl = _pill({"crit": "crit", "warn": "warn", "off": "off"}[R["flag"][0]], R["flag"][1]) if R["flag"] else ""
            rows.append(f'<tr><td><b>{esc(s["casa"])}</b><small>{esc(s["marca"].title())} {esc(s["modelo"])} · {dec(s["cap"], 2) if s["cap"] else "—"} kWp</small></td>{cols}<td class="n"><b>{_kwh(R["pv_tot"])}</b></td><td class="n">{dec(R["sy_anual"], 0) if R["sy_anual"] is not None else "—"}</td><td class="n">{(dec(100*R["ratio"], 0) + " %") if R["ratio"] is not None else "—"}</td><td>{fl}</td></tr>')
    pv_head = '<th>Sistema</th>' + "".join(f'<th class="n">{esc(n)}<br>00:00–24:00<br>kWh</th>' for n in nombre_dias) + '<th class="n">Total<br>kWh</th><th class="n">Yield anual<br>proyectado<br>kWh/kWp·año</th><th class="n">Frente al<br>patrón del mes</th><th>Alerta</th>'
    sec_pv = tabla(pv_head, rows, 760 + 60 * ndias)

    # exportación
    rows = []
    for c in ciudades:
        rows.append(f'<tr class="ciudad"><td colspan="{7 + len(segs_ex)}">{esc(_nc(c))}</td></tr>')
        for R in sorted([R for R in RS if R["sys"]["ciudad"] == c], key=lambda R: -(R["exp"].get("total") or 0)):
            s = R["sys"]; t = R["exp"].get("total")
            cols = "".join(f'<td class="n">{_kwh(R["exp"].get(d0), 2)}</td>' for d0, _, _ in segs_ex)
            share = (100 * t / R["pv_tot"]) if (t is not None and R["pv_tot"]) else None
            rows.append(f'<tr><td><b>{esc(s["casa"])}</b></td>{cols}<td class="n"><b>{_kwh(t, 2)}</b></td><td class="n">{_kwh(R["imp"].get("total"), 1)}</td><td class="n">{_kwh(R["cons"].get("total"), 1)}</td><td class="n">{(dec(share, 1) + " %") if share is not None else "—"}</td><td class="n">{_kwh(R["cons_cli"], 1)}</td><td class="n"><b>{(dec(R["cob_sol"], 0) + " %") if R["cob_sol"] is not None else "—"}</b></td></tr>')
    ex_head = ('<th>Sistema</th>'
               + "".join(f'<th class="n">{_dia(d0)}<br>{_rango(a, b)}<br>kWh</th>' for d0, a, b in segs_ex)
               + f'<th class="n">Exportada<br>{vent_h}<br>kWh</th><th class="n">Importada<br>{vent_h}<br>kWh</th><th class="n">Consumo lado respaldado<br>{vent_h}<br>kWh</th>'
               + f'<th class="n">Exportada / generada<br>(ventana ÷ generación<br>{per_dias})</th><th class="n">Consumo del cliente<br>{per_dias}<br>kWh</th><th class="n">Cobertura solar<br>{per_dias}</th>')
    sec_ex = tabla(ex_head, rows, 900 + 80 * len(segs_ex))

    # comunicación
    rows = []
    for R, nom, t in sorted(stale, key=lambda x: x[2]):
        rows.append(f'<tr><td><b>{esc(R["sys"]["casa"])}</b><small>{esc(_nc(R["sys"]["ciudad"]))}</small></td><td>{nom}</td><td>{hbd(t)}</td><td class="n">{fmt((W1 - t) / 1000)}</td></tr>')
    sec_com = tabla('<th>Sistema</th><th>Dispositivo</th><th>Último dato / offline desde</th><th class="n">Hace</th>', rows, 520) if rows else '<p class="note">Todos los medidores e inversores reportaron en las últimas 2 h y ningún gateway está offline.</p>'

    # resumen por ciudad
    rows = []
    for c in ciudades:
        g = [R for R in RS if R["sys"]["ciudad"] == c]
        pvc = sum(R["pv_tot"] for R in g if R["pv_tot"] is not None)
        _gy = [R for R in g if R["pv_tot"] is not None and cap_ok(R)]
        yc = (sum(R["pv_tot"] for R in _gy) / sum(max(1, R["pv_n"]) * R["sys"]["cap"] for R in _gy) * 365) if _gy else None
        _g = [R for R in g if R["cons_cli"] and R["cons_cli"] > 0 and R["pv_tot"] is not None]
        cobc = (100 * sum(R["pv_tot"] for R in _g) / sum(R["cons_cli"] for R in _g)) if _g else None
        exc = sum(R["exp"]["total"] for R in g if R["exp"].get("total") is not None)
        sd = sum(1 for R in g if R["ult"]["inv"] is None or W1 - R["ult"]["inv"] > 2 * 3600000)
        cuts = sum(len(R["cortes"]) for R in g)
        rows.append(f'<tr><td><b>{esc(_nc(c))}</b></td><td class="n">{len(g)}</td><td class="n">{sum(1 for R in g if R["cortes"])}</td><td class="n">{cuts}</td><td class="n">{sum(1 for R in g if R["en_curso"])}</td><td class="n">{dec(pvc, 0)}</td><td class="n">{dec(yc, 0) if yc else "—"}</td><td class="n">{(dec(cobc, 0) + " %") if cobc is not None else "—"}</td><td class="n">{dec(exc, 1)}</td></tr>')
    sec_ciu = tabla('<th>Ciudad</th><th class="n">Sistemas</th><th class="n">Con<br>cortes</th><th class="n">Cortes</th><th class="n">Sin red<br>ahora</th><th class="n">Generación<br>FV kWh</th><th class="n">Yield anual proyectado<br>kWh/kWp·año</th><th class="n">Cobertura<br>solar</th><th class="n">Exportada<br>kWh</th>', rows, 760)

    # por día (lunes)
    sec_dia = ""
    if ndias > 1:
        rows = []
        for d0, d1 in dias:
            pvd = sum(R["pv"].get(d0) or 0 for R in RS); exd = sum(R["exp"].get(d0) or 0 for R in RS); imd = sum(R["imp"].get(d0) or 0 for R in RS)
            cd = [(R, c) for R in RS for c in R["cortes"] if d0 <= c["a"] < d1]
            sd = len(set(id(R) for R, c in cd))
            rows.append(f'<tr><td><b>{_dia(d0)}</b></td><td class="n">{len(cd)}</td><td class="n">{sd}</td><td class="n">{dec(pvd, 0)}</td><td class="n">{dec(exd, 0)}</td><td class="n">{dec(imd, 0)}</td></tr>')
        sec_dia = '<section><details><summary>Por día</summary><div style="margin-top:10px">' + tabla('<th>Día</th><th class="n">Cortes<br>iniciados</th><th class="n">Sistemas<br>con cortes</th><th class="n">Generación FV<br>kWh</th><th class="n">Exportada<br>kWh</th><th class="n">Importada<br>kWh</th>', rows, 620) + '<p class="note" style="margin-top:10px">' + ('Cada día va de 00:00 a 24:00 (hora de Bogotá) en todas las columnas.' if W0 == dias[0][0] else 'El viernes cuenta desde las 07:00 en cortes, exportación e importación; la generación FV es la del día completo.') + '</p></div></details></section>'

    # ------------------------------------------------ panel gráfico: semáforo, línea de tiempo, baterías y yield
    sec_vis = ""
    mapa_blq = ""
    mapa_js = ""
    if VISUAL:
        _niv = {"Respaldo total": "g", "Respaldo total con transferencia": "g", "Retardo de transferencia": "w", "Caída durante el respaldo": "c", "Sin respaldo": "c", VEREDICTO_SIN_DATO: "n"}
        _ico = {"g": "✓", "w": "▲", "c": "✕", "n": "?"}
        _orden_v = ["Respaldo total", "Respaldo total con transferencia", "Retardo de transferencia", "Caída durante el respaldo", "Sin respaldo", VEREDICTO_SIN_DATO]
        _cs = [R for R in RS if R["cortes"]]
        _ult = {R["sys"]["casa"]: max(R["cortes"], key=lambda c: c["a"]) for R in _cs}
        _por_v = {v: sorted([k for k, c in _ult.items() if c.get("veredicto") == v], key=num_casa) for v in _orden_v}
        tarjetas = ""
        for v in _orden_v:
            casas = _por_v[v]
            if v == VEREDICTO_SIN_DATO and not casas:
                continue                      # la tarjeta de «sin dato» solo aparece cuando hay casos
            niv = _niv[v]
            lista = ", ".join(casas) if casas and len(casas) <= 12 else (f"{len(casas)} casas (ver tabla)" if casas else "ninguna")
            tarjetas += f'<div class="sm-card {niv}"><div class="t"><span class="ic" aria-hidden="true">{_ico[niv]}</span>{esc(v)}</div><div class="v">{len(casas)}</div><small>{esc(lista)}</small></div>'
        # línea de tiempo por casa: una barra por corte, coloreada según su veredicto
        X0, PW, RH = 96, 880, 17

        def icono_bateria(ix, cy, soc, cls=""):
            """Icono de batería (8 x 5 px) con el nivel de carga; señala que el número de la barra es el SOC y no el respaldo."""
            nivel = max(0.0, min(1.0, soc / 100))
            return (f'<rect class="bat {cls}" x="{ix:.1f}" y="{cy - 2.5:.1f}" width="8" height="5" rx="1"/>'
                    f'<rect class="bat-f {cls}" x="{ix + 1.2:.1f}" y="{cy - 1.3:.1f}" width="{5.6 * nivel:.1f}" height="2.6"/>'
                    f'<rect class="bat-f {cls}" x="{ix + 8:.1f}" y="{cy - 1.2:.1f}" width="1.3" height="2.4"/>')
        filas = sorted(_cs, key=lambda R: (ordenar_ciudad(R["sys"]["ciudad"]), num_casa(R["sys"]["casa"])))
        span = max(1, W1 - W0)
        xt = lambda t: X0 + (min(max(t, W0), W1) - W0) / span * PW
        svg = []
        y = 38
        h_svg = 38 + len(filas) * RH + len({R["sys"]["ciudad"] for R in filas}) * 18 + 22
        # rejilla de horas cada 3 h (referida a la hora local de Bogotá)
        # eje de horas: una línea por hora en la ventana corta (reporte del día), cada 3 h hasta 36 h y cada 6 h en periodos largos, donde la medianoche lleva el día
        paso_g = 3600000 if span <= 18 * 3600000 else (3 * 3600000 if span <= 36 * 3600000 else (6 * 3600000 if span <= 8 * 86400000 else 86400000))
        t_h = W0 - (W0 + 5 * 3600000) % paso_g + paso_g
        if span > 36 * 3600000:     # periodo largo: marcas en horas locales redondas (00, 06, 12, 18) para que la medianoche lleve el día
            t_h = ((W0 - 5 * 3600000) // paso_g) * paso_g + 5 * 3600000
            if t_h < W0:
                t_h += paso_g       # la marca del borde izquierdo se dibuja si el periodo empieza justo a una hora redonda (p. ej. 00:00)
        # cada marca lleva la hora y, encima, la fecha, para saber a qué día pertenece cada corte; si las marcas quedan muy juntas (< 62 px) la fecha va solo en la primera y en cada medianoche
        fecha_en_todas = PW * paso_g / span >= 62
        primera = True
        while t_h < W1:
            x = xt(t_h)
            _f = fecha_bog(t_h); _medianoche = _f.hour == 0 and _f.minute == 0
            _dia_g = _medianoche and span > 36 * 3600000          # en periodos largos la medianoche marca el cambio de día con una línea más visible
            fecha_g = f'<text class="ax ax-f" x="{x:.1f}" y="11" text-anchor="middle">{DIAS[_f.weekday()][:3]} {_f.day} {MESES[_f.month - 1]}</text>' if (fecha_en_todas or primera or _medianoche) else ""
            _hora_t = hb(t_h)
            if paso_g == 86400000:
                fecha_g = f'<text class="ax ax-f" x="{x:.1f}" y="11" text-anchor="middle">{MESES[_f.month - 1]}</text>' if (primera or _f.day == 1) else ""
                _hora_t = f"{DIAS[_f.weekday()][:3]} {_f.day}"
            svg.append(f'<line class="grid{" dia" if _dia_g else ""}" x1="{x:.1f}" y1="28" x2="{x:.1f}" y2="{h_svg - 20}"/>{fecha_g}<text class="ax{" ax-d" if _dia_g else ""}" x="{x:.1f}" y="24" text-anchor="middle">{_hora_t}</text>')
            primera = False
            t_h += paso_g
        ciu_ant = None
        for R in filas:
            s = R["sys"]
            if s["ciudad"] != ciu_ant:
                ciu_ant = s["ciudad"]
                svg.append(f'<text class="lbl" x="4" y="{y + 11}">{esc(_nc(ciu_ant))}</text>')
                y += 18
            svg.append(f'<text class="sm" x="{X0 - 8}" y="{y + 11}" text-anchor="end">{esc(s["casa"])}</text><line class="lane" x1="{X0}" y1="{y + RH - 1}" x2="{X0 + PW}" y2="{y + RH - 1}"/>')
            _orden = sorted(R["cortes"], key=lambda c_: c_["a"])
            for _i, c in enumerate(_orden):
                b = c["b"] if c["b"] is not None else W1
                if b < W0 or c["a"] > W1:
                    continue
                x1, x2 = xt(c["a"]), xt(b)
                w = max(4.0, x2 - x1)
                # SOC al inicio del corte; si no hay dato, el último dato registrado de la casa (se marca con «último dato»)
                soc_i, soc_nota = c.get("soc0"), ""
                if soc_i is not None and c.get("soc0_viejo"):
                    soc_nota = f" (último dato registrado, {hb(c['soc0_t'])})"
                if soc_i is None:
                    prev_s = [(t_, v_) for t_, v_ in (R.get("soc") or []) if v_ is not None and t_ <= c["a"]]
                    if prev_s:
                        soc_i, soc_nota = prev_s[-1][1], f" (último dato registrado, {hb(prev_s[-1][0])})"
                    elif R.get("soc_ult"):
                        soc_i, soc_nota = R["soc_ult"][1], f" (último dato registrado, {hb(R['soc_ult'][0])})"
                soc_txt_c = f'SOC al inicio {soc_i:.0f} %{soc_nota}' if soc_i is not None else "SOC sin dato"
                tip = f'{s["casa"]} · {hb(c["a"])}–{"en curso" if c["b"] is None else hb(c["b"])} · sin red {fmt(c["dur"] or 0)} · la casa vio {fmt(c["perc"]) if c.get("perc") else "0 s"} · respaldo {dec(c["cob"], 1) + " %" if c.get("cob") is not None else "—"} · {soc_txt_c} · {c.get("veredicto") or ""}'
                # SOC al inicio del corte, siempre dentro de la barra (decisión del usuario) y con icono de batería para no
                # confundirlo con el % de respaldo: icono + "SOC 39%" si la barra es ancha, icono + "39%" en letra chica,
                # icono + "39" si es muy angosta (corte corto frente a las 24 h); solo si ni así cabe, a su derecha
                etiqueta = ""
                if soc_i is not None and (c["dur"] or 0) >= 300:
                    ast = "*" if soc_nota else ""
                    dig = f'{soc_i:.0f}{ast}'
                    cy = y + 8
                    if w >= 62:
                        etiqueta = icono_bateria(x1 + 3, cy, soc_i) + f'<text class="soc-t" x="{x1 + 15.5:.1f}" y="{y + 12}">SOC {dig}%</text>'
                    elif w >= 5.2 * (len(dig) + 1) + 17:
                        etiqueta = icono_bateria(x1 + 3, cy, soc_i) + f'<text class="soc-t sm" x="{x1 + 15.5:.1f}" y="{y + 11.5}">{dig}%</text>'
                    elif w >= 5.2 * len(dig) + 13.5:
                        etiqueta = icono_bateria(x1 + 1.5, cy, soc_i) + f'<text class="soc-t sm" x="{x1 + 12.3:.1f}" y="{y + 11.5}">{dig}</text>'
                    else:
                        # a la derecha de la barra solo si no se monta sobre la siguiente barra de la fila (el SOC siempre está en el cursor)
                        _sig = xt(_orden[_i + 1]["a"]) if _i + 1 < len(_orden) else X0 + PW + 8
                        if x1 + w + 4 + 16.5 + 5.7 * (len(dig) + 5) < _sig:
                            etiqueta = icono_bateria(x1 + w + 4, cy, soc_i, "out") + f'<text class="soc-t out" x="{x1 + w + 16.5:.1f}" y="{y + 12}">SOC {dig}%</text>'
                # barra combinada: toda la barra es el tiempo sin red (verde = respaldado); en rojo, los tramos que vio el cliente (huecos de tensión)
                rojos, micros = "", ""
                for h in c.get("hu") or []:
                    hu_fin = h["b"] if h.get("b") else h["a"] + int(h["d"] * 1000)
                    if hu_fin < W0 or h["a"] > W1:
                        continue
                    hx1, hx2 = xt(h["a"]), xt(hu_fin)
                    wr = max(2.0, hx2 - hx1)
                    rojos += f'<rect class="tl c" x="{hx1:.1f}" y="{y + 2}" width="{wr:.1f}" height="{RH - 5}"/>'
                    if es_micro_corte(h):
                        # etiqueta oculta (solo al pasar el cursor o tocar): "Micro corte · N s"; la zona sensible es más ancha que la franja para poder apuntarle
                        hw = max(6.0, wr + 3)
                        micros += (f'<g class="mc"><title>{esc(etiqueta_micro_corte(h))} · {hb(h["a"], True)} · {esc(s["casa"])} · interrupción intermedia con la red caída</title>'
                                   f'<rect class="hit" x="{hx1 + wr / 2 - hw / 2:.1f}" y="{y + 2}" width="{hw:.1f}" height="{RH - 5}"/></g>')
                svg.append(f'<g class="tg"><title>{esc(tip)}</title><rect class="tl {"n" if c.get("sin_dato") else "g"}" x="{x1:.1f}" y="{y + 2}" width="{w:.1f}" height="{RH - 5}" rx="2"/>{rojos}{etiqueta}{micros}</g>')
            y += RH
        linea_t = f'<div class="scroll"><svg viewBox="0 0 {X0 + PW + 32} {h_svg}" role="img" aria-label="Cortes de red por casa en la ventana, coloreados por veredicto de respaldo" style="min-width:760px">{"".join(svg)}</svg></div>'
        leyenda_t = '<div class="legend"><span><svg class="bat-lg" width="12" height="8" viewBox="0 0 12 8" aria-hidden="true"><rect class="bat" x="0.5" y="0.5" width="9" height="7" rx="1.2"/><rect class="bat-f" x="2" y="2" width="3.5" height="4"/><rect class="bat-f" x="9.5" y="2.5" width="1.5" height="3"/></svg>SOC: carga de la batería al inicio del corte, no es el respaldo (cortes de 5 min o más; * = último dato registrado)</span><span><i class="lg g"></i>✓ Tiempo respaldado (la casa tuvo tensión)</span><span><i class="lg c"></i>✕ Tiempo que vio el cliente (sin tensión)</span><span>la barra completa es el tiempo total sin red</span>' + ('<span><i class="lg n"></i>? Sin dato del respaldo (el inversor dejó de reportar)</span>' if any(c_.get("sin_dato") for R_ in _cs for c_ in R_["cortes"]) else '') + '</div>'
        # baterías: SOC actual de los sistemas por debajo de 50 %, con la reserva marcada
        TODOS_V = list(RS) + list(RB)
        socs = sorted(((R["sys"]["casa"], R["soc_ult"][1]) for R in TODOS_V if R["soc_ult"]), key=lambda x: x[1])
        bajos = [(k, v) for k, v in socs if v <= 50]
        filas_s = "".join(
            f'<div class="soc-row"><span class="sn">{esc(k)}</span><div class="soc"><div class="track"><i class="{"crit" if v <= RESERVA else "warn"}" style="width:{max(v, 1):.0f}%"></i><b style="left:{RESERVA:.0f}%" title="reserva {RESERVA:.0f} %"></b></div><span class="num">{v:.0f} %</span></div></div>'
            for k, v in bajos)
        n_res = sum(1 for k, v in socs if v <= RESERVA)
        bloque_soc = f'<div class="soc-grid">{filas_s}</div><div class="legend"><span><i class="lg c"></i>en reserva (≤ {RESERVA:.0f} %)</span><span><i class="lg w"></i>entre {RESERVA:.0f} y 50 %</span><span>la marca vertical es la reserva</span><span>{len(socs) - len(bajos)} sistemas por encima de 50 % no se dibujan</span></div>' if bajos else "<p class=\"note\">Todos los sistemas tienen más de 50 % de batería.</p>"
        # yield frente al patrón de su región
        pts = [(R, R["ratio"]) for R in RS if R.get("ratio") is not None]
        lan = [c for c in ciudades if any(R["sys"]["ciudad"] == c for R, _ in pts)]
        XY0, PY, LH = 96, 840, 40
        sy = []
        escx = lambda r: XY0 + min(max(r, 0), 1.6) / 1.6 * PY
        for tick in (0, .25, .5, .75, YIELD_ALERTA, 1.0, 1.25, 1.5):
            x = escx(tick)
            cls = "pat" if tick == 1.0 else ("lim" if tick == YIELD_ALERTA else "grid")
            sy.append(f'<line class="{cls}" x1="{x:.1f}" y1="14" x2="{x:.1f}" y2="{14 + len(lan) * LH}"/><text class="ax" x="{x:.1f}" y="{14 + len(lan) * LH + 14}" text-anchor="middle">{tick * 100:.0f} %</text>')
        for i, c in enumerate(lan):
            yy = 14 + i * LH
            sy.append(f'<text class="lbl" x="4" y="{yy + 24}">{esc(_nc(c))}</text><line class="lane" x1="{XY0}" y1="{yy + LH}" x2="{XY0 + PY}" y2="{yy + LH}"/>')
            grp = sorted([(R, r) for R, r in pts if R["sys"]["ciudad"] == c], key=lambda x: x[1])
            for j, (R, r) in enumerate(grp):
                niv = "w" if r < YIELD_ALERTA else "ok"
                tip = f'{R["sys"]["casa"]} · yield {dec(R["sy_anual"], 0)} kWh/kWp·año · {dec(100 * r, 0)} % del patrón' + (f' · {R["flag"][1]}' if R["flag"] else "")
                sy.append(f'<circle class="yd {niv}" cx="{escx(r):.1f}" cy="{yy + 14 + (j % 3) * 8}" r="5"><title>{esc(tip)}</title></circle>')
        n_baj = sum(1 for _, r in pts if r < YIELD_ALERTA)
        grafico_y = f'<div class="scroll"><svg viewBox="0 0 {XY0 + PY + 20} {14 + len(lan) * LH + 22}" role="img" aria-label="Yield proyectado de cada casa frente al patrón de su región" style="min-width:720px">{"".join(sy)}</svg></div><div class="legend"><span><i class="dotl ok"></i>≥ {YIELD_ALERTA * 100:.0f} % del patrón</span><span><i class="dotl w"></i>▲ por debajo de {YIELD_ALERTA * 100:.0f} % ({n_baj} sistemas)</span><span>línea continua: 100 % del patrón de su región en {mes_largo} · punteada: {YIELD_ALERTA * 100:.0f} %</span></div>'
        # tarjetas por ciudad, con el color de la peor situación de la ciudad
        _prio = {"n": 0, "g": 0, "w": 1, "c": 2}
        tarj_c = ""
        for c in ciudades:
            g = [R for R in RS if R["sys"]["ciudad"] == c]
            con = [R for R in g if R["cortes"]]
            peor = "g"
            for R in con:
                v = _niv.get(_ult[R["sys"]["casa"]].get("veredicto"), "g")
                if _prio[v] > _prio[peor]:
                    peor = v
            if any(R["en_curso"] for R in g):
                peor = "c"
            gen_c = sum(R["pv_tot"] for R in g if R["pv_tot"] is not None)
            ok_c = [R for R in g if R["cons_cli"] and R["cons_cli"] > 0 and R["pv_tot"] is not None]
            cob_c = 100 * sum(R["pv_tot"] for R in ok_c) / sum(R["cons_cli"] for R in ok_c) if ok_c else None
            cy_c = [R for R in g if R["pv_tot"] is not None and cap_ok(R)]
            y_c = sum(R["pv_tot"] for R in cy_c) / sum(max(1, R["pv_n"]) * R["sys"]["cap"] for R in cy_c) * 365 if cy_c else None
            pat_c = patron_ventana(c, meses_v)          # patrón del mes de la ciudad
            res_c = sum(1 for R in list(g) + [Q for Q in RB if Q["sys"]["ciudad"] == c] if R["soc_ult"] and R["soc_ult"][1] <= RESERVA)
            ico = _ico[peor]
            tarj_c += (f'<div class="sm-card {peor}"><div class="t"><span class="ic" aria-hidden="true">{ico}</span>{esc(_nc(c))}</div>'
                       f'<div class="v">{len(con)}<span class="de"> de {len(g)}</span></div><small>sistemas con cortes</small>'
                       f'<div class="kv"><span>Generación</span><b>{dec(gen_c, 0)} kWh</b></div>'
                       f'<div class="kv"><span>Cobertura solar</span><b>{dec(cob_c, 0) + " %" if cob_c is not None else "—"}</b></div>'
                       f'<div class="kv"><span>Yield vs patrón</span><b>{dec(100 * y_c / pat_c, 0) + " %" if (y_c and pat_c) else "—"}</b></div>'
                       f'<div class="kv"><span>Baterías en reserva</span><b>{res_c}</b></div></div>')
        # generación frente a consumo del cliente, por ciudad (un solo eje: kWh)
        filas_g = []
        for c in ciudades + [None]:
            g = [R for R in RS if c is None or R["sys"]["ciudad"] == c]
            ok_c = [R for R in g if R["cons_cli"] and R["cons_cli"] > 0 and R["pv_tot"] is not None]
            if ok_c:
                filas_g.append(("Portafolio Sunny" if c is None else _nc(c), sum(R["pv_tot"] for R in ok_c), sum(R["cons_cli"] for R in ok_c)))
        mx = max([max(a, b) for _, a, b in filas_g] or [1])
        GX, GW, GH = 130, 600, 50
        sg = []
        for i, (nom, a, b) in enumerate(filas_g):
            yy = 8 + i * GH
            wa, wb = a / mx * GW, b / mx * GW
            sg.append(f'<text class="lbl" x="4" y="{yy + 24}">{esc(nom)}</text>'
                      f'<rect class="gb gen" x="{GX}" y="{yy + 4}" width="{max(wa, 2):.1f}" height="16" rx="3"><title>{esc(nom)} · generación FV {dec(a, 0)} kWh</title></rect><text class="sm" x="{GX + wa + 6:.1f}" y="{yy + 17}">{dec(a, 0)} kWh</text>'
                      f'<rect class="gb con" x="{GX}" y="{yy + 24}" width="{max(wb, 2):.1f}" height="16" rx="3"><title>{esc(nom)} · consumo de los clientes {dec(b, 0)} kWh</title></rect><text class="sm" x="{GX + wb + 6:.1f}" y="{yy + 37}">{dec(b, 0)} kWh</text>'
                      f'<text class="lbl" x="{GX + GW + 150}" y="{yy + 28}" text-anchor="end">{dec(100 * a / b, 0)} %</text>')
        sg.append(f'<text class="ax" x="{GX + GW + 150}" y="{6}" text-anchor="end">cobertura</text>')
        grafico_gc = f'<div class="scroll"><svg viewBox="0 0 {GX + GW + 160} {16 + len(filas_g) * GH}" role="img" aria-label="Generación FV frente al consumo de los clientes por ciudad" style="min-width:720px">{"".join(sg)}</svg></div><div class="legend"><span><i class="lg gen"></i>Generación FV (balance de medidores)</span><span><i class="lg con"></i>Consumo de los clientes</span><span>cobertura = generación ÷ consumo{_txt_cob}</span></div>'
        # batería en el corte más largo de cada casa: SOC al inicio → al final (con el mínimo), ordenadas de menor a mayor carga inicial
        dm = []
        for R in _cs:
            cm = max(R["cortes"], key=lambda c: c["dur"] or 0)
            if (cm["dur"] or 0) < 300 or cm.get("soc0") is None or cm.get("soc1") is None:
                continue
            dm.append((R, cm))
        dm.sort(key=lambda x: (x[1]["soc0"], num_casa(x[0]["sys"]["casa"])))
        DX0, DW, DH = 90, 700, 19
        sd_ = []
        dx = lambda v: DX0 + min(max(v, 0), 100) / 100 * DW
        for v in (0, 20, 40, 60, 80, 100):
            cls = "lim" if v == RESERVA else "grid"
            sd_.append(f'<line class="{cls}" x1="{dx(v):.1f}" y1="14" x2="{dx(v):.1f}" y2="{14 + len(dm) * DH}"/><text class="ax" x="{dx(v):.1f}" y="{14 + len(dm) * DH + 14}" text-anchor="middle">{v} %</text>')
        for i, (R, cm) in enumerate(dm):
            yy = 14 + i * DH + DH / 2
            s0, s1, smin = cm["soc0"], cm["soc1"], cm.get("socmin")
            en_res = smin is not None and smin <= RESERVA
            tip = f'{R["sys"]["casa"]} · corte {hb(cm["a"])}–{"en curso" if cm["b"] is None else hb(cm["b"])} ({fmt(cm["dur"] or 0)}) · SOC al inicio {s0:.0f} % · mínimo {smin:.0f} % · al final {s1:.0f} %' if smin is not None else f'{R["sys"]["casa"]} · SOC al inicio {s0:.0f} % · al final {s1:.0f} %'
            sd_.append(f'<g class="dm"><title>{esc(tip)}</title><text class="sm" x="{DX0 - 8}" y="{yy + 4:.1f}" text-anchor="end">{esc(R["sys"]["casa"])}</text>'
                       f'<rect class="hit" x="0" y="{yy - DH / 2:.1f}" width="{DX0 + DW + 120}" height="{DH}"/>'
                       f'<line class="dl2{" r" if en_res else ""}" x1="{dx(s0):.1f}" y1="{yy:.1f}" x2="{dx(s1):.1f}" y2="{yy:.1f}"/>'
                       + (f'<line class="mn{" r" if en_res else ""}" x1="{dx(smin):.1f}" y1="{yy - 5:.1f}" x2="{dx(smin):.1f}" y2="{yy + 5:.1f}"/>' if smin is not None else "")
                       + f'<circle class="d0" cx="{dx(s0):.1f}" cy="{yy:.1f}" r="4.5"/><circle class="d1{" r" if en_res else ""}" cx="{dx(s1):.1f}" cy="{yy:.1f}" r="4.5"/>'
                       f'<text class="soc-n" x="{DX0 + DW + 12}" y="{yy + 4:.1f}">{s0:.0f} → {s1:.0f} %</text></g>')
        n_baja = sum(1 for R, cm in dm if cm.get("socmin") is not None and cm["socmin"] <= RESERVA)
        n_baja_txt = _pl(n_baja, "casa", "casas")
        grafico_soc = f'<div class="scroll"><svg viewBox="0 0 {DX0 + DW + 110} {14 + len(dm) * DH + 22}" role="img" aria-label="Carga de la batería al inicio y al final del corte más largo de cada casa" style="min-width:720px">{"".join(sd_)}</svg></div><div class="legend"><span><i class="dotl hueco"></i>SOC al inicio del corte</span><span><i class="dotl ok"></i>SOC al final</span><span><i class="lg marca"></i>mínimo durante el corte</span><span><i class="lg c"></i>llegó a la reserva ({n_baja_txt})</span><span>línea punteada: reserva {RESERVA:.0f} %</span></div><p class="note">Se dibuja el corte más largo de cada casa entre los de 5 min o más ({len(dm)} casas), ordenadas de menor a mayor carga al inicio. Pasa el cursor sobre una fila para ver el detalle.</p>'
        # cuánto vio la casa en cada corte
        from collections import Counter as _Ctr
        todos_cc = [(R["sys"]["casa"], c) for R in _cs for c in R["cortes"] if not c.get("sin_dato")]      # sin los cortes sin dato del respaldo: sin huecos no es «Sin hueco»
        n_sd_h = sum(1 for R in _cs for c in R["cortes"] if c.get("sin_dato"))
        todos_c = [c for _, c in todos_cc]
        bins = [("Sin hueco", lambda p: not p), ("Menos de 30 s", lambda p: 0 < p < 30), ("30 s a 2 min", lambda p: 30 <= p < 120), ("2 a 5 min", lambda p: 120 <= p < 300), ("5 min o más", lambda p: p >= 300)]
        cnt = [sum(1 for c in todos_c if f(c.get("perc") or 0)) for _, f in bins]
        casas_b = []
        for _, f in bins:
            ct = _Ctr(k for k, c in todos_cc if f(c.get("perc") or 0))
            casas_b.append(", ".join(f"{k}" + (f" ×{n}" if n > 1 else "") for k, n in sorted(ct.items(), key=lambda kv: num_casa(kv[0]))))
        mc = max(cnt or [1]) or 1
        sh = []
        for i, ((nom, _), n) in enumerate(zip(bins, cnt)):
            yy = 6 + i * 28
            niv = "g" if i == 0 else ("a" if i < 3 else ("w" if i == 3 else "c"))
            tip_b = f"{nom}: {n} cortes · " + (casas_b[i] if casas_b[i] else "ninguna casa")
            sh.append(f'<g class="hg"><title>{esc(tip_b)}</title><rect class="hitb" x="0" y="{yy}" width="780" height="24"/><text class="sm" x="4" y="{yy + 15}">{nom}</text><rect class="hb {niv}" x="110" y="{yy + 2}" width="{max(n / mc * 640, 2):.1f}" height="18" rx="3"/><text class="lbl" x="{110 + max(n / mc * 640, 2) + 8:.1f}" y="{yy + 16}">{n}</text></g>')
        grafico_h = f'<div class="scroll"><svg viewBox="0 0 800 {12 + len(bins) * 28}" role="img" aria-label="Cantidad de cortes según el tiempo que la casa vio la interrupción" style="min-width:560px">{"".join(sh)}</svg></div><p class="note">Cada corte cuenta una vez ({len(todos_c)} en total{f"; no cuentan {_pl(n_sd_h, 'corte abierto', 'cortes abiertos')} de inversores que dejaron de reportar, sin dato del respaldo" if n_sd_h else ""}); pasa el cursor sobre una barra para ver qué casas son. «Tiempo que vio la casa» = suma de los huecos de tensión del medidor solar en ese corte.</p>'
        # ---- cortes por hora del día: cuántas casas perdieron la red en cada hora de la ventana
        n_h = int(round((W1 - W0) / 3600000))
        por_hora = [[] for _ in range(n_h)]
        for R in _cs:
            vistos_h = set()
            for c in R["cortes"]:
                i_h = int((c["a"] - W0) // 3600000)
                if 0 <= i_h < n_h and i_h not in vistos_h:
                    vistos_h.add(i_h)
                    por_hora[i_h].append(R["sys"]["casa"])
        mx_h = max([len(x) for x in por_hora] or [1]) or 1
        HX0, HW, HH = 30, 840, 130
        bw = HW / max(n_h, 1)
        sph = []
        for k in (0, mx_h // 2, mx_h):
            yk = 10 + HH - k / mx_h * HH
            sph.append(f'<line class="grid" x1="{HX0}" y1="{yk:.1f}" x2="{HX0 + HW}" y2="{yk:.1f}"/><text class="ax" x="{HX0 - 6}" y="{yk + 4:.1f}" text-anchor="end">{k}</text>')
        for i_h, casas_h in enumerate(por_hora):
            t_i = W0 + i_h * 3600000
            x = HX0 + i_h * bw
            alto = len(casas_h) / mx_h * HH
            lista_h = ", ".join(sorted(casas_h, key=num_casa)) if casas_h else "ninguna"
            niv_h = "c" if len(casas_h) >= 10 else ("w" if len(casas_h) >= 3 else "a")
            sph.append(f'<g class="hg"><title>{hb(t_i)}–{hb(t_i + 3600000)} · {_pl(len(casas_h), "casa", "casas")} · {esc(lista_h)}</title><rect class="hitb" x="{x:.1f}" y="10" width="{bw:.1f}" height="{HH + 18}"/>'
                       + (f'<rect class="hb {niv_h}" x="{x + 2:.1f}" y="{10 + HH - alto:.1f}" width="{max(bw - 4, 2):.1f}" height="{max(alto, 0):.1f}" rx="2"/><text class="lbl" x="{x + bw / 2:.1f}" y="{10 + HH - alto - 4:.1f}" text-anchor="middle">{len(casas_h)}</text>' if casas_h else "")
                       + (f'<text class="ax" x="{x + bw / 2:.1f}" y="{HH + 26}" text-anchor="middle">{hb(t_i)[:2]}</text>' if True else "") + '</g>')
        grafico_ph = f'<div class="scroll"><svg viewBox="0 0 {HX0 + HW + 10} {HH + 50}" role="img" aria-label="Casas que perdieron la red en cada hora de la ventana" style="min-width:720px"><g transform="translate(0,14)">{"".join(sph)}</g></svg></div><div class="legend"><span><i class="lg c"></i>10 casas o más</span><span><i class="lg w"></i>3 a 9 casas</span><span><i class="lg a"></i>1 o 2 casas</span><span>eje horizontal: hora local de inicio del corte; pasa el cursor para ver las casas</span></div>'
        # ---- mapa de calor: casas × eventos de red (% de respaldo del corte de la casa en cada evento)
        # entran al mapa todos los eventos de red de la ventana, incluso los de una sola casa (regla del usuario, 14-oct; antes solo los de 3 casas o más de un conjunto)
        evs = sorted(EV, key=lambda e: e["ini"])
        casas_hm = sorted({id(R): R for e in evs for R, _ in e["m"]}.values(), key=lambda R: (ordenar_ciudad(R["sys"]["ciudad"]), num_casa(R["sys"]["casa"])))
        grafico_hm = ""
        if evs and casas_hm:
            CWc, CHc, LX, TY = 62, 19, 92, 54
            shm = []
            _fecha_ev = lambda e_: (lambda f_: (f_.year, f_.month, f_.day))(fecha_bog(e_["ini"]))
            # causa de la falla del respaldo en las celdas rojas (< 90 %), a pedido del usuario (22-dic): «coloca una nota indicando la causa de la falla del respaldo,
            # ejemplo "Batería agotada, SOC x%"». Va en el tooltip de la celda y en una nota bajo el mapa, agrupada por causa.
            fallas_hm = []
            def _causa_falla(R_, c_):
                """(clave, SOC al inicio del corte, si es un dato viejo, SOC al caer la casa a mitad del corte) de un corte con respaldo por debajo de 90 %.
                «agotada»: SOC al inicio de RESERVA % o menos (la misma reserva de «Baterías en reserva»). «agota»: la batería tenía carga al inicio, pero la casa cayó a mitad del corte
                con la batería ya en la reserva. «sobre»: la batería estaba por encima de la reserva y no se agotó (toca revisar el inversor). «sin_soc»: no hay ningún dato de SOC."""
                soc_i_, viejo_ = c_.get("soc0"), bool(c_.get("soc0_viejo"))
                if soc_i_ is None:            # el mismo SOC de la línea de tiempo: si falta, el último dato registrado antes del corte
                    prev_ = [(t_, v_) for t_, v_ in (R_.get("soc") or []) if v_ is not None and t_ <= c_["a"]]
                    if prev_:
                        soc_i_, viejo_ = prev_[-1][1], True
                    elif R_.get("soc_ult"):
                        soc_i_, viejo_ = R_["soc_ult"][1], True
                if soc_i_ is None:
                    return "sin_soc", None, False, None
                if soc_i_ <= RESERVA:
                    return "agotada", soc_i_, viejo_, None
                durante_ = [h_ for h_ in (c_.get("hu") or []) if h_["tipo"] == "durante"]
                if durante_:
                    h0_ = min(durante_, key=lambda h_: h_["a"])
                    sc_ = [v_ for t_, v_ in (R_.get("soc") or []) if v_ is not None and t_ <= h0_["a"] + 300000]
                    if sc_ and sc_[-1] <= RESERVA:
                        return "agota", soc_i_, viejo_, sc_[-1]
                return "sobre", soc_i_, viejo_, None
            def _txt_causa(k_, soc_i_, viejo_, soc_c_):
                ast_ = "*" if viejo_ else ""
                if k_ == "agotada":
                    return f"batería agotada, SOC {soc_i_:.0f} %{ast_}"
                if k_ == "agota":
                    return f"batería agotada durante el corte, SOC {soc_i_:.0f} %{ast_} → {soc_c_:.0f} %"
                if k_ == "sobre":
                    return f"batería sobre la reserva, SOC {soc_i_:.0f} %{ast_}: revisar inversor"
                return "sin dato de SOC: revisar inversor"
            for j, e in enumerate(evs):
                x = LX + j * CWc
                f_ev = fecha_bog(e["ini"])
                fecha_txt = f"{DIAS[f_ev.weekday()][:3]} {f_ev.day} {MESES[f_ev.month - 1]}"
                if j and _fecha_ev(e) != _fecha_ev(evs[j - 1]):      # separador entre días distintos
                    shm.append(f'<line class="grid dia" x1="{x}" y1="0" x2="{x}" y2="{TY + len(casas_hm) * CHc}"/>')
                shm.append(f'<text class="ax ax-f" x="{x + CWc / 2:.1f}" y="12" text-anchor="middle">{fecha_txt}</text><text class="ax" x="{x + CWc / 2:.1f}" y="27" text-anchor="middle">{esc(_nc_corto(e["ciudad"]))}</text><text class="ax" x="{x + CWc / 2:.1f}" y="40" text-anchor="middle">{hb(e["ini"])}</text>')
            for i, R in enumerate(casas_hm):
                yy = TY + i * CHc
                shm.append(f'<text class="sm" x="{LX - 8}" y="{yy + 14}" text-anchor="end">{esc(R["sys"]["casa"])}</text>')
                for j, e in enumerate(evs):
                    mis = [c for Rm, c in e["m"] if Rm is R]
                    x = LX + j * CWc
                    if not mis:
                        shm.append(f'<rect class="hm n" x="{x + 1}" y="{yy + 1}" width="{CWc - 2}" height="{CHc - 2}" rx="2"/>')
                        continue
                    cobs_ = [c["cob"] for c in mis if c.get("cob") is not None]
                    v = min(cobs_) if cobs_ else None
                    niv = "n" if v is None else ("g" if v >= 99 else ("w" if v >= 90 else "c"))
                    if v is None and any(c.get("sin_dato") for c in mis):
                        niv = "sd"                 # corte abierto de un inversor que dejó de reportar: sin dato del respaldo (no es «la casa no tuvo ese corte»)
                    vio_ = sum(c.get("perc") or 0 for c in mis)
                    tip = f'{R["sys"]["casa"]} · {_nc(e["ciudad"])} {hbd(e["ini"])} · respaldo {dec(v, 1) + " %" if v is not None else "sin dato"} · la casa vio {fmt(vio_) if vio_ else ("sin dato" if niv == "sd" else "0 s")}'
                    if niv == "c":        # celda roja (respaldo < 90 %): causa de la falla, tomada del corte con el menor respaldo del evento
                        c_f = min((c for c in mis if c.get("cob") is not None), key=lambda c: c["cob"])
                        clave_f, soc_f, viejo_f, soc_cf = _causa_falla(R, c_f)
                        fallas_hm.append((R, clave_f, soc_f, viejo_f, soc_cf))
                        tip += " · causa: " + _txt_causa(clave_f, soc_f, viejo_f, soc_cf)
                    shm.append(f'<g><title>{esc(tip)}</title><rect class="hm {niv}" x="{x + 1}" y="{yy + 1}" width="{CWc - 2}" height="{CHc - 2}" rx="2"/><text class="hmt {niv}" x="{x + CWc / 2:.1f}" y="{yy + 14}" text-anchor="middle">{(dec(v, 1) if 97 <= v < 100 else dec(v, 0)) if v is not None else "—"}</text></g>')
            nota_causa_hm = ""
            if fallas_hm:        # nota bajo el mapa: una línea por causa, con las casas de las celdas rojas y su SOC al inicio del corte
                lin_hm, viejo_hm = [], False
                for k_hm, rotulo_hm in (("agotada", "Batería agotada"), ("agota", "Batería agotada durante el corte"), ("sobre", "Batería sobre la reserva, revisar inversor"), ("sin_soc", "Sin dato de SOC, revisar inversor")):
                    por_casa_hm = {}        # casa → SOC de sus celdas rojas con esta causa (sin repetir, en el orden del mapa)
                    for R_hm, kk_hm, soc_i_hm, viejo_f_hm, soc_c_hm in fallas_hm:
                        if kk_hm != k_hm:
                            continue
                        viejo_hm = viejo_hm or bool(viejo_f_hm)
                        socs_hm = por_casa_hm.setdefault(R_hm["sys"]["casa"], [])
                        if kk_hm != "sin_soc":
                            parte_hm = f"{soc_i_hm:.0f} %{'*' if viejo_f_hm else ''}" + (f" → {soc_c_hm:.0f} %" if kk_hm == "agota" else "")
                            if parte_hm not in socs_hm:
                                socs_hm.append(parte_hm)
                    if por_casa_hm:
                        lin_hm.append(f'<div><b>{rotulo_hm}:</b> ' + ", ".join(esc(cs_hm).replace(" ", "&nbsp;") + (f' (SOC {", ".join(ps_hm[:-1]) + " y " + ps_hm[-1] if len(ps_hm) > 1 else ps_hm[0]})' if ps_hm else "") for cs_hm, ps_hm in por_casa_hm.items()) + '.</div>')
                nota_causa_hm = ('<div class="causa-f"><div class="causa-t">Causa de la falla del respaldo (celdas rojas)</div>' + "".join(lin_hm)
                                 + f'<div class="note">SOC al inicio del corte; batería agotada = SOC de {RESERVA:.0f} % o menos (la reserva).{" * = último dato registrado antes del corte." if viejo_hm else ""}</div></div>')
            grafico_hm = f'<div class="scroll"><svg viewBox="0 0 {LX + len(evs) * CWc + 8} {TY + len(casas_hm) * CHc + 6}" role="img" aria-label="Porcentaje de respaldo de cada casa en cada evento de red" style="width:{LX + len(evs) * CWc + 8}px;min-width:0;max-width:none">{"".join(shm)}</svg></div><div class="legend"><span><i class="lg g"></i>✓ 99 % o más</span><span><i class="lg w"></i>▲ 90 a 99 %</span><span><i class="lg c"></i>✕ menos de 90 %</span><span><i class="lg vacia"></i>la casa no tuvo ese corte</span>' + ('<span><i class="lg n"></i>— sin dato del respaldo (el inversor dejó de reportar)</span>' if any(c_.get("sin_dato") for R_ in casas_hm for c_ in R_["cortes"]) else '') + '<span>cada celda es el % de respaldo del corte; incluye todos los eventos de red de la ventana</span></div>' + nota_causa_hm
        # ---- hora en que la batería llegó a 99 % (producción limitada)
        d_ult = dias[-1][0]
        _ll_info = {}
        if ndias > 3:
            def _med_ll(R):
                hs = sorted(fecha_bog(t_).hour + fecha_bog(t_).minute / 60 for t_ in R.get("lleno", {}).values() if t_ is not None)
                if not hs: return None
                m_ = hs[len(hs) // 2] if len(hs) % 2 else (hs[len(hs) // 2 - 1] + hs[len(hs) // 2]) / 2
                _ll_info[id(R)] = (len(hs), len(R.get("lleno", {})))
                return d_ult + int(round(m_ * 4)) * 900000       # hora del día mediana (a 15 min, como el muestreo), sobre un día de referencia
            pts5 = sorted(((R, _med_ll(R)) for R in RS if R.get("lleno")), key=lambda x: (x[1] is None, x[1]))
            pts5 = [(R, t_) for R, t_ in pts5 if t_ is not None]
        else:
            pts5 = sorted(((R, R["lleno"].get(d_ult)) for R in RS if R.get("lleno") and R["lleno"].get(d_ult) is not None), key=lambda x: x[1])
        n_no_llena = len(RS) - len(pts5)
        LXX, LW5, LH5 = 92, 760, 17
        hrs0, hrs1 = 6, 18
        xh = lambda t: LXX + (min(max((fecha_bog(t).hour + fecha_bog(t).minute / 60) - hrs0, 0), hrs1 - hrs0)) / (hrs1 - hrs0) * LW5
        s5 = []
        for h_ in range(hrs0, hrs1 + 1, 2):
            xg = LXX + (h_ - hrs0) / (hrs1 - hrs0) * LW5
            s5.append(f'<line class="grid" x1="{xg:.1f}" y1="14" x2="{xg:.1f}" y2="{14 + len(pts5) * LH5}"/><text class="ax" x="{xg:.1f}" y="{14 + len(pts5) * LH5 + 14}" text-anchor="middle">{h_:02d}:00</text>')
        xl = LXX + (LLENO_ANTES_H - hrs0) / (hrs1 - hrs0) * LW5
        s5.append(f'<line class="lim" x1="{xl:.1f}" y1="14" x2="{xl:.1f}" y2="{14 + len(pts5) * LH5}"/>')
        for i, (R, t) in enumerate(pts5):
            yy = 14 + i * LH5 + LH5 / 2
            hh_ = fecha_bog(t).hour
            niv = "w" if hh_ < LLENO_ANTES_H else ("t" if hh_ < LLENO_TARDE_H else "ok")
            tip = (f'{R["sys"]["casa"]} · hora mediana en que la batería llegó a {BATERIA_LLENA_SOC} % ({_ll_info[id(R)][0]} de {_ll_info[id(R)][1]} días): {hb(t)}' if id(R) in _ll_info else f'{R["sys"]["casa"]} · batería a {BATERIA_LLENA_SOC} % a las {hb(t)}') + (" · producción limitada" if niv == "w" else (" · producción limitada en la tarde" if niv == "t" else ""))
            s5.append(f'<g class="dm"><title>{esc(tip)}</title><text class="sm" x="{LXX - 8}" y="{yy + 4:.1f}" text-anchor="end">{esc(R["sys"]["casa"])}</text><line class="lane" x1="{LXX}" y1="{yy + LH5 / 2:.1f}" x2="{LXX + LW5}" y2="{yy + LH5 / 2:.1f}"/><circle class="yd {niv}" cx="{xh(t):.1f}" cy="{yy:.1f}" r="5"/><text class="soc-n" x="{xh(t) + 9:.1f}" y="{yy + 4:.1f}">{hb(t)}</text></g>')
        grafico_ll = f'<div class="scroll"><svg viewBox="0 0 {LXX + LW5 + 10} {14 + len(pts5) * LH5 + 22}" role="img" aria-label="Hora en que la batería de cada casa llegó a carga completa" style="min-width:720px">{"".join(s5)}</svg></div><div class="legend"><span><i class="dotl w"></i>▲ antes de las {LLENO_ANTES_H}:00 (pierde producción)</span><span><i class="dotl t"></i>entre las {LLENO_ANTES_H}:00 y las {LLENO_TARDE_H}:00</span><span><i class="dotl ok"></i>después de las {LLENO_TARDE_H}:00</span><span>línea punteada: las {LLENO_ANTES_H}:00 · {_pl(n_no_llena, "sistema", "sistemas")} no llegó a {BATERIA_LLENA_SOC} %</span></div>' if pts5 else ""
        # ---- dispersión: generación del día frente a potencia instalada (kWp), con las líneas del yield patrón
        p4 = [R for R in RS if cap_ok(R) and R["pv_tot"] is not None]
        grafico_dp = ""
        if p4:
            SX0, SW, SH = 54, 800, 280
            mxx = max(R["sys"]["cap"] for R in p4) * 1.08
            _pat_dp = {"Costa": patron_ventana("TURBACO", meses_v), "Cali": patron_ventana("CALI", meses_v)}          # patrón del mes
            mxy = max(max(R["pv_tot"] for R in p4), max(mxx * _pat_dp["Costa"] / 365 * ndias, 1)) * 1.05
            sx = lambda v: SX0 + v / mxx * SW
            sy_ = lambda v: 10 + SH - v / mxy * SH
            s4 = []
            for k in range(0, int(mxx) + 1, 2):
                s4.append(f'<line class="grid" x1="{sx(k):.1f}" y1="10" x2="{sx(k):.1f}" y2="{10 + SH}"/><text class="ax" x="{sx(k):.1f}" y="{SH + 26}" text-anchor="middle">{k}</text>')
            for k in range(0, int(mxy) + 1, 10):
                s4.append(f'<line class="grid" x1="{SX0}" y1="{sy_(k):.1f}" x2="{SX0 + SW}" y2="{sy_(k):.1f}"/><text class="ax" x="{SX0 - 6}" y="{sy_(k) + 4:.1f}" text-anchor="end">{k}</text>')
            for nom, pat in _pat_dp.items():
                yy2 = mxx * pat / 365 * ndias
                s4.append(f'<line class="pat" x1="{sx(0):.1f}" y1="{sy_(0):.1f}" x2="{sx(mxx):.1f}" y2="{sy_(yy2):.1f}"/><text class="lbl" x="{sx(mxx) - 4:.1f}" y="{sy_(yy2) + (-6 if nom == "Costa" else 16):.1f}" text-anchor="end">patrón {nom} ({dec(pat, 0)})</text>')
            for R in p4:
                r_ = R.get("ratio")
                niv = "w" if (r_ is not None and r_ < YIELD_ALERTA) else "ok"
                tip = f'{R["sys"]["casa"]} · {dec(R["sys"]["cap"], 2)} kWp · generó {dec(R["pv_tot"], 1)} kWh · yield {dec(R["sy_anual"], 0) if R["sy_anual"] is not None else "—"} · {dec(100 * r_, 0) + " % del patrón" if r_ is not None else ""}'
                s4.append(f'<circle class="yd {niv}" cx="{sx(R["sys"]["cap"]):.1f}" cy="{sy_(R["pv_tot"]):.1f}" r="5"><title>{esc(tip)}</title></circle>')
            grafico_dp = f'<div class="scroll"><svg viewBox="0 0 {SX0 + SW + 10} {SH + 52}" role="img" aria-label="Generación del día frente a la potencia instalada de cada casa" style="min-width:720px">{"".join(s4)}<text class="ax" x="{SX0 + SW / 2:.1f}" y="{SH + 46}" text-anchor="middle">potencia instalada (kWp)</text><text class="ax" x="12" y="{10 + SH / 2:.1f}" text-anchor="middle" transform="rotate(-90 12 {10 + SH / 2:.1f})">generación del día (kWh)</text></svg></div><div class="legend"><span><i class="dotl ok"></i>≥ {YIELD_ALERTA * 100:.0f} % del patrón</span><span><i class="dotl w"></i>▲ por debajo de 75 %</span><span>las líneas son la generación esperada con el yield patrón de cada región (kWp × patrón ÷ 365)</span></div>'
        # ---- ranking de las casas por energía exportada a la red (energyAE del medidor de red, en la ventana del reporte)
        rk = sorted([R for R in RS if R["exp"].get("total") is not None], key=lambda R: (-R["exp"]["total"], num_casa(R["sys"]["casa"])))
        grafico_rk = ""
        if rk:
            KX0, KW, KH = 116, 620, 17
            fk, uk, dk = 1, "kWh", 2      # siempre en kWh (decisión del usuario: en Wh generaba mucho ruido)
            # eje fijo en 5 kWh; si alguna casa exporta más de 5 kWh, el eje se ajusta (múltiplo de un paso "redondo")
            max_ex = max(R["exp"]["total"] for R in rk)
            paso_k = 1.0
            if max_ex > 5:
                import math as _m
                crudo = max_ex / 5
                mag = 10 ** _m.floor(_m.log10(crudo))
                paso_k = next(m_ * mag for m_ in (1, 2, 5, 10) if m_ * mag >= crudo)
            mxk = 5.0 if max_ex <= 5 else paso_k * _m.ceil(max_ex / paso_k)
            kx = lambda v: KX0 + v / mxk * KW
            sk = []
            for n_t in range(0, int(round(mxk / paso_k)) + 1):
                v_t = n_t * paso_k
                sk.append(f'<line class="grid" x1="{kx(v_t):.1f}" y1="10" x2="{kx(v_t):.1f}" y2="{10 + len(rk) * KH}"/><text class="ax" x="{kx(v_t):.1f}" y="{10 + len(rk) * KH + 14}" text-anchor="middle">{dec(v_t, 0)}{" kWh" if n_t == int(round(mxk / paso_k)) else ""}</text>')
            for i, R in enumerate(rk):
                yy = 10 + i * KH
                ex_k = R["exp"]["total"]; imp_k = R["imp"].get("total")
                tip = (f'#{i + 1} {R["sys"]["casa"]} · exportada {dec(ex_k * fk, dk)} {uk} (' + dec(ex_k, 3) + ' kWh)' + (f' · importada {dec(imp_k, 1)} kWh' if imp_k is not None else "")
                       + (f' · generó {dec(R["pv_tot"], 1)} kWh · exportó el {dec(100 * ex_k / R["pv_tot"], 1)} % de lo generado' if R.get("pv_tot") else ""))
                w_k = max(ex_k / mxk * KW, 2) if ex_k > 0 else 0
                barra = f'<rect class="gb gen" x="{KX0}" y="{yy + 2}" width="{w_k:.1f}" height="{KH - 5}" rx="2"/>' if w_k else ""
                sk.append(f'<g class="dm"><title>{esc(tip)}</title><rect class="hit" x="0" y="{yy}" width="{KX0 + KW + 80}" height="{KH}"/><text class="sm" x="{KX0 - 8}" y="{yy + 12}" text-anchor="end">{i + 1}. {esc(R["sys"]["casa"])}</text>{barra}<text class="soc-n" x="{KX0 + w_k + 6:.1f}" y="{yy + 12}">{dec(ex_k * fk, dk)} {uk}</text></g>')
            n_cero = sum(1 for R in rk if R["exp"]["total"] <= 0)
            grafico_rk = f'<div class="scroll"><svg viewBox="0 0 {KX0 + KW + 80} {10 + len(rk) * KH + 22}" role="img" aria-label="Ranking de las casas por energía exportada a la red" style="min-width:720px">{"".join(sk)}</svg></div><div class="legend"><span><i class="lg gen"></i>energía activa exportada a la red en la ventana ({uk})</span><span>{_pl(n_cero, "casa", "casas")} con 0 {uk} exportados</span><span>pasa el cursor para ver importada, generación y % exportado de cada casa</span></div>'
        # ---- reporte de interrupciones: tarjetas por ciudad y línea de tiempo de eventos de red
        tarj_c_int, grafico_ev = "", ""
        if getattr(args, "solo_interrupciones", False):
            _prio = {"n": 0, "g": 0, "w": 1, "c": 2}
            for c in ciudades:
                g = [R for R in RS if R["sys"]["ciudad"] == c]
                con = [R for R in g if R["cortes"]]
                peor = "g"
                for R in con:
                    v = _niv.get(_ult[R["sys"]["casa"]].get("veredicto"), "g")
                    if _prio[v] > _prio[peor]:
                        peor = v
                if any(R["en_curso"] for R in g):
                    peor = "c"
                evs_c = [e for e in EV if e["ciudad"] == c]
                cobs_c = [c_["cob"] for R in con for c_ in R["cortes"] if c_.get("cob") is not None]
                mayor_c = max((e["dur"] or 0 for e in evs_c), default=0)
                res_c = sum(1 for R in list(g) + [Q for Q in RB if Q["sys"]["ciudad"] == c] if R["soc_ult"] and R["soc_ult"][1] <= RESERVA)
                tarj_c_int += (f'<div class="sm-card {peor}"><div class="t"><span class="ic" aria-hidden="true">{_ico[peor]}</span>{esc(_nc(c))}</div>'
                               f'<div class="v">{len(con)}<span class="de"> de {len(g)}</span></div><small>sistemas con cortes</small>'
                               f'<div class="kv"><span>Cortes · eventos</span><b>{sum(len(R["cortes"]) for R in g)} · {len(evs_c)}</b></div>'
                               f'<div class="kv"><span>Evento más largo</span><b>{fmt(mayor_c) if mayor_c else "—"}</b></div>'
                               f'<div class="kv"><span>Respaldo mediano</span><b>{dec(st.median(cobs_c), 1) + " %" if cobs_c else "—"}</b></div>'
                               f'<div class="kv"><span>Sin red ahora</span><b>{sum(1 for R in g if R["en_curso"])}</b></div>'
                               f'<div class="kv"><span>Baterías en reserva</span><b>{res_c}</b></div></div>')
            evs_g = sorted(EV, key=lambda e: (ordenar_ciudad(e["ciudad"]), e["ini"]))
            if evs_g:
                EX0, EPW, ERH, ETX = 132, 560, 28, 14
                span_e = max(1, W1 - W0)
                xe = lambda t: EX0 + (min(max(t, W0), W1) - W0) / span_e * EPW
                h_ev = 24 + len(evs_g) * ERH + 6
                se = []
                paso_e = 3600000 if span_e <= 18 * 3600000 else 3 * 3600000
                t_h = W0 - (W0 + 5 * 3600000) % paso_e + paso_e
                while t_h < W1:
                    x = xe(t_h)
                    if paso_e > 3600000 or fecha_bog(t_h).hour % 2 == 0:
                        se.append(f'<text class="ax" x="{x:.1f}" y="12" text-anchor="middle">{hb(t_h)}</text>')
                    se.append(f'<line class="grid" x1="{x:.1f}" y1="18" x2="{x:.1f}" y2="{h_ev - 6}"/>')
                    t_h += paso_e
                se.append(f'<text class="ax" x="{EX0 + EPW + ETX}" y="12">afectados · duración típica · peor respaldo</text>')
                for i, e in enumerate(evs_g):
                    yy = 24 + i * ERH
                    mem = e["m"]
                    cobs_e = [(c_["cob"], R_["sys"]["casa"]) for R_, c_ in mem if c_.get("cob") is not None]
                    peor_e = min(cobs_e, default=None)
                    niv_e = "g" if (peor_e is None or peor_e[0] >= 99) else ("w" if peor_e[0] >= 90 else "c")
                    x1, x2 = xe(e["ini"]), xe(e["fin"] if e["fin"] is not None else W1)
                    w_e = max(6.0, x2 - x1)
                    n_tot = n_por_ciudad.get(e["ciudad"], 0)
                    txt_e = f'{e["n"]} de {n_tot} · {fmt(e["dur"]) if e["dur"] else "—"}' + (f' · {dec(peor_e[0], 1)} % ({peor_e[1]})' if peor_e else "")
                    tip_e = (f'{_nc(e["ciudad"])} · {hbd(e["ini"])}–{"en curso" if e["fin"] is None else hbd(e["fin"])} · {e["n"]} de {n_tot} sistemas · duración típica {fmt(e["dur"]) if e["dur"] else "—"}'
                             + (f' · peor respaldo {dec(peor_e[0], 1)} % ({peor_e[1]})' if peor_e else "")
                             + f' · casas con hueco: {len({id(R_) for R_, c_ in mem if (c_.get("perc") or 0) > 0})}')
                    se.append(f'<g class="tg"><title>{esc(tip_e)}</title><text class="sm" x="{EX0 - 8}" y="{yy + 15}" text-anchor="end">{esc(_nc_corto(e["ciudad"]) if ALIAS_CIUDAD else e["ciudad"].title()[:11])} {hb(e["ini"])}</text>'
                              f'<line class="lane" x1="{EX0}" y1="{yy + ERH - 3}" x2="{EX0 + EPW}" y2="{yy + ERH - 3}"/>'
                              f'<rect class="tl {niv_e}" x="{x1:.1f}" y="{yy + 3}" width="{w_e:.1f}" height="{ERH - 9}" rx="3"/>'
                              f'<text class="soc-n" x="{EX0 + EPW + ETX}" y="{yy + 16}">{esc(txt_e)}</text></g>')
                grafico_ev = (f'<div class="scroll"><svg viewBox="0 0 {EX0 + EPW + ETX + 360} {h_ev}" role="img" aria-label="Eventos de red del día por ciudad y hora" style="min-width:860px">{"".join(se)}</svg></div>'
                              '<div class="legend"><span><i class="lg g"></i>✓ peor casa con 99 % de respaldo o más</span><span><i class="lg w"></i>▲ peor casa entre 90 y 99 %</span><span><i class="lg c"></i>✕ peor casa con menos de 90 %</span>'
                              '<span>cada barra es un evento (varias casas de una ciudad sin red al mismo tiempo); su largo es el tiempo desde el primer corte hasta el último regreso de la red</span></div>')
        if MAPA:
            try:
                _it = []
                for _R, _bat in [(r_, False) for r_ in RS] + [(r_, True) for r_ in RB]:
                    _s = _R["sys"]
                    if _s.get("lat") is None:
                        continue
                    _nv, _tp = _estado_mapa(_R, W1, _bat)
                    _it.append(dict(casa=_s["casa"], ciudad=_s["ciudad"], zona=_s.get("zona_gw") or _s["zona"], lat=_s["lat"], lon=_s["lon"], n=_nv, tip=_tp, solo_bat=_bat))
                _it.sort(key=lambda i_: (ordenar_ciudad(i_["ciudad"]), num_casa(i_["casa"])))
                _ley_mapa = {"e": [("g", "Operativo"), ("s", "Off-grid: el inversor sin entrada de red"), ("o", "Desconectado: sin datos del inversor hace más de 2 h"), ("c", "Falla del inversor")],
                             "y": [("g", f"{100 * YIELD_ALERTA:.0f} % del patrón o más"), ("w", f"entre {100 * G_GRAVE:.0f} y {100 * YIELD_ALERTA:.0f} %"), ("s", f"menos de {100 * G_GRAVE:.0f} %"), ("c", "sin producción"), ("o", "sin dato o sin FV")],
                             "b": [("s", f"reserva ({RESERVA:.0f} % o menos)"), ("w", f"{RESERVA:.0f} a 50 %"), ("g", "más de 50 %"), ("o", "sin dato")]}
                _bases_mapa = MAPA.cargar_bases(os.path.join(HERE, "mapas_base"))
                if _it:
                    _txt_res = "batería en reserva"
                    _nota_mapa = ('Cada punto es un sistema, en la posición de su gateway (coordenadas de Metrum); «Estado» da un solo color por sistema al momento del reporte, sin combinar estados (verde, operativo; naranja, off-grid; gris, desconectado; rojo, falla del inversor); '
                                  'los cortes de la ventana están en «Puntos más relevantes» y la batería en reserva, en «Batería». «Rendimiento» usa el yield frente al patrón de su región y «Batería», el SOC al corte. ')
                    _bloque_mapa = ""
                    if MAPAZ:                                                  # un solo mapa con zoom; si falla, los recuadros de siempre
                        try:
                            _bloque_mapa = MAPAZ.bloque_mapa_zoom(_it, _ley_mapa, _txt_res, _bases_mapa)
                        except Exception as _e:
                            print(f"aviso: no se pudo armar el mapa con zoom ({_e}); se usan los recuadros por conjunto", file=sys.stderr)
                    if _bloque_mapa:
                        mapa_js = MAPAZ.JS
                        _nota_mapa += ('Arrastra para mover el mapa y acércalo con los botones + y −, Ctrl + rueda o dos dedos (en el celular un dedo sigue desplazando la página); los puntos que se tocan se agrupan en una rosca con el número de sistemas y la mezcla de estados, y se separan al acercar. '
                                       'Pasa el cursor o toca un punto o un grupo para ver su detalle; «Ir a» lleva a una ciudad o a un conjunto. El norte va arriba. ')
                    else:
                        _bloque_mapa = MAPA.bloque_mapa(_it, _ley_mapa, _txt_res, _bases_mapa)
                        mapa_js = MAPA.JS
                        _nota_mapa += ('Al pasar el cursor o tocar un punto sale el estado y su detalle. El norte va arriba; cada conjunto de 3 o más casas tiene su recuadro a escala de casa y los demás se agrupan por ciudad. ')
                    mapa_blq = (f'<h3>Mapa de los sistemas y su estado <span class="h3s">al corte del reporte, {hbd(W1)}</span></h3>' + _bloque_mapa
                                + '<p class="note">' + _nota_mapa + 'Mapa base dibujado con datos de OpenStreetMap (© colaboradores de OpenStreetMap, ODbL), guardados en <code>mapas_base/</code>, y contorno de países y ciudades de Natural Earth (dominio público); donde casi no hay nada mapeado queda en blanco o con rejilla.</p>')
            except Exception as _e:
                print(f"aviso: no se pudo armar el mapa de sistemas ({_e})", file=sys.stderr)
        sec_vis = f'''<section>
  <h2>Vista rápida</h2>
  <div class="card" style="display:flex;flex-direction:column;gap:18px">
    {('<h3>Semáforo del respaldo (último corte de cada casa)</h3><div class="sema">' + tarjetas + '</div>') if _cs else ''}
    <h3>Por ciudad</h3>
    <div class="sema">{tarj_c}</div>
    {mapa_blq}
    {('<h3>Cortes de red en la ventana, por casa</h3>' + linea_t + leyenda_t + '<p class="note">Cada barra es un corte: su largo es el tiempo total sin red, en verde lo que la casa estuvo respaldada y en rojo los tramos en que el cliente vio la interrupción (huecos de tensión del medidor solar). Pasa el cursor para ver la duración, el tiempo que vio la casa, su % de respaldo y el veredicto. Los cortes y huecos de segundos se dibujan con un ancho mínimo para que se vean.' + (' En gris, los cortes abiertos de inversores que dejaron de reportar y no dejaron huecos en el medidor solar: no se sabe si la casa estuvo respaldada.' if any(c_.get("sin_dato") for R_ in _cs for c_ in R_["cortes"]) else '') + '</p>') if _cs else ''}
    {('<h3>Respaldo de cada casa en los eventos de red</h3>' + grafico_hm) if grafico_hm else ''}
    {('<h3>Cuánto vio la casa en cada corte</h3>' + grafico_h) if _cs else ''}
    {('<h3>Batería durante el corte más largo de cada casa</h3>' + grafico_soc) if _cs else ''}
    <h3>Baterías por debajo de 50 % al corte del reporte, {hbd(W1)} ({n_res} en reserva)</h3>
    {bloque_soc}
    <h3>Generación frente a consumo de los clientes</h3>
    {grafico_gc}
    {('<h3>Ranking de las casas por energía exportada</h3>' + grafico_rk) if grafico_rk else ''}
    <h3>Yield frente al patrón de su región</h3>
    {grafico_y}
    {('<h3>Hora en que la batería llegó a carga completa' + (' <span class="h3s">hora mediana de los días del periodo en que llegó a 99 %</span>' if ndias > 3 else '') + '</h3>' + grafico_ll) if grafico_ll else ''}
  </div>
</section>'''
    def _rango_dias(ix):
        ix = sorted(ix); g = [[ix[0]]]
        for i_ in ix[1:]:
            (g[-1].append(i_) if i_ == g[-1][-1] + 1 else g.append([i_]))
        out = []
        for gr in g:
            a_, b_ = fecha_bog(dias[gr[0]][0]), fecha_bog(dias[gr[-1]][0])
            out.append(f"{a_.day} {MESES[a_.month-1]}" if len(gr) == 1 else (f"{a_.day} al {b_.day} {MESES[b_.month-1]}" if a_.month == b_.month else f"{a_.day} {MESES[a_.month-1]} al {b_.day} {MESES[b_.month-1]}"))
        return " y ".join(out)
    _sc = [(R["sys"]["casa"], [i_ for i_, (d0_, _) in enumerate(dias) if R["pv"].get(d0_) is None]) for R in RS]
    _sc = [(c_, ix_) for c_, ix_ in _sc if ix_]
    _nota_cierres = ("A los medidores que no entregaron el cierre diario de las 00:00 (" + "; ".join(f"{c_}: {_rango_dias(ix_)}" for c_, ix_ in _sc) + ") no se les calcula la generación de esos días y no se reemplaza por otro dato.") if _sc else "Todos los medidores entregaron el cierre diario de las 00:00 de cada día de la ventana."
    _nota_ventana = (f"La ventana de este reporte va del {hbd(W0)} al {hbd(W1)} (hora de Bogotá): cada día se cuenta de 00:00 a 24:00 y no hay horas sin cubrir." if W0 == dias[0][0] else "El lunes, la ventana va desde el viernes a las 07:00 hasta el lunes a las 07:00, para no dejar horas sin cubrir entre reportes.")
    lim_bat = (" Las casas que solo tienen baterías instaladas (" + ", ".join(R["sys"]["casa"] for R in RB) + ") se muestran en su propia tabla y no cuentan en generación, yield, cobertura ni exportación.") if RB else ""
    estado_cls ="warn" if en_curso else ("ok" if True else "")
    estado_txt = (f"{len(en_curso)} sistemas sin red al corte del reporte" if en_curso else ("Sin cortes de red en curso" if True else ""))
    js_mapa = ('<script>' + mapa_js + '</script>') if (mapa_js and mapa_blq) else ''
    gen = fecha_bog(int(time.time() * 1000))
    pagina = f'''<title>{esc(titulo)}</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Semi+Condensed:wght@500;600;700&family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&display=swap">
<style>
{css}
</style>
<div class="wrap">
<header>
  {LOGO}
  <div class="kick">{rot_kick} · {len(ciudades)} ciudades · {n_sys} sistemas</div>
  <h1>{rot_h1}</h1>
  <div class="status {estado_cls}"><i></i>{esc(estado_txt)}</div>
  <div class="meta"><span>{esc(h_ini)} a {esc(h_fin)} (UTC−5)</span><span>{horas:.0f} h de operación</span><span>Fuente: telemetría cruda de Metrum</span></div>
</header>

{sec_carga}

{bloque_medidores}

{sec_vis}

<section>
  <details><summary>Puntos más relevantes ({len(P)})</summary><div style="margin-top:10px"><ul class="pts">{li}</ul></div></details>
</section>

<section>
  <details><summary>Por ciudad</summary><div style="margin-top:10px">{sec_ciu}</div></details>
</section>

{sec_dia}

<section>
  <h2>Interrupciones y respaldo</h2>
  <div class="card" style="display:flex;flex-direction:column;gap:14px">
    <details><summary>Eventos de red</summary><div style="margin-top:10px">{sec_ev}</div></details>
    {('<details><summary>Por sistema</summary><div style="margin-top:10px">' + sec_sis + '</div></details>') if sec_sis else ''}
    {('<details><summary>' + tit_bat + '</summary><div style="margin-top:10px">' + sec_bat + '</div></details>') if sec_bat else ''}
    {sec_det}
    <p class="note">Corte = intervalo entre los eventos <code>po</code> y <code>pr</code> del medidor de red. {nota_min}«Tiempo que vio la casa» = suma de los huecos de tensión del medidor solar (lado respaldado) asociados al corte, incluidos los del cambio al caer y al volver la red. «Respaldo» = (tiempo sin red del medidor de red − tiempo sin tensión del medidor solar) ÷ tiempo sin red del medidor de red; se calcula en todos los cortes{pocos_seg}, y no baja de 0 %. Sin hueco, por criterio del equipo, el cliente no percibió el corte. En «Por sistema» se muestra completo el último corte registrado de cada casa, con su veredicto de respaldo; los anteriores (del más reciente al más antiguo) van solo con su % de respaldo y la hora de inicio, y la duración sale al pasar el cursor. El detalle de todos los cortes está en el desplegable.</p>
  </div>
</section>

<section>
  <details><summary>Rendimiento de los sistemas</summary><div style="margin-top:10px">
    {sec_pv}
    <p class="note" style="margin-top:10px">Generación = balance de medidores con los cierres diarios: demanda del medidor solar (<code>CenergyAI</code>) − importada + exportada del medidor de red. No se usa el contador del inversor. «Yield anual proyectado» es la generación real del día dividida entre la potencia instalada, por 365; en el portafolio Sunny y en cada ciudad, la suma de generación entre la suma de potencia. La potencia instalada es la potencia pico en DC (kWp) del archivo de sistemas, no la del inversor, y no se corrige el clima del día. «Frente al patrón del mes» es el yield anual proyectado del sistema dividido entre el yield patrón de su región, definido por el equipo ({YIELD_PATRON["CALI"]} kWh/kWp·año en Cali y {YIELD_PATRON["COSTA"]} kWh/kWp·año en la costa: Turbaco, Barranquilla y Cartagena), multiplicado por el factor del mes (irradiación media del mes ÷ la del año, por región; instrucción del usuario, 27-nov): {_txt_fac}. La alerta «baja vs patrón» aparece por debajo del {YIELD_ALERTA * 100:.0f} % del patrón y se completa con «bajo consumo» cuando el consumo del cliente en el día evaluado (demanda del medidor solar) fue menor al {CONSUMO_BAJO * 100:.0f} % del habitual de esa casa, medido como la mediana de sus días previos; en ese caso la baja generación puede deberse a que la casa consumió menos. Se añade «producción limitada» cuando la batería llegó a {BATERIA_LLENA_SOC} % antes de las {LLENO_ANTES_H}:00, y «producción limitada en la tarde» cuando llegó entre las {LLENO_ANTES_H}:00 y las {LLENO_TARDE_H}:00, porque entonces solo se limita parte de la tarde (se indica la hora): en sistemas sin exportación, con la batería llena el inversor limita la producción FV al consumo de la casa, así que el yield mide la energía solar consumida y no la que el sistema podría producir.</p>
  </div></details>
</section>

<section>
  <details><summary>Exportación de energía activa</summary><div style="margin-top:10px">
    {sec_ex}
    <p class="note" style="margin-top:10px">Exportada e importada, del medidor de red (<code>energyAE</code> y <code>energyAI</code>). Consumo del cliente = demanda del día calendario en el medidor solar; cobertura solar = generación / consumo del cliente. La generación es el balance de medidores, así que incluye pérdidas y la energía que pasa por la batería. Cada encabezado indica el periodo de su dato: las columnas por día suman la ventana completa (exportada, importada y consumo del lado respaldado, que se miden entre la hora de inicio y la de corte del reporte), mientras que consumo del cliente, generación y cobertura son de días completos, de 00:00 a 24:00, porque dependen de los cierres diarios de los medidores.</p>
  </div></details>
</section>

<section>
  <details><summary>Comunicación y equipos</summary><div style="margin-top:10px">{sec_com}</div></details>
</section>

<section>
  <h2>Límites del análisis</h2>
  <div class="limits">
    <p>Los medidores de red sin tensión envían sus eventos guardados solo cuando vuelve la red. Un corte en curso se detecta con el inversor (entrada de red por debajo de 5 V) y su hora de inicio es aproximada (≈) hasta que vuelva la red. También lleva ≈ el corte cuyo evento de caída no llegó (solo el de regreso de la red): su inicio se estima con la última tensión vista en el medidor de red o en el inversor.</p>
    <p>Los relojes de los medidores difieren hasta unos 40 s entre sí. Cada hueco cuenta en un solo corte: el que empieza hasta 75 s de su inicio, si no el que lo contiene, si no el último que terminó hasta 10 min antes.</p>
    <p>Los inversores se muestrean cada minuto o cada 15 min, según el sistema. El SOC de inicio y fin de cada corte es el de la muestra más cercana y la reserva se toma como {RESERVA:.0f} % para todos.</p>
    <p>{_nota_ventana}</p>
    <p>Carga de la batería desde la red: un minuto cuenta cuando la batería se carga con {CARGA_RED_W} W o más y la casa importa de la red {CARGA_RED_W} W o más por encima de lo que consume (potencia de importación del medidor de red menos la del medidor solar, que mide el consumo del lado respaldado). La energía de la red es la menor de las dos potencias, minuto a minuto. Los tramos separados por hasta {CARGA_RED_HUECO} min son un solo episodio, y solo entra al reporte el que dura {CARGA_RED_MIN} min o más, toma {dec(CARGA_RED_KWH, 1)} kWh o más de la red y saca de ella al menos la mitad de lo que carga la batería. El signo de la potencia de la batería cambia según la marca del inversor (en Deye la carga es negativa; en Livoltek y Huawei, positiva) y se toma del propio dato de cada casa. No se distingue si la carga fue programada, de protección por SOC bajo o por otra causa.</p>
    <p>Cada sistema es una casa (medidor de red, medidor solar, inversor y gateway). Si una casa tiene dos inversores se usa el que reportó más recientemente.</p>
    <p>{_nota_cierres} La generación de todos los sistemas se calcula con el balance de medidores.{lim_bat}</p>
  </div>
</section>
<footer>Cálculo propio sobre telemetría cruda de Metrum. Datos consultados en {time.time() - t_cons:.0f} s.</footer>
<script>{TOUCH_JS}</script>{js_mapa}
</div>
'''
    if getattr(args, "solo_interrupciones", False):
        # reporte exclusivo de interrupciones: desde las 00:00 del día hasta la hora de corte; solo lo relacionado con los cortes de red
        titulo = f"Interrupciones hoy {fin.day} {MESES[fin.month-1]}"
        P_int = [p for p in P if p[1] in ("En curso", "Inversor aislado", "Interrupciones", "Respaldo", "Baterías")]
        li_int = "".join(f'<li>{_pill(PILL[n], t)}<span>{esc(x)}</span></li>' for n, t, x in P_int)
        ult = {id(R): max(R["cortes"], key=lambda c: c["a"]) for R in con_cortes}
        n_ret = sum(1 for R in con_cortes if ult[id(R)].get("veredicto") == "Retardo de transferencia")
        n_caida = sum(1 for R in con_cortes if ult[id(R)].get("veredicto") == "Caída durante el respaldo")
        n_sin = sum(1 for R in con_cortes if ult[id(R)].get("veredicto") == "Sin respaldo")
        n_mal = n_ret + n_caida + n_sin
        k_mal = f'<div class="kpi {"k-warn" if n_mal else "k-ok"}"><div class="v">{n_mal} <small>de {len(con_cortes)}</small></div><div class="l">sistemas con falla de respaldo en su último corte: {n_ret} con retardo de transferencia, {n_caida} con caída durante el respaldo y {n_sin} sin respaldo.</div></div>' if con_cortes else ""
        _mx = max(((R, c) for R in con_cortes for c in R["cortes"] if c.get("perc")), key=lambda x: x[1]["perc"], default=None)
        k_mx = f'<div class="kpi"><div class="v">{fmt(_mx[1]["perc"])}</div><div class="l">fue el mayor tiempo sin tensión que vio una casa en un corte ({esc(_mx[0]["sys"]["casa"])}, corte de las {hb(_mx[1]["a"])}).</div></div>' if _mx else ""
        vis_int = f'''<section>
  <h2>Vista rápida</h2>
  <div class="card" style="display:flex;flex-direction:column;gap:18px">
    {('<h3>Semáforo del respaldo (último corte de cada casa)</h3><div class="sema">' + tarjetas + '</div>') if _cs else ''}
    <h3>{"Por conjunto" if ZONA_REP else "Por ciudad"}</h3>
    <div class="sema">{tarj_c_int}</div>
    {mapa_blq}
    {('<h3>Eventos de red del día</h3>' + grafico_ev) if grafico_ev else ''}
    {('<h3>Cortes de red de hoy, por casa</h3>' + linea_t + leyenda_t + '<p class="note">Cada barra es un corte: su largo es el tiempo total sin red, en verde lo que la casa estuvo respaldada y en rojo los tramos en que el cliente vio la interrupción (huecos de tensión del medidor solar). Pasa el cursor para ver la duración, el tiempo que vio la casa, su % de respaldo y el veredicto. Los cortes y huecos de segundos se dibujan con un ancho mínimo para que se vean.' + (' En gris, los cortes abiertos de inversores que dejaron de reportar y no dejaron huecos en el medidor solar: no se sabe si la casa estuvo respaldada.' if any(c_.get("sin_dato") for R_ in _cs for c_ in R_["cortes"]) else '') + '</p>') if _cs else ''}
    {('<h3>Respaldo de cada casa en los eventos de red</h3>' + grafico_hm) if grafico_hm else ''}
    {('<h3>Cuánto vio la casa en cada corte</h3>' + grafico_h) if _cs else ''}
    {('<h3>Batería durante el corte más largo de cada casa</h3>' + grafico_soc) if _cs else ''}
    <h3>Baterías por debajo de 50 % al corte del reporte, {hbd(W1)} ({n_res} en reserva)</h3>
    {bloque_soc}
  </div>
</section>''' if VISUAL else ""
        # ---- estado actual de los sistemas de las ciudades afectadas y respuesta del respaldo en cada evento
        _sev = {"Sin respaldo": 4, "Caída durante el respaldo": 3, "Retardo de transferencia": 2, VEREDICTO_SIN_DATO: 1.5, "Respaldo total con transferencia": 1, "Respaldo total": 0}
        _corto = {"Sin respaldo": "Sin respaldo", "Caída durante el respaldo": "Caída durante", "Retardo de transferencia": "Retardo", "Respaldo total con transferencia": "Con transferencia", "Respaldo total": "Respaldo total", VEREDICTO_SIN_DATO: "Sin dato"}
        _niv_v = {"Caída durante el respaldo": "crit", "Sin respaldo": "crit", "Retardo de transferencia": "warn", "Respaldo total con transferencia": "okp", "Respaldo total": "okp"}
        _modo = {"normal": ("okp", "operando"), "throttled": ("okp", "operando"), "standby": ("warn", "en espera"), "activating": ("warn", "activando"), "fault": ("crit", "falla"), "alarm": ("crit", "alarma"), "shutting_down": ("warn", "apagándose")}
        ciu_af = [c for c in ciudades if any(R["sys"]["ciudad"] == c and (R["cortes"] or R["en_curso"]) for R in RS)]
        txt_ciu = ", ".join(_nc(c) for c in ciu_af)
        # agrupados por zona (conjunto residencial): primero la zona con más sistemas de cada ciudad
        def _zona_nombre(z):
            n_ = (z or "").strip().title()
            for a_, b_ in ((" De ", " de "), (" La ", " la "), (" Del ", " del "), (" By ", " by "), ("Porton", "Portón")):
                n_ = n_.replace(a_, b_)
            return n_ or "Sin zona"
        grupos_est = {}
        for R in RS:
            if R["sys"]["ciudad"] in ciu_af:
                grupos_est.setdefault((R["sys"]["ciudad"], R["sys"]["zona"] or ""), []).append(R)
        lista_est = []
        for gk in sorted(grupos_est, key=lambda k: (ordenar_ciudad(k[0]), -len(grupos_est[k]), k[1])):
            miembros = sorted(grupos_est[gk], key=lambda R: num_casa(R["sys"]["casa"]))
            n_sr = sum(1 for R in miembros if R["en_curso"])
            n_fa = sum(1 for R in miembros if R["cortes"] and max(R["cortes"], key=lambda c: c["a"]).get("veredicto") in ("Sin respaldo", "Caída durante el respaldo", "Retardo de transferencia"))
            partes = [_pl(len(miembros), "sistema", "sistemas"), (f"{n_sr} sin red" if n_sr else "todos con red")]
            if n_fa:
                partes.append(f"{n_fa} con falla de respaldo en su último corte")
            nom_z = (_nc(gk[0]) + " · " if len(ciu_af) > 1 else "") + _zona_nombre(gk[1])
            lista_est.append(f'<tr class="ciudad"><td colspan="5">{esc(nom_z)} <span style="font-weight:400;color:var(--ink2);font-size:12.5px">· {esc(" · ".join(partes))}</span></td></tr>')
            lista_est.extend(miembros)
        filas_est = []
        for R in lista_est:
            if isinstance(R, str):
                filas_est.append(R)
                continue
            s = R["sys"]
            if R["en_curso"]:
                red_c = _pill("crit", "sin red")
            elif R["aislado"]:
                red_c = _pill("warn", "inversor aislado")
            elif not R["live"]:
                red_c = _pill("off", "sin datos recientes")
            else:
                red_c = _pill("okp", "con red")
            soc = R["soc_ult"]
            soc_c = (_pill("crit" if soc[1] <= RESERVA else ("warn" if soc[1] <= 50 else "okp"), f"{soc[1]:.0f} %") + f"<small>{hb(soc[0])}</small>") if soc else "—"
            ru = R.get("run_ult")
            if ru:
                nv_m, tx_m = _modo.get(ru[1], ("off", str(ru[1])))
                modo_c = _pill(nv_m, tx_m) + f"<small>{esc(ru[1])} · {hb(ru[0])}</small>"
            else:
                modo_c = "—"
            if R["cortes"]:
                u_ = max(R["cortes"], key=lambda c: c["a"])
                vr_ = u_.get("veredicto") or ""
                vio_ = "sin dato" if u_.get("sin_dato") else ("sin hueco" if not u_.get("perc") else "vio " + fmt(u_["perc"]))
                resp_c = _pill(_niv_v.get(vr_, "off"), _corto.get(vr_, vr_)) + f"<small>{hb(u_['a'])} · {vio_}</small>"
            else:
                resp_c = _pill("off", "sin corte hoy")
            filas_est.append(f'<tr class="{"r0" if R["en_curso"] else ""}"><td><b>{esc(s["casa"])}</b><small>{esc(s["marca"].title())} {esc(s["modelo"])} · serie {esc(R["inv_name"] or "—")}</small></td><td>{red_c}</td><td class="n">{soc_c}</td><td>{modo_c}</td><td>{resp_c}</td></tr>')
        est_head = '<th>Sistema</th><th>Red ahora</th><th class="n">Batería<br>(SOC · hora)</th><th>Inversor<br>(modo · hora)</th><th>Último corte de hoy</th>'
        n_est_bien = sum(1 for R in RS if R["sys"]["ciudad"] in ciu_af and not R["en_curso"] and not R["aislado"] and R["live"] and (not R["soc_ult"] or R["soc_ult"][1] > 50) and (not R.get("run_ult") or R["run_ult"][1] in ("normal", "throttled")))
        n_est_tot = sum(1 for R in RS if R["sys"]["ciudad"] in ciu_af)
        sec_estado = (f'<section><h2>Estado actual de los sistemas · {esc(txt_ciu)}</h2><div class="card">'
                      f'<p class="note" style="margin:0 0 10px">{n_est_bien} de {n_est_tot} sistemas están normales (con red, batería sobre 50 % y el inversor operando); '
                      f'{len(en_curso)} sin red. Cada dato del inversor lleva su hora.</p>' + tabla(est_head, filas_est, 760) + '</div></section>') if ciu_af else ""
        sec_resp = ""
        for e in EV:
            if e["n"] < 3:
                continue
            por_R = {}
            for R_, c_ in e["m"]:
                por_R.setdefault(id(R_), (R_, []))[1].append(c_)
            cnt_c = collections.Counter(len(v[1]) for v in por_R.values())
            n_c = max(1, min(4, max(cnt_c.items(), key=lambda kv: (kv[1], kv[0]))[0]))      # columnas = nº de cortes más frecuente por sistema; los cortes extra se indican en la última columna
            filas_r = sorted(por_R.values(), key=lambda x: (-max(_sev.get(c_.get("veredicto"), 0) for c_ in x[1]), -sum(c_["perc"] for c_ in x[1]), num_casa(x[0]["sys"]["casa"])))
            rows_r = []
            for R_, cs_ in filas_r:
                cs_ = sorted(cs_, key=lambda c: c["a"])
                s_ = R_["sys"]
                celdas = ""
                for i in range(n_c):
                    if i < len(cs_):
                        c_ = cs_[i]; vr_ = c_.get("veredicto") or ""
                        vio_ = "sin dato" if c_.get("sin_dato") else ("sin hueco" if not c_["perc"] else "vio " + fmt(c_["perc"]))
                        celdas += f'<td>{_pill(_niv_v.get(vr_, "off"), _corto.get(vr_, vr_))}<small>{hb(c_["a"], True)} · sin red {fmt(c_["dur"] or 0)}</small><small>{vio_}</small></td>'
                    else:
                        celdas += "<td>—</td>"
                mas = f"<small>+{len(cs_) - n_c} cortes más (ver detalle)</small>" if len(cs_) > n_c else ""
                s0 = cs_[0].get("soc0"); s1 = cs_[-1].get("soc1"); sm = [c_.get("socmin") for c_ in cs_ if c_.get("socmin") is not None]
                soc_e = ("—" if s0 is None else f"{s0:.0f}") + " → " + ("—" if s1 is None else f"{s1:.0f}") + " %"
                rows_r.append(f'<tr><td><b>{esc(s_["casa"])}</b><small>{esc(s_["marca"].title())} {esc(s_["modelo"])} · serie {esc(R_["inv_name"] or "—")}</small></td>{celdas}<td class="n">{soc_e}{mas}</td></tr>')
            # resumen por marca
            marcas = {}
            for R_, cs_ in por_R.values():
                m_ = marcas.setdefault((R_["sys"]["marca"] or "SIN MARCA").title(), dict(sis=set(), n=0, v=collections.Counter(), vio=[]))
                m_["sis"].add(id(R_))
                for c_ in cs_:
                    m_["n"] += 1; m_["v"][c_.get("veredicto")] += 1
                    if not c_.get("sin_dato"):
                        m_["vio"].append(c_["perc"])
            rows_m = []
            for mk, m_ in sorted(marcas.items(), key=lambda kv: -len(kv[1]["sis"])):
                v_ = m_["v"]
                rows_m.append(f'<tr><td><b>{esc(mk)}</b></td><td class="n">{len(m_["sis"])}</td><td class="n">{m_["n"]}</td><td class="n">{v_["Respaldo total"]}</td><td class="n">{v_["Respaldo total con transferencia"]}</td><td class="n">{v_["Retardo de transferencia"]}</td><td class="n">{v_["Caída durante el respaldo"]}</td><td class="n">{v_["Sin respaldo"]}</td><td class="n">{v_[VEREDICTO_SIN_DATO] or "—"}</td><td class="n">{fmt(st.median(m_["vio"])) if m_["vio"] else "—"}</td></tr>')
            m_head = '<th>Marca</th><th class="n">Sistemas</th><th class="n">Cortes</th><th class="n">Respaldo<br>total</th><th class="n">Con<br>transferencia</th><th class="n">Retardo</th><th class="n">Caída<br>durante</th><th class="n">Sin<br>respaldo</th><th class="n">Sin<br>dato</th><th class="n">Tiempo que vio<br>la casa (mediana)</th>'
            r_head = '<th>Sistema</th>' + "".join(f'<th>Corte {i + 1}<br>veredicto · inicio · sin red · tiempo que vio la casa</th>' for i in range(n_c)) + '<th class="n">SOC<br>antes → después</th>'
            fin_e = "en curso" if e["fin"] is None else hb(e["fin"])
            # sistemas cuyos cortes duraron mucho menos que el evento: otra alimentación (microcortes propios); se muestran pero no representan al conjunto
            propios = [R_["sys"]["casa"] for R_, cs_ in por_R.values() if e["dur"] and e["dur"] >= 30 and max((c_["dur"] or 0) for c_ in cs_) < 0.4 * e["dur"]]
            nota_propios = (f' {", ".join(sorted(propios, key=num_casa))} tuvieron cortes de pocos segundos, mucho más cortos que el evento: es otra alimentación con microcortes propios y no representa al conjunto de su ciudad.' if propios else "")
            sec_resp += (f'<section><h2>Cómo respondió el respaldo · {esc(_nc(e["ciudad"]))} {hb(e["ini"])}–{fin_e}</h2><div class="card" style="display:flex;flex-direction:column;gap:12px">'
                         f'<p class="note" style="margin:0">{e["n"]} de {n_por_ciudad.get(e["ciudad"], 0)} sistemas afectados, {e["cortes"]} cortes. Cada columna es un corte de ese evento, en orden; el tiempo que vio la casa es el que estuvo sin tensión en el medidor solar (lado respaldado). Ordenado de peor a mejor respaldo.{esc(nota_propios)}</p>'
                         + tabla(m_head, rows_m, 640) + tabla(r_head, rows_r, 700 + 150 * n_c) + '</div></section>')
        # eventos de menos de 3 sistemas (cortes aislados): una sola tabla con una fila por sistema
        rows_a = []
        for e in EV:
            if e["n"] >= 3:
                continue
            for R_, c_ in sorted(e["m"], key=lambda x: x[1]["a"]):
                s_ = R_["sys"]; vr_ = c_.get("veredicto") or ""
                vio_ = "sin dato" if c_.get("sin_dato") else ("sin hueco" if not c_["perc"] else "vio " + fmt(c_["perc"]))
                fin_c = "en curso" if c_["b"] is None else hb(c_["b"], True)
                soc_a = ("—" if c_.get("soc0") is None else f'{c_["soc0"]:.0f}') + " → " + ("—" if c_.get("soc1") is None else f'{c_["soc1"]:.0f}') + " %"
                rows_a.append(f'<tr class="{"r0" if c_["b"] is None else ""}"><td><b>{esc(s_["casa"])}</b><small>{esc(_nc(s_["ciudad"]))} · {esc(s_["marca"].title())} {esc(s_["modelo"])} · serie {esc(R_["inv_name"] or "—")}</small></td>'
                              f'<td>{hb(c_["a"], True)}{"≈" if c_.get("estimado") else ""} → {fin_c}<small>sin red {fmt(c_["dur"] or 0)}</small></td>'
                              f'<td>{_pill(_niv_v.get(vr_, "off"), _corto.get(vr_, vr_))}<small>{vio_}{(" · " + _nota_abierto(c_)) if c_.get("abierto") else ""}</small></td><td class="n">{soc_a}</td></tr>')
        sec_aisl = ""
        if rows_a:
            a_head = '<th>Sistema</th><th>Corte<br>inicio → fin</th><th>Respaldo<br>veredicto · tiempo que vio la casa</th><th class="n">SOC<br>antes → después</th>'
            sec_aisl = ('<section><h2>Cortes aislados (un solo sistema)</h2><div class="card" style="display:flex;flex-direction:column;gap:12px">'
                        '<p class="note" style="margin:0">Cortes que afectaron a un solo sistema: no forman un evento de la ciudad (otra alimentación).</p>' + tabla(a_head, rows_a, 640) + '</div></section>')
        sec_resp += sec_aisl
        sub_ciu = f" · {txt_ciu}" if 0 < len(ciu_af) <= 2 else ""
        # rótulo superior y límites según la ventana (de 00:00 a la hora de corte, o un periodo pedido con --inicio) y el alcance (todo el portafolio o un conjunto con --zona)
        if ZONA_REP:
            kick_int = f"{ZONA_REP} · {_pl(n_sys, 'sistema', 'sistemas')}" + ("" if args.inicio else f" · hoy, hasta las {fin.strftime('%H:%M')}")
        else:
            kick_int = f"Hoy, hasta las {fin.strftime('%H:%M')} · {len(ciudades)} ciudades · {n_sys} sistemas"
        if args.inicio:
            lim_ventana = f"El reporte cubre de {h_ini} a {h_fin}; no incluye cortes anteriores. Un corte que empezó antes de las {ini.strftime('%H:%M')} se cuenta solo desde esa hora."
        else:
            lim_ventana = "El reporte cubre desde las 00:00 de hoy hasta la hora de corte; no incluye cortes anteriores. Un corte que empezó antes de las 00:00 se cuenta solo desde esa hora."
        lim_zona = (f"<p>Solo se analizan los sistemas del conjunto {esc(ZONA_REP)}: el resto del portafolio no entra en ninguna cifra, evento ni mapa de este reporte.</p>" if ZONA_REP else "")
        pagina = f'''<title>{esc(titulo + sub_ciu)}</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Semi+Condensed:wght@500;600;700&family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&display=swap">
<style>
{css}
</style>
<div class="wrap">
<header>
  {LOGO}
  <div class="kick">{kick_int}</div>
  <h1>Interrupciones de hoy{esc(sub_ciu)}</h1>
  <div class="status {estado_cls}"><i></i>{esc(estado_txt)}</div>
  <div class="meta"><span>{esc(h_ini)} a {esc(h_fin)} (UTC−5)</span><span>Fuente: telemetría cruda de Metrum</span><span>Generado {gen.strftime('%H:%M')}</span></div>
</header>

<div class="kpis">
  {k_sis}
  {k_res}
  {k_mal}
  {k_mx}
</div>

{sec_estado}

{sec_resp}

{vis_int}

<section>
  <details><summary>Puntos más relevantes ({len(P_int)})</summary><div style="margin-top:10px"><ul class="pts">{li_int}</ul></div></details>
</section>

<section>
  <h2>Interrupciones y respaldo</h2>
  <div class="card" style="display:flex;flex-direction:column;gap:14px">
    <details><summary>Eventos de red</summary><div style="margin-top:10px">{sec_ev}</div></details>
    {('<details><summary>Por sistema</summary><div style="margin-top:10px">' + sec_sis + '</div></details>') if sec_sis else ''}
    {('<details><summary>' + tit_bat + '</summary><div style="margin-top:10px">' + sec_bat + '</div></details>') if sec_bat else ''}
    {sec_det}
    <p class="note">Corte = intervalo entre los eventos <code>po</code> y <code>pr</code> del medidor de red. {nota_min}«Tiempo que vio la casa» = suma de los huecos de tensión del medidor solar (lado respaldado) asociados al corte, incluidos los del cambio al caer y al volver la red. «Respaldo» = (tiempo sin red del medidor de red − tiempo sin tensión del medidor solar) ÷ tiempo sin red del medidor de red; se calcula en todos los cortes{pocos_seg}, y no baja de 0 %. Sin hueco, por criterio del equipo, el cliente no percibió el corte. En «Por sistema» se muestra completo el último corte registrado de cada casa, con su veredicto de respaldo; los anteriores (del más reciente al más antiguo) van solo con su % de respaldo y la hora de inicio, y la duración sale al pasar el cursor. El detalle de todos los cortes está en el desplegable.</p>
  </div>
</section>

<section>
  <h2>Límites del análisis</h2>
  <div class="limits">
    <p>{lim_ventana}</p>{lim_zona}
    <p>Los medidores de red sin tensión envían sus eventos guardados solo cuando vuelve la red. Un corte en curso se detecta con el inversor (entrada de red por debajo de 5 V) y su hora de inicio es aproximada (≈) hasta que vuelva la red. También lleva ≈ el corte cuyo evento de caída no llegó (solo el de regreso de la red): su inicio se estima con la última tensión vista en el medidor de red o en el inversor.</p>
    <p>Los relojes de los medidores difieren hasta unos 40 s entre sí. Cada hueco cuenta en un solo corte: el que empieza hasta 75 s de su inicio, si no el que lo contiene, si no el último que terminó hasta 10 min antes.</p>
    <p>Los inversores se muestrean cada minuto o cada 15 min, según el sistema. El SOC de inicio y fin de cada corte es el de la muestra más cercana y la reserva se toma como {RESERVA:.0f} % para todos.</p>
    <p>Cada sistema es una casa (medidor de red, medidor solar, inversor y gateway). Si una casa tiene dos inversores se usa el que reportó más recientemente.{lim_bat}</p>
  </div>
</section>
<footer>Cálculo propio sobre telemetría cruda de Metrum. Datos consultados en {time.time() - t_cons:.0f} s.</footer>
<script>{TOUCH_JS}</script>{js_mapa}
</div>
'''
    with open(args.salida, "w", encoding="utf8") as f:
        f.write(pagina)
    resumen = dict(titulo=titulo, ventana=[h_ini, h_fin], es_lunes=es_lunes, sistemas=n_sys, excluidos=[f"{c} · {k}: {m}" for c, k, m in EXCLUIDOS], eventos_descartados=[f"{c} · {k}: {tp} del {hbd(a)} ({m})" for c, k, tp, a, m in EVENTOS_DESCARTADOS], solo_baterias=[R["sys"]["casa"] for R in RB], con_cortes=len(con_cortes), cortes=total_cortes, eventos=len(EV), en_curso=[R["sys"]["casa"] for R in en_curso], en_curso_sin_reporte=[R["sys"]["casa"] for R in en_curso if R.get("sin_reporte")], cortes_sin_dato_respaldo=sum(1 for R in RS for c in R["cortes"] if c.get("sin_dato")),
                   pv_kwh=round(pv_total), meta_gen_kwh=round(pv_pat) if pv_pat else None, yield_anual=round(yield_flota) if yield_flota else None, cobertura_pct=round(cob_flota, 1) if cob_flota is not None else None, exp_kwh=round(exp_tot), imp_kwh=round(imp_tot), carga_red=[dict(casa=R["sys"]["casa"], ciudad=R["sys"]["ciudad"], inicio=fecha_bog(e["ini"]).strftime("%Y-%m-%d %H:%M"), fin=fecha_bog(e["fin"]).strftime("%Y-%m-%d %H:%M"), minutos=e["dur"], kwh_red=round(e["kwh"], 1), kwh_bateria=round(e["kwh_bat"], 1), potencia_media_w=round(e["p"]), soc_inicio=e["soc0"], soc_fin=e["soc1"], sigue_al_corte=e["ab_fin"], venia_de_antes=e["ab_ini"], observacion="; ".join(e["obs"]))
                              for R, e in sorted(carga, key=lambda x: (ordenar_ciudad(x[0]["sys"]["ciudad"]), num_casa(x[0]["sys"]["casa"]), x[1]["ini"]))],
                   carga_red_sin_evaluar=[R["sys"]["casa"] for R in carga_sin_evaluar],
                   puntos=[f"{t}: {x}" for n, t, x in P])
    with open(args.json, "w", encoding="utf8") as f:
        json.dump(resumen, f, ensure_ascii=False, indent=1)
    print(f"escrito {args.salida} ({len(pagina)} caracteres) y {args.json}")
