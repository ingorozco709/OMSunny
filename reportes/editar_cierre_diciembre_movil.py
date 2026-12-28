#!/usr/bin/env python3
"""Versión para celular del cierre operativo de diciembre 2026.

Toma el HTML interactivo de 24 láminas (lienzo fijo de 1920×1080) y lo reorganiza
en una sola página vertical que se lee en el teléfono:

  · cada lámina pasa a ser una sección apilada (título, gráficas, tablas, «Qué significa»);
  · el texto se reduce con `zoom` hasta un tamaño de lectura normal en pantalla de teléfono;
  · las gráficas conservan su tamaño nativo y se desplazan a los lados cuando no caben;
  · las tablas se desplazan a los lados con la primera columna fija;
  · los anexos B y C (3 láminas cada uno) se unen en una sola tabla continua;
  · las notas del orador de cada lámina quedan en un bloque «Detalle y notas» desplegable;
  · los interruptores (Con VTI / Sin VTI, 4 dic / 26 dic, etc.) son botones de radio con CSS
    (`:has`), así que funcionan aunque el visor no ejecute JavaScript (vista previa de iPhone,
    «Contenido web»); el ajuste de las gráficas al ancho también se calcula aquí, sin JavaScript;
  · con JavaScript se suman: ajuste fino al girar el teléfono, resaltado de la sección activa,
    animación automática del esquema del VTI, leyendas que filtran y globos de detalle al tocar.

Uso (desde reportes/):
    python3 -I editar_cierre_diciembre_movil.py \
        Cierre_operativo_diciembre_2026_interactivo.html \
        Cierre_operativo_diciembre_2026_movil.html

No lee Metrum ni datos aparte: todo sale del HTML interactivo ya generado, así que las cifras
son las mismas de la presentación.
"""
import re
import sys

ORIGEN = sys.argv[1] if len(sys.argv) > 1 else "Cierre_operativo_diciembre_2026_interactivo.html"
DESTINO = sys.argv[2] if len(sys.argv) > 2 else "Cierre_operativo_diciembre_2026_movil.html"

h = open(ORIGEN, encoding="utf8").read()

# ---------------------------------------------------------------- estilos originales
m_css = re.search(r"<style[^>]*>(.*?)</style>", h, re.S)
css_orig = m_css.group(1)
# Los interruptores dejan de depender de atributos que cambia JavaScript: se leen del botón de radio marcado.
css_orig = re.sub(r'\[data-(view|mode|step)="([^"]+)"\]', r':has(>input.rd-\1-\2:checked)', css_orig)
css_orig = css_orig.replace(".seg button", ".seg label")

# ---------------------------------------------------------------- láminas
cuerpo = h[h.index('<div class="frame" id="frame">') + len('<div class="frame" id="frame">'):]
trozos = re.split(r'(?=<div class="pant" data-sec=)', cuerpo)[1:]
pants = []
for t in trozos:
    m = re.match(r'<div class="pant" data-sec="([^"]*)">(<section.*?</section>)<aside hidden>(.*?)</aside></div>', t, re.S)
    if not m:
        raise SystemExit("No se pudo leer una lámina del HTML de origen")
    pants.append({"sec": m.group(1), "html": m.group(2), "nota": m.group(3)})
assert len(pants) == 24, len(pants)


def filas(p):
    """Filas de datos (con estilo --i) de la tabla de un anexo."""
    return re.findall(r'<tr style="--i:\d+">.*?</tr>', p["html"], re.S)


# Anexos B (láminas 19-21) y C (22-24): una sola tabla continua
for a, resto in ((18, (19, 20)), (21, (22, 23))):
    extra = "".join("".join(filas(pants[k])) for k in resto)
    base = pants[a]["html"]
    base = base.replace("</table>", extra + "</table>", 1)
    base = re.sub(r"(<h1[^>]*>.*?) \(\d de \d\)", r"\1", base, count=1, flags=re.S)
    pants[a]["html"] = base
quitar = {19, 20, 22, 23}
pants = [p for i, p in enumerate(pants) if i not in quitar]


TOGGLES = {}   # id del contenedor -> {clave: [valores]}
AV = 690       # ancho útil (px de diseño) de una sección en vertical: 750 - 2 × 30 de margen


def toggles(s):
    """Botones de vista → etiquetas + botones de radio ocultos (funcionan sin JavaScript)."""
    def reg(c, k, v):
        vals = TOGGLES.setdefault(c, {}).setdefault(k, [])
        if v not in vals:
            vals.append(v)

    def boton(m):
        c, k, v, txt = m.group(1), m.group(2), m.group(3), m.group(4)
        reg(c, k, v)
        return f'<label for="{c}-{k}-{v}" class="lb lb-{k}-{v}">{txt}</label>'

    def paso(m):
        clase, c, k, v, txt = m.groups()
        reg(c, k, v)
        return f'<label for="{c}-{k}-{v}" class="stb {clase}">{txt}</label>'

    s = re.sub(r'<button type="button" class="[^"]*" data-set="#(\w+)\|(\w+)\|(\w+)">(.*?)</button>', boton, s, flags=re.S)
    s = re.sub(r'<div class="stb (st\d)" data-set="#(\w+)\|(\w+)\|(\w+)">(.*?)</div>', paso, s, flags=re.S)
    for cid, claves in TOGGLES.items():
        m = re.search(rf'<div class="wr" id="{cid}"([^>]*)>', s)
        if not m:
            continue
        radios = ""
        for k, vals in claves.items():
            ini = re.search(rf'data-{k}="([^"]*)"', m.group(1)).group(1)
            for v in vals:
                radios += (f'<input type="radio" class="rd rd-{k}-{v}" name="{cid}-{k}" id="{cid}-{k}-{v}" '
                           f'value="{v}"{" checked" if v == ini else ""} hidden>')
        s = s.replace(m.group(0), m.group(0) + radios, 1)
    return s


def graficas(s):
    """Ajusta cada gráfica al ancho del teléfono en vertical (lo mismo que hace el script al girar).

    Cabe a lo ancho si no hay que reducirla más de 40 %; si no, queda en tamaño natural con
    desplazamiento lateral. Al reducirla se agranda un poco el texto para que siga legible."""
    def graf(m):
        previo, w, h, resto, interior = m.group(1) or "", m.group(2), m.group(3), m.group(4), m.group(5)
        W, H = float(w), float(h)
        if W < 300:
            return m.group(0)
        pad = 50.0 if W > AV else 0.0
        Wp = W + pad
        if Wp < AV:
            t, ajusta = min(AV, Wp * 1.3), True
        elif Wp <= AV / 0.6 and W <= 1500:
            t, ajusta = AV, True
        else:
            t, ajusta = W, False
        if not ajusta:
            pad, Wp = 0.0, W
        k = t / Wp
        b = max(1.0, min(1.15, 0.86 / k))
        if b > 1.0:
            def texto(mt):
                tag, f = mt.group(0), float(mt.group(1))
                px = f * (1 + (b - 1) / 3 if f <= 21 else b)
                if 'style="' in tag:
                    return tag.replace('style="', f'style="font-size:{px:.1f}px;', 1)
                return tag[:-1] + f' style="font-size:{px:.1f}px">'
            interior = re.sub(r'<text\b[^>]*?font-size="([\d.]+)"[^>]*>', texto, interior)
        if not ajusta and previo:
            previo = previo.replace('<div class="rev', '<div class="rev msc', 1)
        return (f'{previo}<svg viewBox="0 0 {W + pad:g} {H:g}" width="{round(t)}" height="{round(H * t / Wp)}" '
                f'data-w="{w}" data-h="{h}" data-vb="0 0 {w} {h}"{resto}>{interior}</svg>')

    return re.sub(r'(<div class="rev[^"]*"[^>]*>\s*)?<svg viewBox="0 0 ([\d.]+) ([\d.]+)" width="\2" height="\3"([^>]*)>(.*?)</svg>',
                  graf, s, flags=re.S)


def limpiar(p, i):
    s = p["html"]
    s = toggles(s)
    s = graficas(s)
    s = re.sub(r'(<div class="rev )("[^>]*>\s*<table class="t b an")', r'\1msc sc \2', s)   # tablas de los anexos
    s = re.sub(r'<span class="pg">.*?</span>', "", s, flags=re.S)       # numeración de lámina
    s = s.replace('class="content"', 'class="content" data-m="x"', 1)
    if i == 1:                                                           # resumen: tarjetas en cuadrícula
        s = s.replace('class="content" data-m="x"', 'class="content m-kpis"', 1)
    s = s.replace(' data-m="x"', "")
    return s


# ---------------------------------------------------------------- secciones y navegación
secciones = []
for i, p in enumerate(pants):
    if not secciones or secciones[-1][0] != p["sec"]:
        secciones.append([p["sec"], i])
nav = "".join(f'<a href="#l{i + 1}" data-sec="{s}">{s}</a>' for s, i in secciones)

arts = []
for i, p in enumerate(pants):
    nota = p["nota"].strip()
    det = (f'<details class="m-det"><summary>Detalle y notas de esta sección</summary>'
           f'<div class="m-detb">{nota}</div></details>') if nota else ""
    arts.append(f'<article class="pant" id="l{i + 1}" data-sec="{p["sec"]}" data-n="{i + 1}">'
                f'{limpiar(p, i)}{det}</article>')

# ---------------------------------------------------------------- estilos para el celular
CSS_MOVIL = r"""
/* ===================== VERSIÓN PARA CELULAR ===================== */
:root{--z:.52;--wi:750px}
html{height:auto;overflow-x:hidden;overflow-y:auto;background:#011F2D;scroll-padding-top:96px;-webkit-text-size-adjust:100%;text-size-adjust:100%}
body{height:auto;overflow:visible;background:#011F2D;cursor:auto!important;padding-bottom:34px}
#mh{position:-webkit-sticky;position:sticky;top:0;z-index:50;background:rgba(2,36,52,.95);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);border-bottom:1px solid rgba(157,249,255,.2);padding-top:env(safe-area-inset-top)}
#mh .mt{white-space:nowrap;display:flex;justify-content:space-between;align-items:baseline;gap:12px;padding:10px 14px 4px;font:600 12px/1 var(--ff);letter-spacing:.14em;text-transform:uppercase;color:var(--ante)}
#mh .mt span:last-child{color:var(--tx3);letter-spacing:.06em}
#mnav{display:flex;gap:6px;overflow-x:auto;padding:6px 12px 10px;scrollbar-width:none;-webkit-overflow-scrolling:touch}
#mnav::-webkit-scrollbar{display:none}
#mnav a{flex:none;font:600 14px/1 var(--ff);padding:9px 13px;border-radius:999px;color:var(--tx2);background:rgba(157,249,255,.09);text-decoration:none;border:1px solid rgba(157,249,255,.14);-webkit-tap-highlight-color:transparent}
#mnav a.on{background:var(--bess);border-color:var(--bess);color:#022E40}
#mprog{position:absolute;left:0;bottom:0;height:3px;width:0;background:linear-gradient(90deg,var(--solar),var(--com),var(--bess))}
.stage{position:static;overflow:visible;inset:auto}
.frame{position:static;width:calc(var(--wi) * var(--z));max-width:100%;height:auto;margin:0 auto;transform:none;display:block}
.pant{position:relative;left:auto;top:auto;width:var(--wi);height:auto;opacity:1;visibility:visible;transition:none;zoom:var(--z);margin-bottom:26px}
.slide{width:auto;height:auto;overflow:visible;padding:34px 30px 38px;font-size:30px;border-radius:30px;border:1.5px solid rgba(157,249,255,.16);
 background:linear-gradient(180deg,#0F3646 0%,#0D3243 40%,#022E40 100%)}
.slide::after{display:none}
.rev{opacity:1!important;transform:none!important;transition:none!important}
.pant:not(.vis) *{animation-play-state:paused!important}
.pant .by,.pant .bx,.pant .pp,.pant .fi,.pant .dr,.pant .wp,.pant .res svg,.pant .pb i,.pant .vw.fl{animation:none!important}
/* tipografía */
.kick{position:static;font-size:21px;margin-bottom:14px}
h1,.slide.t-l h1,.slide.t-xl h1{position:static;width:auto;font-size:39px;line-height:1.15;margin:0 0 26px;text-wrap:pretty}
.res{white-space:normal}
.content{position:static;width:auto;height:auto!important;display:flex;flex-direction:column;gap:26px}
.wr{display:flex;flex-direction:column;gap:22px}
.content>*,.wr>*{position:static!important;left:auto!important;top:auto!important;width:auto!important;height:auto!important;max-width:none}
.wr>.rev{flex-wrap:wrap;row-gap:14px}
.rev{max-width:100%;overflow-x:auto;overflow-y:visible;-webkit-overflow-scrolling:touch;scrollbar-width:thin;scrollbar-color:rgba(157,249,255,.35) transparent}
.rev>svg,.rev svg[data-w]{max-width:none;display:block}
table.t svg,.chip svg,.flp svg,.seg svg{display:inline-block}
.rev.card,.rev.kv{overflow:visible}
.band{position:static;display:flex;flex-direction:column;gap:16px;height:auto;margin-top:30px}
.band .c{padding:18px 22px 20px 32px}
.band .lab{font-size:20px;margin-bottom:8px}
.band .t{font-size:29px;line-height:1.3}
.foot{position:static;display:block;margin-top:26px;font-size:22px;line-height:1.4;color:var(--tx3)}
.foot .pg{display:none}
.note{font-size:24px}
.lab{font-size:22px}
/* tablas */
.rev:has(>table){overflow-x:auto}
table.t{width:auto;min-width:100%;font-size:27px}
table.t th{font-size:20px}
table.t.b{font-size:24px}table.t.b th{font-size:19px}table.t.b td{padding:7px 12px}
.rev.sc table.t th:first-child,.rev.sc table.t td:first-child{position:sticky;left:0;z-index:2;background:#0F3646;box-shadow:6px 0 8px -6px rgba(0,0,0,.55)}
table.t td.l,table.t th.l{white-space:nowrap}
/* interruptores y leyendas */
.seg{flex-wrap:wrap;flex:none;border-radius:30px;max-width:100%;justify-content:flex-start}
.seg label,.flp{font-size:26px;padding:20px 24px;white-space:nowrap;-webkit-tap-highlight-color:transparent;-webkit-user-select:none;user-select:none}
.stb{-webkit-tap-highlight-color:transparent;-webkit-user-select:none;user-select:none}
.rd{display:none}
.flp{font-size:24px;padding:14px 22px 14px 16px}
.chv,.vzt{flex-wrap:wrap}
.vzt{gap:14px 18px}
.wr>.rev>span{font-size:25px;line-height:1.3}
/* tarjetas del resumen */
.m-kpis{display:grid!important;grid-template-columns:1fr 1fr;gap:18px!important}
.m-kpis>*{margin:0}
.m-kpis>.rev:last-child{grid-column:1 / -1}
.m-kpis .card.kp{padding:18px 20px!important;min-width:0}
.m-kpis .num{font-size:68px!important}
.m-kpis .num span:first-child{font-size:inherit}
.kp:hover{transform:none;box-shadow:0 18px 50px var(--sombra)}
.card{border-width:2px}
/* portada */
.cover .tag{position:static;font-size:22px;margin-bottom:26px}
.cover h1{position:static;width:auto;font:900 82px/.98 var(--ff);margin:0 0 24px}
.cover .sub{position:static;width:auto;font-size:31px;margin-bottom:30px}
.cover .facts{position:static;display:grid;grid-template-columns:1fr 1fr;gap:26px 28px;margin-bottom:28px}
.cover .facts b{font-size:56px}
.cover .facts>div>span{font-size:21px}
.cover .escena{position:static;width:100%!important;height:auto!important;aspect-ratio:1;max-width:560px;margin:0 auto 16px}
.cover .fine{position:static;width:auto;font-size:22px;margin-top:12px}
.cover .hint{display:none}
svg{overflow:visible}
svg path:not([data-tip]),svg text:not([data-tip]),svg line:not([data-tip]){pointer-events:none}
@media (max-height:520px){#mh .mt{display:none}#mnav{padding-top:8px}}
/* aviso de desplazamiento lateral */
.m-hint{font:600 21px/1 var(--ff);letter-spacing:.05em;color:var(--ante);display:flex;justify-content:flex-end;align-items:center;gap:10px;margin:-10px 0 -14px;opacity:.9}
.m-hint[hidden]{display:none}
.m-hint svg{width:30px;height:18px;stroke:currentColor;fill:none;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
/* aviso de desplazamiento lateral sin JavaScript (con JavaScript lo reemplaza el aviso con flechas) */
.rev.msc::before{content:"Desliza a los lados para ver todo";display:block;position:-webkit-sticky;position:sticky;left:0;font:600 21px/1 var(--ff);letter-spacing:.05em;color:var(--ante);padding:0 0 14px;opacity:.9}
/* bloques de detalle */
.m-det{margin:18px 4px 0;border:1.5px solid rgba(157,249,255,.2);border-radius:22px;background:rgba(2,30,43,.55);font-size:25px;color:var(--tx2)}
.m-det summary{list-style:none;cursor:pointer;padding:18px 24px;font:600 22px/1.2 var(--ff);letter-spacing:.08em;text-transform:uppercase;color:var(--ante);display:flex;justify-content:space-between;gap:16px;-webkit-tap-highlight-color:transparent}
.m-det summary::-webkit-details-marker{display:none}
.m-det summary::after{content:"+";font-size:34px;line-height:.8;color:var(--bess)}
.m-det[open] summary::after{content:"−"}
.m-detb{padding:0 24px 22px;line-height:1.5}
.m-detb b{color:var(--tx)}
@media (hover:none){.hv:hover{filter:none}.seg label:hover,.flp:hover{background:transparent}table.t tr:hover td{background:transparent}}
#tip{max-width:min(340px,calc(100vw - 20px));font-size:15px}
@media print{.pant{zoom:.9}#mh{display:none}}
"""

ON_C = "background:var(--bess);color:#022E40;box-shadow:0 0 18px rgba(89,242,255,.45)"
ON_O = "background:var(--x);color:#2A1204;box-shadow:0 0 18px rgba(252,137,59,.45)"
css_on = "/* botón activo de cada interruptor (lee el botón de radio marcado) */\n"
for c, claves in TOGGLES.items():
    for k, vals in claves.items():
        if k == "step":                       # los pasos del VTI se marcan con las reglas originales
            continue
        for v in vals:
            color = ON_O if (c == "vd" and k == "mode" and v == "sin") else ON_C
            css_on += f"#{c}:has(>input.rd-{k}-{v}:checked) label.lb-{k}-{v}{{{color}}}\n"
# Escala por ancho de pantalla sin JavaScript (con JavaScript se calcula exacto)
css_z = "/* escala por ancho de pantalla, sin JavaScript */\n"
for w in range(320, 641, 4):
    css_z += f"@media (min-width:{w}px){{:root{{--z:{w / 750:.4f}}}}}\n"
for w in range(641, 981, 8):
    css_z += f"@media (min-width:{w}px){{:root{{--wi:1240px;--z:{w / 1240:.4f}}}}}\n"
css_z += "@media (min-width:980px){:root{--wi:1240px;--z:.7903}}\n"
CSS_MOVIL += css_on + css_z

# ---------------------------------------------------------------- script
JS = r"""
(function(){'use strict';
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
var root=document.documentElement,tipEl=$('#tip'),tipOn=null,mh=$('#mh');
function fit(){var vw=root.clientWidth||innerWidth,wi,z;
 if(vw<=640){wi=750;z=vw/750}else{wi=1240;z=Math.min(vw,980)/1240}
 root.style.setProperty('--wi',wi+'px');root.style.setProperty('--z',z.toFixed(4));root.style.setProperty('--hh',mh.offsetHeight+'px');graficas(wi)}
var FLECHAS='<svg viewBox="0 0 30 18" aria-hidden="true"><path d="M2 9h26M8 3 2 9l6 6M22 3l6 6-6 6"/></svg>';
function graficas(wi){var av=wi-60;
 $$('svg[width]').forEach(function(s){if(s.closest('table,.chip,.seg,.flp,.m-hint'))return;
  if(!s.dataset.w){s.dataset.w=s.getAttribute('width');s.dataset.h=s.getAttribute('height');s.dataset.vb=s.getAttribute('viewBox')||''}
  var W=+s.dataset.w,H=+s.dataset.h;if(!(W>=300))return;
  /* cabe a lo ancho si no hay que reducir más de 40 %; si no, tamaño natural con desplazamiento lateral */
  var pad=W>av?50:0,Wp=W+pad,t=Wp<av?Math.min(av,Wp*1.3):((Wp<=av/0.6&&W<=1500)?av:W),fit=!(Wp>av/0.6&&Wp>=av)&&W<=1500;
  if(!fit){pad=0;Wp=W}
  var k=t/Wp,b=Math.max(1,Math.min(1.15,0.86/k));
  var vb=(s.dataset.vb||'').split(/[\s,]+/);if(vb.length===4)s.setAttribute('viewBox',vb[0]+' '+vb[1]+' '+(+vb[2]+pad)+' '+vb[3]);
  s.setAttribute('width',Math.round(t));s.setAttribute('height',Math.round(H*t/Wp));
  /* al reducir la gráfica se agranda un poco el texto (el pequeño menos, para que no se pise) */
  $$('text',s).forEach(function(x){var f=x.dataset.fs||(x.dataset.fs=x.getAttribute('font-size')||'');if(f){var q=parseFloat(f);x.style.fontSize=(q*(q<=21?1+(b-1)/3:b)).toFixed(1)+'px'}})})}
function avisos(){$$('.rev').forEach(function(r){r.classList.remove('msc');var h=r.previousElementSibling,con=h&&h.classList.contains('m-hint');
  var sc=r.scrollWidth>r.clientWidth+8;r.classList.toggle('sc',sc);
  if(sc&&!con){h=document.createElement('div');h.className='m-hint';h.innerHTML='Desliza o gira el celular '+FLECHAS;r.parentNode.insertBefore(h,r);
   r.addEventListener('scroll',function(){var q=r.previousElementSibling;if(q&&q.classList.contains('m-hint')&&r.scrollLeft>24)q.hidden=true},{passive:true})}
  else if(con){h.hidden=!sc||r.scrollLeft>24}})}
fit();addEventListener('resize',function(){fit();avisos()});addEventListener('orientationchange',function(){setTimeout(fit,200)});
var pants=$$('.pant'),links=$$('#mnav a');
function irA(el,suave){var y=el.getBoundingClientRect().top+pageYOffset-mh.offsetHeight-10;scrollTo({top:Math.max(0,y),behavior:suave?'smooth':'auto'})}
links.forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();var el=$(a.getAttribute('href'));if(el){irA(el,true);try{history.replaceState(null,'',a.getAttribute('href'))}catch(x){}}})});
/* animaciones sólo en lo que se ve + marca de la sección activa */
function auto(p,on){$$('[data-auto]',p).forEach(function(el){clearInterval(el._t);if(!on||el.dataset.auto==='0')return;
 var rs=$$('input[name$="-step"]',el);if(!rs.length)return;var ms=+el.dataset.ms||2600;
 el._t=setInterval(function(){var i=0;rs.forEach(function(r,j){if(r.checked)i=j});rs[(i+1)%rs.length].checked=true},ms)})}
/* si la persona elige un paso, el esquema deja de avanzar solo */
document.addEventListener('change',function(e){var t=e.target;if(t&&t.name&&/-step$/.test(t.name)){var c=t.closest('[data-auto]');if(c){c.dataset.auto='0';clearInterval(c._t)}}});
if('IntersectionObserver' in window){
 var io=new IntersectionObserver(function(es){es.forEach(function(e){e.target.classList.toggle('vis',e.isIntersecting);auto(e.target,e.isIntersecting)})},{rootMargin:'120px 0px'});
 pants.forEach(function(p){io.observe(p)})}
else pants.forEach(function(p){p.classList.add('vis')});
var ultima='';
function espia(){var ref=mh.offsetHeight+innerHeight*0.3,act=pants[0];
 pants.forEach(function(p){if(p.getBoundingClientRect().top<=ref)act=p});
 var s=act.dataset.sec;if(s!==ultima){ultima=s;links.forEach(function(a){var on=a.dataset.sec===s;a.classList.toggle('on',on);if(on){var c=$('#mnav'),l=a.offsetLeft-12;c.scrollTo({left:l,behavior:'smooth'})}})}
 var tot=root.scrollHeight-innerHeight;$('#mprog').style.width=(tot>0?Math.min(100,pageYOffset/tot*100):0)+'%'}
var raf=0;addEventListener('scroll',function(){if(!raf)raf=requestAnimationFrame(function(){raf=0;espia()})},{passive:true});espia();
/* leyendas que filtran y globos de detalle (igual que la presentación); los interruptores no necesitan script */
document.addEventListener('click',function(e){
 var fl=e.target.closest&&e.target.closest('[data-flip]');if(fl){var b=fl.dataset.flip.split('|'),el2=$(b[0]);if(el2){el2.dataset[b[1]]=el2.dataset[b[1]]==='0'?'1':'0';fl.classList.toggle('off',el2.dataset[b[1]]==='0');fl.blur()}}
 var tt=e.target.closest&&e.target.closest('[data-tip]');
 if(tt){tipOn=tt;showTip(tt,e.clientX,e.clientY)}else{tipOn=null;tipEl.classList.remove('s')}});
function showTip(el,x,y){tipEl.innerHTML=el.getAttribute('data-tip');tipEl.classList.add('s');place(x,y)}
function place(x,y){var w=tipEl.offsetWidth,hh=tipEl.offsetHeight,X=x+14,Y=y+18;if(X+w>innerWidth-8)X=innerWidth-w-8;if(Y+hh>innerHeight-8)Y=y-hh-18;tipEl.style.left=Math.max(8,X)+'px';tipEl.style.top=Math.max(mh.offsetHeight+4,Y)+'px'}
addEventListener('scroll',function(){if(tipOn){tipOn=null;tipEl.classList.remove('s')}},{passive:true});
if(matchMedia('(hover:hover)').matches){
 document.addEventListener('mouseover',function(e){var t=e.target.closest&&e.target.closest('[data-tip]');if(t){if(t!==tipOn){tipOn=t;showTip(t,e.clientX,e.clientY)}}else if(tipOn){tipOn=null;tipEl.classList.remove('s')}});
 document.addEventListener('mousemove',function(e){if(tipOn)place(e.clientX,e.clientY)})}
avisos();setTimeout(avisos,400);
if(location.hash){var x=$(location.hash);if(x)setTimeout(function(){irA(x,false)},60)}
window.__movil={irA:irA,fit:fit};
})();
"""

cabecera = (
    '<!doctype html><html lang="es"><head><meta charset="utf-8">'
    '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
    '<meta name="theme-color" content="#022E40">'
    '<meta name="apple-mobile-web-app-capable" content="yes">'
    '<title>Cierre operativo diciembre 2026 · versión para celular</title>'
    f"<style>{css_orig}\n{CSS_MOVIL}</style></head><body>"
)
barra = (
    '<header id="mh"><div class="mt"><span>Sunny · Cierre diciembre 2026</span><span>1–27 dic.</span></div>'
    f'<nav id="mnav" aria-label="Secciones">{nav}</nav><i id="mprog"></i></header>'
)
salida = (
    cabecera + barra + '<div class="stage"><div class="frame" id="frame">' + "".join(arts)
    + '</div></div><div id="tip" role="tooltip"></div><script>' + JS + "</script></body></html>"
)
open(DESTINO, "w", encoding="utf8").write(salida)
print(f"{DESTINO}: {len(salida) / 1e6:.2f} MB, {len(pants)} secciones")
