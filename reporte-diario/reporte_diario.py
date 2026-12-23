#!/usr/bin/env python3
"""Reporte diario de operación del portafolio Sunny Metrum (lunes a viernes, 7:00 a. m. hora de Bogotá).

Uso:
  python3 reporte_diario.py                      # ventana automática que termina ahora
  python3 reporte_diario.py --fin 2026-10-05T07:00 [--inicio 2026-10-02T07:00]
  python3 reporte_diario.py --salida reporte.html --json resumen.json

Ventana: martes a viernes, las últimas 24 h. Lunes, desde el viernes a las 7:00 (fin de semana completo).
Variables de entorno: METRUM_API_URL, METRUM_USERNAME, METRUM_PASSWORD.
Solo lee datos de Metrum; no escribe nada en la plataforma.
"""
import os, sys, json, math, time, argparse, html, re, collections, unicodedata, statistics as st
import datetime as dt, concurrent.futures as cf, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
BOG = dt.timedelta(hours=5)           # Bogotá = UTC-5, sin horario de verano
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
RESERVA = 20.0                        # SOC a partir del cual se considera la batería en reserva (instrucción del usuario: 20 %); también define "batería cargada" (SOC > RESERVA)
GAP_RADIO = 75000                     # ms: un hueco de tensión se asocia al evento de red más cercano dentro de este radio
RED_PRESENTE_V = 90                   # V: desde esta tensión el medidor de red o el inversor ven la red (la misma de red_presente); sirve para estimar el inicio de un corte sin `po`
PV_MIN_KWH = 5.0                      # una casa cuyo inversor nunca pasa de este valor diario (energyPD) no tiene FV instalada: solo baterías de respaldo
PV_MIN_DIAS = 5                       # días con dato necesarios para decidir que una casa no tiene FV
EXCLUIDOS = []                        # (ciudad, casa, motivo) de lo que se dejó fuera del reporte; lo llena main()
EVENTOS_FUERA = []                    # (casa en minúsculas, desde ms, hasta ms, motivo): eventos que se descartan a pedido del usuario (p. ej. visitas técnicas); lo llena main()
EVENTOS_DESCARTADOS = []              # (ciudad, casa, tipo, inicio ms, motivo) de lo que se descartó; lo llena analizar()
YIELD_PATRON = {"CALI": 1188, "COSTA": 1323}      # kWh/kWp·año: yield patrón de comparación por región, definido por el usuario
CIUDADES_COSTA = {"TURBACO", "BARRANQUILLA", "CARTAGENA"}
ABREV_CIUDAD = {"CALI": "CLO", "TURBACO": "TBC", "BARRANQUILLA": "BAQ", "CARTAGENA": "CTG"}      # sufijo del nombre de una casa cuyo nombre en Metrum se repite en otra ciudad (p. ej. «Casa 63 BAQ»)
BATERIA_LLENA_SOC = 99                # % de SOC con el que se considera la batería llena
LLENO_TARDE_H = 16                    # hora local: batería llena entre LLENO_ANTES_H y esta hora = "producción limitada en la tarde"; después ya casi no hay sol que limitar
LLENO_ANTES_H = 12                   # hora local: batería llena antes de esta hora = "producción limitada" (con la batería llena la producción se limita al consumo)
CONSUMO_BAJO = 0.75                  # consumo del día por debajo de esta fracción del habitual de la casa (mediana de sus días previos) = "bajo consumo"
MIN_INTERRUPCION_S = 0               # s: solo entran al reporte los cortes de red de esta duración o más (un corte en curso siempre entra, aún no se sabe cuánto va a durar); por defecto 0 (todos los cortes), en el reporte diario (instrucción del usuario, 2-dic; del 26-nov al 2-dic fue 120 s) y en el de interrupciones (--solo-interrupciones); main() lo cambia solo con --min-interrupcion

# Factor mensual del yield patrón (instrucción del usuario, 27-nov: «no todos los meses es la misma generación»): irradiación horizontal media del mes ÷ la media del año, por región,
# ponderada por los días de cada mes (el promedio del año es 1 y la meta anual no cambia). Es el promedio de PVGIS-NSRDB (2005-2015) y NASA POWER (climatología) de cada ciudad;
# la costa pondera Turbaco, Barranquilla y Cartagena por su kWp. El patrón de un día de ese mes es el yield patrón anual × su factor. Son valores climatológicos aproximados:
# con 12 meses de datos propios se pueden reemplazar. Para volver a un patrón sin estacionalidad basta poner todos los factores en 1.
FACTOR_MES = {
    "CALI":  [0.9957, 1.0110, 0.9938, 1.0160, 0.9798, 0.9846, 1.0297, 1.0470, 1.0578, 1.0078, 0.9424, 0.9354],
    "COSTA": [1.0614, 1.1344, 1.1193, 1.0531, 0.9747, 0.9963, 1.0345, 0.9965, 0.9484, 0.8764, 0.8561, 0.9573],
}
MESES_LARGO = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]

def region_yield(ciudad):
    """Región del yield patrón de la ciudad: «CALI» o «COSTA»; None si la ciudad no está en ninguna."""
    c = (ciudad or "").strip().upper()
    return "CALI" if c == "CALI" else ("COSTA" if c in CIUDADES_COSTA else None)

def patron_yield(ciudad):
    """Yield patrón anual (kWh/kWp·año) de la región de la ciudad: Cali o costa; None si la ciudad no está en ninguna."""
    r = region_yield(ciudad)
    return YIELD_PATRON[r] if r else None

def factor_mes(ciudad, mes):
    """Factor mensual del yield patrón de la región de la ciudad en el mes (1 a 12); None si la ciudad no está en ninguna región."""
    r = region_yield(ciudad)
    return FACTOR_MES[r][mes - 1] if r else None

def patron_ventana(ciudad, meses):
    """Yield patrón (kWh/kWp·año) de la región de la ciudad ajustado a los días evaluados: el patrón anual × el factor del mes de cada día (`meses`: un número de mes por día),
    promediado cuando los días caen en dos meses. Sin meses devuelve el patrón anual; None si la ciudad no está en ninguna región."""
    p = patron_yield(ciudad)
    if p is None or not meses:
        return p
    return p * sum(factor_mes(ciudad, m) for m in meses) / len(meses)

# ------------------------------------------------------------------ Metrum
BASE = os.environ.get("METRUM_API_URL", "").rstrip("/")
_tok = {"t": None, "ts": 0}

def req(method, path, body=None, token=True, timeout=90):
    data = json.dumps(body).encode() if body is not None else None
    h = {"Content-Type": "application/json", "Accept": "application/json"}
    if token:
        h["Authorization"] = "Bearer " + get_token()
    r = urllib.request.Request(BASE + path, data=data, headers=h, method=method)
    for intento in range(3):
        try:
            with urllib.request.urlopen(r, timeout=timeout) as resp:
                raw = resp.read()
                return resp.status, (json.loads(raw) if raw else None)
        except urllib.error.HTTPError as e:
            raw = e.read()
            try:
                return e.code, json.loads(raw)
            except Exception:
                return e.code, raw[:200].decode("utf8", "ignore")
        except Exception:
            if intento == 2:
                return 0, None
            time.sleep(2 * (intento + 1))

def get_token():
    if _tok["t"] and time.time() - _tok["ts"] < 6000:
        return _tok["t"]
    c, d = req("POST", "/api/auth/login", {"username": os.environ["METRUM_USERNAME"], "password": os.environ["METRUM_PASSWORD"]}, token=False)
    assert c == 200, f"login Metrum falló ({c})"
    _tok["t"], _tok["ts"] = d["token"], time.time()
    return _tok["t"]

def listar_dispositivos():
    out, page = [], 0
    while True:
        c, d = req("GET", f"/api/user/devices?pageSize=100&page={page}")
        assert c == 200, f"no se pudo listar dispositivos ({c})"
        out += d["data"]
        if not d.get("hasNext"):
            return out
        page += 1

ATTR_KEYS = "city,zone,gateway,mettype,spcus,invbrand,invmodel,invcap,invtype,latDev,lonDev"

def coordenadas(a):
    """Latitud y longitud del gateway (atributos `latDev` y `lonDev` en Metrum; solo el gateway las trae). (None, None) si faltan o no son plausibles para Colombia."""
    try:
        la, lo = float(a.get("latDev")), float(a.get("lonDev"))
    except (TypeError, ValueError):
        return None, None
    return (la, lo) if (-5 < la < 14 and -82 < lo < -66) else (None, None)

def atributos(dv):
    c, a = req("GET", f"/api/plugins/telemetry/DEVICE/{dv['id']['id']}/values/attributes?keys={ATTR_KEYS}")
    r = {z["key"]: z["value"] for z in a} if c == 200 and isinstance(a, list) else {}
    return dv, r

def serie(dev_id, keys, t0, t1, limit=5000):
    """Telemetría cruda entre t0 y t1. Metrum entrega a lo sumo `limit` puntos por clave y, en orden ascendente, los más antiguos: con datos cada minuto un rango
    de varios días no cabe en una respuesta. Si alguna clave llega al límite se pide el resto de esa clave, desde su último punto, hasta cubrir el rango."""
    out, ult, ini, pend = {}, {}, int(t0), keys
    while pend:
        c, d = req("GET", f"/api/plugins/telemetry/DEVICE/{dev_id}/values/timeseries?keys={pend}&startTs={ini}&endTs={int(t1)}&limit={limit}&agg=NONE&orderBy=ASC", timeout=120)
        if not (c == 200 and isinstance(d, dict)):
            break
        llenas = {}
        for k, pts in d.items():
            out.setdefault(k, []).extend(p for p in pts if p["ts"] > ult.get(k, -1))
            if pts:
                ult[k] = max(ult.get(k, -1), max(p["ts"] for p in pts))
            if len(pts) >= limit:
                llenas[k] = ult[k]
        pend, ini = ",".join(llenas), (min(llenas.values()) + 1 if llenas else ini)
    return dev_id, out

# ------------------------------------------------------------------ utilidades
def hb(t, seg=False):
    return (dt.datetime.utcfromtimestamp(t / 1000) - BOG).strftime("%H:%M:%S" if seg else "%H:%M")

def fecha_bog(t):
    return (dt.datetime.utcfromtimestamp(t / 1000) - BOG)

def hbd(t):
    d = fecha_bog(t)
    return f"{d.day} {MESES[d.month-1]} {d.strftime('%H:%M')}"

def ts_bog(y, m, d, hh=0, mm=0):
    return int(((dt.datetime(y, m, d, hh, mm) + BOG) - dt.datetime(1970, 1, 1)).total_seconds() * 1000)

def fmt(s):
    s = int(round(s))
    if s <= 0:
        return "0 s"
    h, r = divmod(s, 3600); m, x = divmod(r, 60)
    if h:
        return f"{h} h {m:02d} min"
    if m:
        return f"{m} min {x:02d} s" if x else f"{m} min"
    return f"{x} s"

def dec(x, n=1):
    return (f"%.{n}f" % x).replace(".", ",")

def esc(x):
    return html.escape(str(x), quote=True)

def num(v):
    try:
        return float(v)
    except Exception:
        return None

def S(data, key):
    """Serie ordenada [(ts, valor)] con valores numéricos como float y textos tal cual."""
    out = []
    for p in sorted(data.get(key, []), key=lambda p: p["ts"]):
        f = num(p["value"])
        out.append((p["ts"], f if f is not None else p["value"]))
    return out

def pares(ev):
    out, o = [], None
    for t, v in ev:
        if v == "po" and o is None:
            o = t
        elif v == "pr" and o is not None:
            out.append([o, t]); o = None
        elif v == "pr" and o is None:
            out.append([None, t])
    if o is not None:
        out.append([o, None])
    return out

def inicio_sin_po(b, W0, *series):
    """Inicio estimado (ms) de un corte que terminó con un `pr` en b sin que llegara su `po`, y si viene de antes de la ventana.
    Cada serie es [(ts, tensión)] del medidor de red o de la entrada de red del inversor: el corte empezó justo después de la última muestra con red
    (≥ RED_PRESENTE_V) anterior a b, media muestra de un minuto más tarde. Si ninguna serie tuvo red antes de b en el historial consultado, el corte viene de antes y cuenta desde W0."""
    t_ok = max((t for L in series for t, v in L if t < b and isinstance(v, float) and v >= RED_PRESENTE_V), default=None)
    if t_ok is None:
        return W0, True
    a = min(t_ok + 30000, b)
    return (W0, True) if a < W0 else (a, False)

def antes(L, t, tol=1800000):
    c = [(k, v) for k, v in L if k <= t and t - k <= tol]
    return c[-1] if c else None

def despues(L, t, tol=1800000):
    c = [(k, v) for k, v in L if k >= t and k - t <= tol]
    return c[0] if c else None

def contador(L, t, tol=1800000):
    """Valor del contador acumulado en el instante t (muestra más cercana dentro de la tolerancia)."""
    c = [(abs(k - t), v) for k, v in L if abs(k - t) <= tol and isinstance(v, float)]
    return min(c)[1] if c else None

def delta(L, a, b):
    x, y = contador(L, a), contador(L, b)
    if x is None or y is None or y < x:
        return None
    return y - x

try:
    KWP = json.load(open(os.path.join(HERE, "potencia_instalada.json"), encoding="utf8"))
except (OSError, ValueError):
    KWP = {}

def kwp_de(s):
    """kWp (pico DC) de un sistema según el registro `potencia_instalada.json`, o None si la casa no está en el registro (casa nueva).
    El registro se busca por el nombre de la casa en Metrum (`casa_md`). Si el mismo nombre existe en otra ciudad (hoy «Casa 63», en Cali y en Barranquilla), la clave del registro lleva la ciudad,
    p. ej. "casa 63 (cali)" y "casa 63 (barranquilla)": en ese caso se busca primero «nombre (ciudad)» y, si el nombre tiene claves con ciudad, el nombre solo ya no vale para las demás ciudades
    (una casa nueva del mismo nombre en otra ciudad no hereda el kWp de la registrada ni se confunde con una casa en operación).
    Aunque el registro tenga el nombre solo (sin ciudad), si el mismo nombre existe en Metrum en más de una ciudad, esa clave vale solo para la primera ciudad (la que conserva el nombre en el
    reporte; ver `construir_sistemas`): la casa del mismo nombre en otra ciudad es una casa nueva y no entra al reporte hasta que el usuario lo pida (caso de la Casa 2 de Barranquilla, 1-dic)."""
    nombre = s.get("casa_md", s["casa"]).strip().lower()
    con_ciudad = f"{nombre} ({s['ciudad'].strip().lower()})"
    if con_ciudad in KWP:
        return KWP[con_ciudad]
    if any(k.startswith(nombre + " (") for k in KWP):
        return None
    if s.get("nombre_repetido") and not s.get("primera_ciudad"):
        return None
    return KWP.get(nombre)

HMC = {}   # cierres diarios de los medidores (CenergyAI, CenergyAE) por dispositivo
def bal_dia(s, d0, d1):
    """Balance de medidores del día: generación = demanda (CenergyAI del medidor solar) − importada + exportada (CenergyAI/AE del medidor de red). Devuelve (generación kWh, demanda kWh) o None."""
    for r in s["red"]:
        for q in s["solar"]:
            L = HMC.get(r["id"], {}); M = HMC.get(q["id"], {})
            dem = delta(M.get("CenergyAI", []), d0, d1); imp = delta(L.get("CenergyAI", []), d0, d1); exp_ = delta(L.get("CenergyAE", []), d0, d1)
            if dem is not None and imp is not None and exp_ is not None:
                return (dem - imp + exp_) / 1000, dem / 1000
    return None

# ------------------------------------------------------------------ ventana
def ventana(args):
    ahora = dt.datetime.utcnow() - BOG
    fin = dt.datetime.strptime(args.fin, "%Y-%m-%dT%H:%M") if args.fin else ahora.replace(second=0, microsecond=0)
    if args.inicio:
        ini = dt.datetime.strptime(args.inicio, "%Y-%m-%dT%H:%M")
    elif getattr(args, "solo_interrupciones", False):   # reporte de interrupciones: desde las 00:00 del día hasta la hora de corte
        ini = fin.replace(hour=0, minute=0)
    elif fin.weekday() == 0:            # lunes: desde el viernes a las 7:00
        v = fin - dt.timedelta(days=3)
        ini = v.replace(hour=7, minute=0)
    else:
        ini = fin - dt.timedelta(hours=24)
    f = lambda d: ts_bog(d.year, d.month, d.day, d.hour, d.minute)
    return f(ini), f(fin), ini, fin

# ------------------------------------------------------------------ sistemas
def construir_sistemas(devs, attrs):
    """Agrupa dispositivos por (ciudad, casa). Una casa = medidor de red + medidor solar + inversor(es) + gateway(s)."""
    pul = {}
    for dv in devs:
        if dv["type"] == "pulsar":
            a = attrs[dv["id"]["id"]]
            pul[dv["name"]] = a.get("spcus")
    SYS = {}
    for dv in devs:
        a = attrs[dv["id"]["id"]]
        gw = a.get("gateway") if dv["type"] != "pulsar" else dv["name"]
        casa = a.get("spcus") or pul.get(gw)
        ciudad = a.get("city") or "SIN CIUDAD"
        if not casa:
            continue
        s = SYS.setdefault((ciudad, casa), dict(ciudad=ciudad, zona=a.get("zone") or "", casa=casa, inv=[], red=[], solar=[], pul=[], marca="", modelo="", cap=None, lat=None, lon=None, zona_gw=None))
        s["zona"] = s["zona"] or a.get("zone") or ""
        rec = dict(id=dv["id"]["id"], name=dv["name"], attrs=a)
        if dv["type"] == "inverter":
            s["inv"].append(rec)
        elif dv["type"] == "meter":
            (s["red"] if a.get("mettype") == "red" else s["solar"]).append(rec)
        elif dv["type"] == "pulsar":
            s["pul"].append(rec)
            if s["lat"] is None:          # coordenadas de la casa: las del primer gateway que las tenga (se usan en el mapa y para la irradiancia por sitio)
                s["lat"], s["lon"] = coordenadas(a)
                s["zona_gw"] = a.get("zone") or None      # conjunto según el gateway (el de las coordenadas); en Metrum la Casa 73 tiene dispositivos en dos zonas y su gateway dice LLANOS DE PANCE
    for s in SYS.values():
        if s["zona_gw"]:                          # el conjunto de la casa es el de su gateway, el de sus coordenadas: el inversor de la Casa 73 dice RESERVAS DE PANCE en Metrum, pero sus medidores y su gateway
            s["zona"] = s["zona_gw"]              # dicen LLANOS DE PANCE y el usuario confirmó el 5-nov que la casa es de Llanos de Pance
    # Nombre único en el reporte: si el mismo nombre de casa existe en más de una ciudad (hoy «Casa 63», en Cali y en Barranquilla), la de la primera ciudad (CALI, TURBACO, BARRANQUILLA,
    # CARTAGENA) conserva el nombre y las demás llevan el sufijo de su ciudad («Casa 63 BAQ»), porque el reporte usa el nombre como identificador en tablas, gráficas y tarjetas.
    # `casa_md` guarda el nombre de Metrum: con él se buscan el kWp del registro y las listas de exclusiones.
    por_nombre = {}
    for k, s in SYS.items():
        s["casa_md"] = s["casa"]
        por_nombre.setdefault(s["casa"].strip().lower(), []).append(k)
    for ks in por_nombre.values():
        orden = sorted(ks, key=lambda k: ordenar_ciudad(k[0]))
        for k in orden:
            SYS[k]["nombre_repetido"] = len(orden) > 1          # el mismo nombre de Metrum existe en más de una ciudad
            SYS[k]["primera_ciudad"] = k == orden[0]            # la que conserva el nombre: a ella pertenece la clave del registro sin ciudad (ver `kwp_de`)
        for k in orden[1:]:
            SYS[k]["casa"] = f'{SYS[k]["casa"]} {ABREV_CIUDAD.get(k[0], k[0][:3])}'
    return SYS

def cargar_exclusiones():
    """exclusiones.json (opcional): {"excluir": ["Casa X"], "incluir": ["Casa Y"], "fuera": ["Casa Z"], "eventos_fuera": [{"casa": "Casa X", "desde": "2026-10-13", "hasta": "2026-10-14", "motivo": "..."}]}.
    Los nombres de excluir / incluir / fuera pueden llevar la ciudad entre paréntesis ("Casa 63 (Barranquilla)") cuando el mismo nombre existe en otra ciudad; sin ciudad valen para todas.
    - excluir / incluir: corrigen a mano la regla automática de "sin generación FV" (las excluidas pasan a la tabla de casas solo con baterías).
      "incluir" también deja entrar a una casa nueva que aún no tiene kWp en potencia_instalada.json (ver MOTIVO_NUEVA).
    - fuera: casas que no entran al reporte en ningún lugar (p. ej. nuevas en pruebas o aún no entregadas a operaciones), igual que los pilotos.
    - eventos_fuera: cortes de red y huecos de tensión de una casa que empiezan entre desde (incluido) y hasta (excluido), en hora de Bogotá
      ("AAAA-MM-DD" o "AAAA-MM-DDTHH:MM"); se descartan porque no son fallas (p. ej. una visita técnica que cortó el servicio a propósito).
    Devuelve (excluir, incluir, fuera, eventos_fuera)."""
    ruta = os.path.join(HERE, "exclusiones.json")
    try:
        with open(ruta, encoding="utf8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        d = {}
    norm = lambda L: {str(x).strip().lower() for x in d.get(L, [])}
    ev = []
    for e in d.get("eventos_fuera", []):
        try:
            t0 = dt.datetime.fromisoformat(str(e["desde"]))
            t1 = dt.datetime.fromisoformat(str(e["hasta"]))
        except (KeyError, ValueError):
            continue
        ms = lambda t: ts_bog(t.year, t.month, t.day, t.hour, t.minute)
        ev.append((str(e.get("casa", "")).strip().lower(), ms(t0), ms(t1), str(e.get("motivo", "")).strip()))
    return norm("excluir"), norm("incluir"), norm("fuera"), ev

def paneles_confirmados():
    """Casas (en minúsculas) cuyos paneles el usuario confirmó que están conectados: `"paneles_conectados"` de exclusiones.json, [{"casa": "Casa 104", "fecha": "AAAA-MM-DD", "nota": "..."}].
    El punto «Casas en operación plena» ya no pide confirmar la conexión de esas casas aunque su generación sea muy baja (p. ej. la Casa 104, con consumo muy bajo y la batería llena)."""
    try:
        with open(os.path.join(HERE, "exclusiones.json"), encoding="utf8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return set()
    return {str(e.get("casa", "") if isinstance(e, dict) else e).strip().lower() for e in d.get("paneles_conectados", [])} - {""}

MOTIVO_FUERA = "fuera del reporte (no entregada a operaciones)"
MOTIVO_NUEVA = "casa nueva en pruebas y estabilización (sin kWp registrado): fuera del reporte hasta que el usuario pida incluirla"

def motivo_exclusion(s, HPD, d_ini, d_fin, manual_ex, manual_in, fuera=frozenset()):
    """Devuelve el motivo por el que un sistema no entra al reporte, o None si debe incluirse.
    - Pilotos (nombre con "Piloto").
    - Casas nuevas: las que energizan pero siguen en pruebas y estabilización no entran hasta que el usuario lo pida. Es nueva toda casa
      que Metrum tiene y que no está en potencia_instalada.json (el registro de las casas en operación; ver kwp_de: un nombre repetido en otra ciudad se
      registra con la ciudad, así que la casa nueva del mismo nombre también sale como nueva); "incluir" la deja entrar.
    - Casas sin generación FV: solo tienen las baterías de respaldo instaladas, así que el inversor nunca supera PV_MIN_KWH al día.
    """
    nombre = s.get("casa_md", s["casa"]).strip().lower()
    claves = {nombre, f"{nombre} ({s['ciudad'].strip().lower()})"}   # "Casa 63" (en cualquier ciudad) o "Casa 63 (Barranquilla)" (solo en esa)
    if claves & fuera:
        return MOTIVO_FUERA
    if claves & manual_in:
        return None
    if claves & manual_ex:
        return "lista manual"
    if "piloto" in nombre:
        return "piloto"
    if KWP and kwp_de(s) is None:      # sin el registro cargado (KWP vacío) no se puede saber qué casa es nueva
        return MOTIVO_NUEVA
    dias_dato = {}
    for d0 in range(d_ini, d_fin, 86400000):
        b = bal_dia(s, d0, d0 + 86400000)
        if b is not None:
            dias_dato[d0] = b[0]
    if len(dias_dato) >= PV_MIN_DIAS and max(dias_dato.values()) <= PV_MIN_KWH:
        return "sin generación FV (solo baterías)"
    return None

def ordenar_ciudad(c):
    o = ["CALI", "TURBACO", "BARRANQUILLA", "CARTAGENA"]
    return (o.index(c) if c in o else 99, c)

def num_casa(nombre):
    m = re.search(r"\d+", nombre)
    return (int(m.group()) if m else 0, nombre)

def elegir_activo(lst, datos, claves):
    """Entre varios dispositivos de la misma casa, el que tiene el dato más reciente."""
    mejor, mt = None, -1
    for r in lst:
        d = datos.get(r["id"], {})
        t = max([p["ts"] for k in claves for p in d.get(k, [])] or [-1])
        if t > mt:
            mejor, mt = r, t
    return mejor, mt


TRANSFER_MAX = 120   # s: un hueco "al caer" de hasta 2 min es la transferencia a isla; un hueco "durante" de 2 min o más es una caída del respaldo
SOC_AGOTADA = 12     # % de SOC con el que se considera batería agotada
RETARDO_MIN = 60     # s: si la casa ve más de 1 min sin tensión al caer la red y la batería estaba cargada (SOC al inicio del corte > RESERVA), es un retardo de transferencia
UNION_S = 60         # s: huecos del arranque con menos de este tiempo de tensión entre ellos cuentan como una sola interrupción (algunos Deye cortan dos veces con ~9 s de por medio)
VEREDICTO_SIN_DATO = "Sin dato del respaldo"     # corte abierto de un inversor que dejó de reportar, sin huecos en el medidor solar: no se puede decir que la casa estuvo respaldada (ver `analizar`)

def interrupcion_al_caer(hu):
    """(s sin tensión, n huecos) de la interrupción que ve la casa al caer la red: el primer hueco "al caer" más los que le siguen pegados (< UNION_S de tensión en medio).
    Los huecos separados (a mitad del corte o al volver la red) no se suman."""
    gs = sorted(hu, key=lambda h: h["a"])
    ini = next((h for h in gs if h["tipo"] == "al caer"), None)
    if ini is None:
        return 0, 0
    fin = ini["a"] + ini["d"] * 1000
    seg, n = ini["d"], 1
    for h in gs:
        if h["a"] > ini["a"] and h["tipo"] in ("al caer", "durante") and h["a"] - fin <= UNION_S * 1000:
            seg += h["d"]; n += 1; fin = max(fin, h["a"] + h["d"] * 1000)
    return seg, n

def veredicto_respaldo(c, bpw, soc, W1):
    """(veredicto, fuente, causa) de un corte. Veredicto: total | total con transferencia | retardo de transferencia | caída durante el respaldo | sin respaldo."""
    a = c["a"]; b = c["b"] if c["b"] is not None else W1
    pw = [v for t, v in bpw if a <= t <= b]
    if pw:
        med = st.median(pw)
        fuente = "batería" if med > 200 else ("solar" if med < -200 else "solar + batería llena")
    else:
        fuente = None
    hu = c.get("hu") or []
    # caída: hueco "durante" de 2 min o más (el tramo dentro de este corte, o el hueco completo si empezó en este corte y siguió después de que volvió la red)
    durante = [h for h in hu if h["tipo"] == "durante" and (h["d"] >= TRANSFER_MAX or (not h.get("cont") and h.get("h_d", h["d"]) >= TRANSFER_MAX))]
    caer, n_caer = interrupcion_al_caer(hu)
    soc0 = c.get("soc0")
    cargada = soc0 is not None and soc0 > RESERVA
    causa = None
    if not hu:
        v = "Respaldo total"
    elif durante:
        v = "Caída durante el respaldo"
        h0 = min(durante, key=lambda h: h["a"])
        sc = [x for t, x in soc if t <= h0["a"] + 300000]
        sc = sc[-1] if sc else None
        causa = "batería agotada" if sc is not None and sc <= SOC_AGOTADA else ("SOC %d %%: revisar inversor" % round(sc) if sc is not None else "revisar inversor")
    elif c.get("cob") is not None and c["cob"] < 5:
        v = "Sin respaldo"
    elif caer > RETARDO_MIN and cargada:
        v = "Retardo de transferencia"
        causa = f"sin tensión {fmt(caer)} al caer" + (f" en {n_caer} huecos" if n_caer > 1 else "") + f" · SOC {soc0:.0f} %"
    else:
        v = "Respaldo total con transferencia"
    return v, fuente, causa

def repartir_huecos(huecos, cortes, W1):
    """Reparte cada hueco de tensión de la casa (medidor solar) entre los cortes de red, midiendo cada corte por separado.
    La cabeza del hueco es del corte que le corresponde por la regla de siempre: el que empieza cerca de su inicio (al caer), si no el que lo contiene,
    si no el último que terminó hasta 10 min antes (al reconectar). Si el hueco sigue después del fin de ese corte, lo que cae dentro de los cortes
    siguientes cuenta en cada uno de ellos (por el tiempo que se solapa) y la tensión que sigue sin volver mientras la red ya regresó (entre cortes o
    después del último) cuenta como "al volver" del corte anterior. Así cada tiempo del hueco se cuenta una sola vez y en el corte que lo vivió.
    Un hueco que empieza fuera de todo corte (a más de 10 min del anterior) pero cruza un corte posterior de la misma casa cuenta, dentro de ese corte (y de los que siga cruzando),
    como "durante"; solo su cabeza, antes de ese corte, queda como hueco sin corte asociado (así un corte durante el cual la casa estuvo a oscuras nunca sale con 100 %).
    Devuelve ({id(corte): [tramos]}, [huecos sin corte]); cada tramo: dict(a, b, d en s, tipo, cont=True si continúa un hueco que empezó antes, h_d = duración total del hueco)."""
    cs = sorted((c for c in cortes if c["a"] is not None), key=lambda c: c["a"])
    fin = lambda c: c["b"] if c["b"] is not None else W1
    por_corte = {id(c): [] for c in cs}
    fuera = []
    def tramo(c, a_, b_, tipo, cont):
        if b_ - a_ > 0:
            por_corte[id(c)].append(dict(a=a_, b=b_, d=(b_ - a_) / 1000, tipo=tipo, cont=cont, h_d=h_d))
    for h in huecos:
        ha = h["a"]; hb = h["b"] if h["b"] is not None else int(ha + h["d"] * 1000)
        h_d = (hb - ha) / 1000   # duración total del hueco, también si se reparte entre varios cortes
        mejor = None
        for c in cs:
            if abs(ha - c["a"]) <= GAP_RADIO: rango = (0, abs(ha - c["a"]))
            elif c["a"] <= ha <= fin(c): rango = (1, 0)
            elif fin(c) < ha <= fin(c) + 10 * 60000: rango = (2, ha - fin(c))
            else: continue
            if mejor is None or rango < mejor[0]:
                mejor = (rango, c)
        sig = lambda i_: cs[i_ + 1] if i_ + 1 < len(cs) and cs[i_ + 1]["a"] < hb else None
        if mejor is None:
            # el hueco empieza fuera de todo corte (p. ej. la red volvió degradada y la casa se quedó sin tensión antes del corte siguiente): si cruza cortes de la misma casa,
            # lo que cae dentro de cada corte cuenta en ese corte (la casa estuvo a oscuras durante él, y ese corte no puede salir con 100 %); la cabeza, antes del primer corte
            # que cruza, queda como hueco sin corte asociado. Si no cruza ningún corte, el hueco entero queda sin corte asociado.
            i = next((k for k, c in enumerate(cs) if c["a"] < hb and fin(c) > ha), None)
            if i is None:
                fuera.append(h)
                continue
            cur = cs[i]
            if cur["a"] > ha:
                fuera.append(dict(h, b=cur["a"], d=(cur["a"] - ha) / 1000))
            fin_t = min(hb, fin(cur))
            tramo(cur, cur["a"], fin_t, "durante", True)
        else:
            (kind, _), cur = mejor
            i = cs.index(cur)
            # cabeza del hueco: tipo por la regla de siempre; si empieza cuando el corte ya terminó (al volver, al reconectar o relojes desfasados) va entero al corte
            if abs(ha - cur["a"]) <= GAP_RADIO: tipo = "al caer"
            elif cur["b"] is not None and abs(ha - cur["b"]) <= GAP_RADIO: tipo = "al volver"
            else: tipo = "durante" if (cur["b"] is None or ha < cur["b"]) else "al reconectar"
            if ha < fin(cur):
                fin_t = min(hb, fin(cur))
            else:
                nx = sig(i)
                fin_t = min(hb, nx["a"] if nx else hb)
            tramo(cur, ha, fin_t, tipo, False)
        # el hueco sigue: lo que cae dentro de los cortes siguientes cuenta en cada uno; la tensión que no vuelve con la red ya de regreso es "al volver" del anterior
        while fin_t < hb:
            nx = sig(i)
            if nx is None:
                tramo(cur, fin_t, hb, "al volver", True)
                break
            if nx["a"] > fin_t:
                tramo(cur, fin_t, nx["a"], "al volver", True)
            i += 1; cur = nx
            fin_t = min(hb, fin(cur))
            tramo(cur, cur["a"], fin_t, "durante", True)
    return por_corte, fuera

# ------------------------------------------------------------------ carga de la batería desde la red
# Instrucción del usuario (23-dic): «si identificas que algún sistema ha cargado las baterías de la red, genérame la alerta».
# Metrum no trae una variable de «energía cargada desde la red»: se deduce del balance de potencias de cada minuto (ver `carga_desde_red`).
CARGA_RED_W = 300          # W: un minuto cuenta como «carga desde la red» si la batería se carga con esta potencia o más Y la casa importa de la red al menos esto por encima de lo que consume
CARGA_RED_MIN = 10         # min: duración mínima de un episodio (los tramos más cortos son carga mixta FV/red al pasar una nube o un escalón de carga: la energía tomada de la red es casi nula)
CARGA_RED_KWH = 0.3        # kWh: energía mínima tomada de la red en un episodio
CARGA_RED_FRAC = 0.5       # fracción mínima de la energía con que se cargó la batería que viene de la red (el resto puede venir del FV)
CARGA_RED_CONT = 0.6       # fracción mínima de los minutos del episodio que cumple la condición (continuidad)
CARGA_RED_HUECO = 5        # min: tramos separados por hasta esta cantidad de minutos sin cumplir la condición son un solo episodio
CARGA_RED_CAIDA_SOC = 10   # puntos de SOC: caída del SOC en los 15 min previos al episodio que se anota en la observación («el SOC cayó de x % a y % justo antes»); en los Deye de Turbaco la batería se queda en 20 % y el SOC cae a 1–4 % en 1–2 min

def _por_minuto(L):
    """{minuto: promedio} de una serie [(ts, valor)] (solo valores numéricos)."""
    acc = {}
    for t, v in L:
        if isinstance(v, float) and v == v:
            a = acc.setdefault(t // 60000, [0.0, 0]); a[0] += v; a[1] += 1
    return {m: a[0] / a[1] for m, a in acc.items()}

def _cerca(d, m):
    """Valor del minuto m en `d` o, si falta, el del minuto anterior o el siguiente (los relojes de los equipos difieren unos segundos)."""
    for k in (m, m - 1, m + 1):
        if k in d:
            return d[k]
    return None

def _soc_en(soc, m, radio=3):
    """SOC del minuto m o, si falta, el del minuto más cercano dentro de `radio` minutos."""
    for k in range(radio + 1):
        for mm in (m - k, m + k):
            if mm in soc:
                return soc[mm]
    return None

def _mejor_por_minuto(lst, D, clave):
    """Serie por minuto de `clave` del dispositivo de la lista que tiene más datos (una casa puede tener más de un medidor o inversor)."""
    mejor = {}
    for r in lst:
        d = _por_minuto(S(D.get(r["id"], {}), clave))
        if len(d) > len(mejor):
            mejor = d
    return mejor

def signo_carga_bateria(s, bp, soc):
    """Signo que tiene BattPower cuando la batería se carga: +1 (positivo = carga: Livoltek, Huawei) o −1 (negativo = carga: Deye). Devuelve (signo, origen) o (None, None).
    La convención cambia con la marca del inversor, así que manda el dato: en tramos de 30 min se compara el cambio del SOC con la potencia media de batería, y si coinciden en el 85 % o más
    de los tramos con movimiento (mínimo 4) ese es el signo. Si la batería no se movió lo bastante (SOC quieto), se usa la marca del inversor y, si no la hay, su modelo."""
    a = b = 0
    if bp and soc:
        for k in range(min(bp) // 30, max(bp) // 30 + 1):
            m0 = k * 30
            ps = [bp[m] for m in range(m0, m0 + 30) if m in bp]
            ss = [(m, soc[m]) for m in range(m0, m0 + 30) if m in soc]
            if len(ps) < 20 or len(ss) < 2 or ss[-1][0] - ss[0][0] < 20:
                continue
            ds, pm = ss[-1][1] - ss[0][1], sum(ps) / len(ps)
            if abs(ds) >= 2 and abs(pm) >= 200:
                if (ds > 0) == (pm > 0):
                    a += 1
                else:
                    b += 1
    if a + b >= 4:
        if a >= 0.85 * (a + b):
            return 1, "datos"
        if b >= 0.85 * (a + b):
            return -1, "datos"
    marca, modelo = (s.get("marca") or "").upper(), (s.get("modelo") or "").upper()
    if marca == "DEYE" or modelo.startswith("SUN-") or "DEYE" in modelo:
        return -1, "marca"
    if marca in ("LIVOLTEK", "HUAWEI") or "HP3" in modelo or "LIVO" in modelo or "SUN2000" in modelo or "HUAWEI" in modelo:
        return 1, "marca"
    return None, None

def carga_desde_red(s, D, W0, W1, cortes, huecos=()):
    """Episodios en que la batería se cargó con energía de la red dentro de la ventana [W0, W1]. Devuelve (episodios, info); info = {estado, signo, origen}, con estado «ok» o el motivo
    por el que no se pudo evaluar el sistema («sin_bateria»: el inversor no reportó BattPower; «sin_signo»: no se sabe qué signo tiene la carga; «sin_medidores»: falta la potencia de un medidor).
    Cada minuto:
      Pc = potencia con que se carga la batería (BattPower con el signo de su marca, W);
      Pg = lo que la casa importa de la red por encima de lo que consume = potencia de importación (`powerAI`) del medidor de red − `powerAI` del medidor solar (lado respaldado, el consumo de la casa).
    Con Pc y Pg de CARGA_RED_W o más el minuto es de carga desde la red, y la energía tomada de la red es mín(Pc, Pg) (si parte de la carga viene del FV, Pg queda por debajo de Pc).
    Solo con Pc no basta: de noche algunos Deye marcan −300 W con el SOC quieto y la red entregando justo el consumo. Los minutos se unen en episodios (huecos de hasta CARGA_RED_HUECO min) y
    se descartan los que no pasan los mínimos de duración, energía de red, fracción de la carga que viene de la red y continuidad."""
    inv, bp = None, {}
    for r in s["inv"]:
        d = _por_minuto(S(D.get(r["id"], {}), "BattPower"))
        if len(d) > len(bp):
            inv, bp = r, d
    if not bp:
        return [], dict(estado="sin_bateria", signo=None, origen=None)
    soc_l = [(t, v) for t, v in S(D.get(inv["id"], {}), "BattSOC") if isinstance(v, float)]
    soc_l = [(t, v) for i, (t, v) in enumerate(soc_l) if not (v == 0.0 and 0 < i < len(soc_l) - 1 and soc_l[i-1][1] > 10 and soc_l[i+1][1] > 10)]       # el mismo filtro de ceros aislados que `analizar`
    soc = _por_minuto(soc_l)
    sg, origen = signo_carga_bateria(s, bp, soc)
    if sg is None:
        return [], dict(estado="sin_signo", signo=None, origen=None)
    pr, ps = _mejor_por_minuto(s["red"], D, "powerAI"), _mejor_por_minuto(s["solar"], D, "powerAI")
    if not pr or not ps:
        return [], dict(estado="sin_medidores", signo=sg, origen=origen)
    a0, a1 = W0 // 60000, W1 // 60000
    marc = []                  # (minuto, Pc, Pg) de los minutos que cumplen la condición
    for m in sorted(bp):
        if m < a0 or m > a1:
            continue
        pc = sg * bp[m]
        if pc < CARGA_RED_W:
            continue
        ir, isol = _cerca(pr, m), _cerca(ps, m)
        if ir is None or isol is None:
            continue
        if ir - isol >= CARGA_RED_W:
            marc.append((m, pc, ir - isol))
    eps, cur = [], []
    for x in marc:
        if cur and x[0] - cur[-1][0] - 1 > CARGA_RED_HUECO:
            eps.append(cur); cur = []
        cur.append(x)
    if cur:
        eps.append(cur)
    out = []
    for e in eps:
        m0, m1 = e[0][0], e[-1][0]
        dur = m1 - m0 + 1
        wh_red = sum(min(c, g) for _, c, g in e) / 60
        wh_bat = sum(c for _, c, _ in e) / 60
        if dur < CARGA_RED_MIN or len(e) < CARGA_RED_CONT * dur or wh_red < CARGA_RED_KWH * 1000 or wh_red < CARGA_RED_FRAC * wh_bat:
            continue
        s0, s1 = _soc_en(soc, m0), _soc_en(soc, m1)
        obs = []
        previo = [soc[k] for k in range(m0 - 15, m0 + 1) if k in soc]
        if s0 is not None and previo and max(previo) - s0 >= CARGA_RED_CAIDA_SOC:
            obs.append(f"el SOC cayó de {max(previo):.0f} % a {s0:.0f} % justo antes")
        tras = [c["b"] for c in cortes if c.get("b") is not None and 0 <= m0 * 60000 - c["b"] <= 15 * 60000]
        tras_h = [h["b"] for h in huecos if h.get("b") is not None and 0 <= m0 * 60000 - h["b"] <= 15 * 60000]
        if tras:
            obs.append(f"empezó tras un corte de red que terminó a las {hb(max(tras))}")
        elif tras_h:
            obs.append(f"empezó tras un hueco de tensión en la casa que terminó a las {hb(max(tras_h))}")
        out.append(dict(ini=m0 * 60000, fin=m1 * 60000, dur=dur, kwh=wh_red / 1000, kwh_bat=wh_bat / 1000, p=sum(c for _, c, _ in e) / len(e), soc0=s0, soc1=s1,
                        ab_ini=(m0 - a0) <= 1, ab_fin=(a1 - m1) <= 2, obs=obs))
    return out, dict(estado="ok", signo=sg, origen=origen)

# ------------------------------------------------------------------ análisis por sistema
def motivo_evento_fuera(s, t, tipo):
    """Motivo (o None) por el que un evento de la casa que empieza en t (ms) se descarta según eventos_fuera de exclusiones.json; deja constancia en EVENTOS_DESCARTADOS."""
    nombre = s.get("casa_md", s["casa"]).strip().lower()
    for casa, t0, t1, motivo in EVENTOS_FUERA:
        if casa == nombre and t0 <= t < t1:
            EVENTOS_DESCARTADOS.append((s["ciudad"], s["casa"], tipo, t, motivo))
            return motivo or "lista manual"
    return None

def analizar(s, D, W0, W1, dias):
    """D: datos por id de dispositivo. Devuelve un dict con interrupciones, respaldo, rendimiento, exportación y comunicación."""
    inv, t_inv = elegir_activo(s["inv"], D, ["BattSOC", "voltGridA", "activityState"])
    red, t_red = elegir_activo(s["red"], D, ["voltageA", "energyAE", "event", "activityState"])
    sol, t_sol = elegir_activo(s["solar"], D, ["energyAI", "event", "activityState"])
    pu, t_pu = elegir_activo(s["pul"], D, ["activityState"])
    di = D.get(inv["id"], {}) if inv else {}
    dr = D.get(red["id"], {}) if red else {}
    ds = D.get(sol["id"], {}) if sol else {}
    dp = D.get(pu["id"], {}) if pu else {}
    s["marca"] = ((inv["attrs"].get("invbrand") or "") if inv else "").upper()
    s["modelo"] = ((inv["attrs"].get("invmodel") or "") if inv else "").strip()
    s["cap_inv"] = num(inv["attrs"].get("invcap")) if inv else None
    s["cap"] = kwp_de(s)   # potencia pico instalada en DC (kWp), del archivo de sistemas
    R = dict(sys=s, inv_name=inv["name"] if inv else None)
    # --- comunicación
    R["ult"] = dict(inv=t_inv if t_inv > 0 else None, red=t_red if t_red > 0 else None, solar=t_sol if t_sol > 0 else None)
    # el gateway solo registra cambios de estado (online/offline), no una muestra periódica
    gwa = S(dp, "activityState")
    R["gw"] = gwa[-1] if gwa else None
    # --- batería
    soc = [(t, v) for t, v in S(di, "BattSOC") if isinstance(v, float)]
    soc = [(t, v) for i, (t, v) in enumerate(soc) if not (v == 0.0 and 0 < i < len(soc) - 1 and soc[i-1][1] > 10 and soc[i+1][1] > 10)]
    vga, vgb, vgc = (S(di, k) for k in ("voltGridA", "voltGridB", "voltGridC"))
    R["soc"] = soc
    # --- estado actual de la red (señal del inversor, umbral < 5 V; regla del equipo)
    live = bool(soc) and W1 - soc[-1][0] <= 30 * 60000
    def bajo(L): return bool(L) and isinstance(L[-1][1], float) and L[-1][1] < 5
    vg_bajo = live and bajo(vga) and (not vgb or bajo(vgb)) and (not vgc or bajo(vgc))
    ra = S(dr, "activityState")
    red_muerto = bool(ra) and ra[-1][1] == "noResponse"
    rv = [(t, v) for t, v in S(dr, "voltageA") if isinstance(v, float)]
    # primera muestra del inversor sin entrada de red (< 5 V) en la racha actual
    t_caida = None
    for t, v in reversed(vga):
        if isinstance(v, float) and v >= 5:
            break
        t_caida = t
    # el medidor de red solo cuenta como "presente" si tiene una muestra igual o posterior a la caída del inversor: un medidor sin tensión deja de enviar datos y su último valor ("123 V") es viejo
    red_presente = bool(rv) and W1 - rv[-1][0] <= 45 * 60000 and rv[-1][1] >= 90 and not red_muerto and (t_caida is None or rv[-1][0] >= t_caida - 120000)
    # inversor sin entrada de red mientras el medidor de red marca tensión: inversor aislado, no es un corte de red
    R["aislado"] = bool(vg_bajo and red_presente)
    soc_w = [x for x in soc if x[0] <= W1]     # SOC al corte del reporte = último dato hasta W1: el generador consulta 10 min más para completar cortes, y al regenerar el reporte después del corte no deben entrar datos posteriores
    R["live"] = live; R["vg_bajo"] = vg_bajo; R["soc_ult"] = soc_w[-1] if soc_w else (soc[-1] if soc else None)
    # --- cortes de red (medidor de red)
    ev_red = [(t, v) for t, v in S(dr, "event") if v in ("po", "pr")]
    cortes = []
    for a, b in pares(ev_red):
        if a is None:
            if b is not None and b >= W0:
                # `pr` sin su `po`: el medidor no registró la caída (o el corte empezó antes del historial consultado); el inicio se estima con la tensión, no con el inicio de la ventana
                a_est, ant = inicio_sin_po(b, W0, rv, vga)
                if not ant and motivo_evento_fuera(s, a_est, "corte de red"):
                    continue
                cortes.append(dict(a=a_est, b=b, abierto=False, ant=ant, estimado=True))
            continue
        fin_c = b if b is not None else W1
        if fin_c < W0 or a > W1:
            continue
        if motivo_evento_fuera(s, a, "corte de red"):
            continue
        cortes.append(dict(a=a, b=b, abierto=b is None, ant=False))
    # corte en curso: el inversor sin entrada de red (< 5 V) que no es un inversor aislado. Si el medidor de red ya registró el `po` (corte abierto, sin `pr`) el sistema sigue sin red igual,
    # aunque el medidor no figure como «noResponse» (p. ej. «offline» porque el gateway se cayó): antes ese caso quedaba fuera de «en curso» (la Casa 70 el 4-dic).
    # Sin evento aún (el medidor de red sin tensión no envía eventos hasta que vuelve) se estima el corte con la tensión del inversor.
    en_curso = bool(vg_bajo and not R["aislado"])
    if en_curso and not any(c["abierto"] for c in cortes):
        # inicio estimado: primera muestra de inversor con tensión < 5 V tras la última con red
        t_ini = None
        for t, v in reversed(vga):
            if isinstance(v, float) and v >= 5:
                break
            t_ini = t
        cortes.append(dict(a=t_ini if t_ini else W1 - 15 * 60000, b=None, abierto=True, ant=False, estimado=True))
    # inversor que dejó de reportar con la entrada de red en 0 V (instrucción del usuario, 4-dic: «ajustalo»): sin batería o sin comunicación el inversor calla y `live` ya no lo ve; si su último dato,
    # dentro de la ventana, marcaba < 5 V en todas sus fases y la red no volvió según el medidor de red (ni un `pr` ni una muestra de 90 V o más posterior a la caída), el sistema sigue sin red desde su último dato:
    # cuenta como corte en curso. Si el medidor ya registró el `po`, el corte existe y solo se marca; si no (los eventos llegan con retraso: el 4-dic llegaron tres horas después), se estima desde la primera muestra
    # de la racha de 0 V. Un inversor que calla con la red normal, o con el medidor viendo tensión después de la caída, no cuenta.
    R["sin_reporte"] = None
    if (not live) and bool(soc) and t_caida is not None and bajo(vga) and (not vgb or bajo(vgb)) and (not vgc or bajo(vgc)) and W0 <= vga[-1][0] <= W1:
        red_volvio = (bool(rv) and rv[-1][1] >= RED_PRESENTE_V and rv[-1][0] > t_caida + 120000) or any(c["b"] is not None and c["b"] > t_caida - 120000 for c in cortes)
        if not red_volvio:
            en_curso = True
            R["sin_reporte"] = vga[-1][0]                    # hora de su último dato (con la red en 0 V)
            abiertos = [c for c in cortes if c["abierto"]]
            if abiertos:
                abiertos[-1]["sin_reporte"] = R["sin_reporte"]
            else:
                cortes.append(dict(a=t_caida, b=None, abierto=True, ant=t_caida < W0, estimado=True, sin_reporte=R["sin_reporte"]))
    R["en_curso"] = en_curso
    # tensión en la casa (medidor solar, lado respaldado) durante un corte en curso: si hay tensión, el BESS está respaldando
    sv = [(t, v) for t, v in S(ds, "voltageA") if isinstance(v, float)]
    R["sol_v"] = sv[-1] if sv else None
    R["bess"] = bool(en_curso and sv and W1 - sv[-1][0] <= 20 * 60000 and sv[-1][1] >= 130)
    # el medidor solar (lado respaldado) reportó tensión en la última media hora: la casa está observada aunque el inversor no reporte
    sol_obs = bool(sv and W1 - sv[-1][0] <= 30 * 60000 and sv[-1][1] >= RED_PRESENTE_V)
    # --- huecos de tensión en la casa (medidor solar)
    ev_sol = [(t, v) for t, v in S(ds, "event") if v in ("po", "pr")]
    huecos = []
    for a, b in pares(ev_sol):
        if a is None:
            continue
        fin_h = b if b is not None else W1
        if fin_h < W0 or a > W1:
            continue
        if motivo_evento_fuera(s, a, "hueco de tensión"):
            continue
        huecos.append(dict(a=a, b=b, d=(fin_h - a) / 1000))
    bpw = sorted((t, v) for r in s["inv"] for t, v in S(D.get(r["id"], {}), "BattPower") if isinstance(v, (int, float)))
    # --- respaldo por corte
    # cada corte de red se mide por separado: el hueco de tensión de la casa se reparte entre los cortes que cubre según el tiempo que cae dentro de cada uno
    # (y su cabeza va al corte que le corresponde por la regla de siempre: al caer, el que lo contiene o el último que terminó hasta 10 min antes)
    hu_por_corte, huecos_sin_corte = repartir_huecos(huecos, cortes, W1)
    for c in cortes:
        if c["a"] is None:
            c.update(dur=None, hu=[], perc=0, caer=None, volver=None, cob=None); continue
        fin_c = c["b"] if c["b"] is not None else W1
        c["a_v"] = max(c["a"], W0); c["b_v"] = min(fin_c, W1)
        c["dur"] = (c["b_v"] - c["a_v"]) / 1000
        hu = sorted(hu_por_corte.get(id(c), []), key=lambda h: h["a"])
        c["hu"] = hu
        c["perc"] = sum(h["d"] for h in hu)
        c["caer"] = sum(h["d"] for h in hu if h["tipo"] == "al caer")
        c["volver"] = sum(h["d"] for h in hu if h["tipo"] in ("al volver", "al reconectar"))
        # regla del equipo: respaldo = (tiempo medidor de red − tiempo medidor solar) / tiempo medidor de red, en cada corte (incluye los huecos al caer, a mitad y al volver)
        c["cob"] = max(0.0, 100.0 * (1 - c["perc"] / c["dur"])) if c["dur"] else None
        # batería durante el corte
        # SOC al inicio del corte: el dato de hasta 30 min antes; si no hay (p. ej. el inversor dejó de reportar), el último dato registrado antes del corte (se marca con *)
        s0 = antes(soc, c["a"]); c["soc0_viejo"] = False
        if not s0:
            prev_s = [(k, v) for k, v in soc if k <= c["a"]]
            if prev_s:
                s0 = prev_s[-1]; c["soc0_viejo"] = True
        c["soc0_t"] = s0[0] if s0 else None
        en = [v for t, v in soc if c["a"] <= t <= (c["b"] if c["b"] is not None else W1)]
        s1 = despues(soc, c["b"]) if c["b"] is not None else (soc[-1] if soc else None)
        c["soc0"] = s0[1] if s0 else None; c["socmin"] = min(en) if en else None; c["soc1"] = s1[1] if s1 else None
        # veredicto de respaldo: tipo de hueco en el medidor solar + quién alimenta la casa + causa de la caída
        c["veredicto"], c["fuente"], c["causa"] = veredicto_respaldo(c, bpw, soc, W1)
        # corte abierto de un inversor que dejó de reportar: sin huecos en el medidor solar no significa «Respaldo total» (la casa pudo quedar a oscuras sin que el medidor haya enviado aún su evento
        # `po`; el 4-dic llegaron horas después). Si el medidor solar sigue reportando tensión al corte, la casa está observada y el veredicto vale; si no, el respaldo no se puede medir:
        # sin % de respaldo, y el corte no entra en los promedios de respaldo ni en el histograma de huecos.
        c["sin_dato"] = False
        if c.get("sin_reporte") and c["veredicto"] == "Respaldo total" and not sol_obs:
            c["veredicto"], c["fuente"], c["causa"] = VEREDICTO_SIN_DATO, None, f"el inversor dejó de reportar a las {hb(c['sin_reporte'])} con la red en 0 V"
            c["cob"] = None; c["sin_dato"] = True
    # solo interrupciones de MIN_INTERRUPCION_S o más (duración completa del corte, no la parte que cae en la ventana); el corte en curso (sin `pr`) siempre entra.
    # Se filtra después de repartir los huecos para que los de un corte descartado no reaparezcan como huecos sin corte asociado
    R["cortes"] = [c for c in cortes if c["a"] is not None and (c["b"] is None or (c["b"] - c["a"]) / 1000 >= MIN_INTERRUPCION_S)]
    R["huecos_fuera"] = [h for h in huecos_sin_corte if h["d"] >= MIN_INTERRUPCION_S]       # el mismo mínimo para los huecos de tensión sin corte de red
    R["huecos"] = huecos
    # --- estados del inversor
    est = []
    run = S(di, "invrun")
    run_w = [x for x in run if x[0] <= W1]
    R["run_ult"] = run_w[-1] if run_w else (run[-1] if run else None)        # último modo del inversor (invrun) y su hora: estado al corte del reporte
    for t, v in run:
        if W0 <= t <= W1 and v in ("fault", "alarm", "standby", "activating", "shutting_down"):
            est.append((t, v))
    ev_i = [(t, v) for t, v in S(di, "event") if W0 <= t <= W1]
    R["est"] = est; R["codigos"] = ev_i
    # --- generación FV por día (contador diario energyPD, Wh)
    R["pv"] = {}; R["dem"] = {}
    for d0, d1 in dias:
        b = bal_dia(s, d0, d1)
        R["pv"][d0] = b[0] if b else None
        R["dem"][d0] = b[1] if b else None
    R["pv_hist"] = {}
    # --- energía en medidores (kWh): exportación e importación de red, consumo del lado respaldado
    aE = S(dr, "energyAE"); aI = S(dr, "energyAI"); cI = S(ds, "energyAI")
    segs = []
    for d0, d1 in dias:
        segs.append((d0, max(d0, W0), min(d1, W1)))
    if dias and W1 > dias[-1][1]:       # parte de hoy dentro de la ventana (el día en curso no tiene cierre diario): se muestra aparte para que las columnas sumen el total
        segs.append((dias[-1][1], dias[-1][1], W1))
    R["exp"] = {}; R["imp"] = {}; R["cons"] = {}
    for d0, a, b in segs:
        for nombre, L in (("exp", aE), ("imp", aI), ("cons", cI)):
            x = delta(L, a, b)
            R[nombre][d0] = x / 1000 if x is not None else None
    for nombre, L in (("exp", aE), ("imp", aI), ("cons", cI)):
        x = delta(L, W0, W1)
        R[nombre]["total"] = x / 1000 if x is not None else None
    R["red_id"] = red["id"] if red else None
    c_fin = contador(aE, W1)                  # contador energyAE (Wh) al cierre de la ventana: base de la energía exportada acumulada del mes
    if c_fin is None:                         # sin dato al cierre (sistema sin comunicación): el contador no se detiene, se usa su último valor
        _u = [(k, v) for k, v in aE if isinstance(v, float) and k <= W1 + 600000]
        c_fin = max(_u)[1] if _u else None
        R["exp_ctr_fin_ts"] = max(_u)[0] if _u else None
    R["exp_ctr_fin"] = c_fin
    # --- carga de la batería desde la red (alerta, instrucción del usuario del 23-dic)
    R["carga_red"], R["carga_red_info"] = carga_desde_red(s, D, W0, W1, R["cortes"], huecos)
    return R

# ------------------------------------------------------------------ agregación
def eventos_de_red(RS):
    """Agrupa los cortes de varios sistemas de la misma ciudad que empiezan con menos de 3 min de diferencia."""
    L = []
    for R in RS:
        for c in R["cortes"]:
            L.append((R["sys"]["ciudad"], c["a"], R, c))
    L.sort(key=lambda x: (ordenar_ciudad(x[0]), x[1]))
    ev = []
    for ciudad, a, R, c in L:
        if ev and ev[-1]["ciudad"] == ciudad and a - ev[-1]["ult"] <= 180000:
            e = ev[-1]; e["ult"] = a; e["m"].append((R, c))
        else:
            ev.append(dict(ciudad=ciudad, ini=a, ult=a, m=[(R, c)]))
    for e in ev:
        e["n"] = len(set(id(R) for R, c in e["m"]))
        e["cortes"] = len(e["m"])
        e["fin"] = None if any(c["b"] is None for R, c in e["m"]) else max(c["b"] for R, c in e["m"])
        durs = [c["dur"] for R, c in e["m"] if c["dur"]]
        e["dur"] = st.median(durs) if durs else None
    return ev

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fin"); ap.add_argument("--inicio")
    ap.add_argument("--solo-interrupciones", dest="solo_interrupciones", action="store_true",
                    help="reporte exclusivo de interrupciones: desde las 00:00 del día de --fin (o de ahora) hasta la hora de corte")
    ap.add_argument("--zona", help="solo con --solo-interrupciones: limita el reporte a un conjunto residencial (zona de Metrum, p. ej. \"Terra by Kaia\"); sin tildes ni mayúsculas")
    ap.add_argument("--min-interrupcion", dest="min_interrupcion", type=float, default=None, metavar="SEGUNDOS",
                    help="solo incluye los cortes de red de esta duración o más (un corte en curso siempre entra). Por defecto 0 (todos los cortes, también los de pocos segundos) en el reporte diario y en --solo-interrupciones; 120 deja solo los de 2 min o más (la regla del 26-nov al 2-dic)")
    ap.add_argument("--salida", default="reporte_diario.html"); ap.add_argument("--json", default="resumen_diario.json")
    args = ap.parse_args()
    global MIN_INTERRUPCION_S
    MIN_INTERRUPCION_S = args.min_interrupcion if args.min_interrupcion is not None else 0       # todos los cortes (el mínimo de 2 min del 26-nov se quitó el 2-dic, a pedido del usuario)
    if args.zona and not args.solo_interrupciones:
        sys.exit("--zona solo se usa con --solo-interrupciones")
    W0, W1, ini, fin = ventana(args)
    es_lunes = fin.weekday() == 0 and not args.inicio and not args.solo_interrupciones
    # días locales de la ventana cuya jornada solar termina antes del fin (para generación y exportación)
    d = ini.replace(hour=0, minute=0, second=0, microsecond=0)
    dias = []
    while d.date() < fin.date():
        dias.append((ts_bog(d.year, d.month, d.day), ts_bog(d.year, d.month, d.day) + 86400000))
        d += dt.timedelta(days=1)
    if not dias:
        dias = [(ts_bog(ini.year, ini.month, ini.day), ts_bog(ini.year, ini.month, ini.day) + 86400000)]
    t_cons = time.time()
    devs = listar_dispositivos()
    with cf.ThreadPoolExecutor(8) as ex:
        attrs = {dv["id"]["id"]: a for dv, a in ex.map(atributos, devs)}
    SYS = construir_sistemas(devs, attrs)
    if args.zona:
        # reporte de un solo conjunto (pedido del usuario, 25-nov): solo los sistemas de esa zona (la del gateway); el resto del portafolio no se consulta ni se cuenta
        _sin_tilde = lambda t: "".join(c for c in unicodedata.normalize("NFKD", str(t or "")) if not unicodedata.combining(c)).strip().lower()
        _sel = {k: v for k, v in SYS.items() if _sin_tilde(v.get("zona")) == _sin_tilde(args.zona)}
        if not _sel:
            sys.exit(f"--zona «{args.zona}» no coincide con ninguna zona de Metrum. Zonas: " + ", ".join(sorted({v.get("zona") for v in SYS.values() if v.get("zona")})))
        SYS = _sel
    # histórico de generación FV (9 días): patrón propio de cada casa y detección de casas sin FV
    HPD = {}
    h0 = ts_bog(ini.year, ini.month, ini.day) - 9 * 86400000
    tareas2 = [(r["id"], "energyPD", h0, W1 + 600000) for s in SYS.values() for r in s["inv"]]
    with cf.ThreadPoolExecutor(8) as ex:
        for i, d in ex.map(lambda t: serie(*t), tareas2):
            HPD[i] = S(d, "energyPD")
    tareas3 = [(r["id"], "CenergyAI,CenergyAE", h0 - 3600000, W1 + 600000) for s in SYS.values() for r in s["red"] + s["solar"]]
    with cf.ThreadPoolExecutor(8) as ex:
        for i, d in ex.map(lambda t: serie(*t), tareas3):
            HMC[i] = {"CenergyAI": S(d, "CenergyAI"), "CenergyAE": S(d, "CenergyAE")}
    # se excluyen los pilotos y las casas que solo tienen las baterías de respaldo (sin generación FV);
    # estas últimas no suman en generación, yield, cobertura ni exportación, pero se analizan aparte (SOLO_BAT)
    manual_ex, manual_in, fuera, ev_fuera = cargar_exclusiones()
    EVENTOS_FUERA[:] = ev_fuera
    EVENTOS_DESCARTADOS.clear()
    EXCLUIDOS.clear()
    SOLO_BAT = []
    claves_fuera = []                     # claves de SYS (ciudad, nombre de Metrum) de lo que se deja fuera: el nombre del reporte puede llevar el sufijo de la ciudad («Casa 2 BAQ») y ya no es la clave
    for k in sorted(SYS, key=lambda k: (ordenar_ciudad(k[0]), num_casa(k[1]))):
        m = motivo_exclusion(SYS[k], HPD, h0, dias[-1][1], manual_ex, manual_in, fuera)
        if m:
            EXCLUIDOS.append((k[0], SYS[k]["casa"], m))
            claves_fuera.append(k)
            if m not in ("piloto", MOTIVO_FUERA, MOTIVO_NUEVA):
                SOLO_BAT.append(SYS[k])
    for k in claves_fuera:
        del SYS[k]
    # telemetría
    IK = "invrun,invstate,voltGridA,voltGridB,voltGridC,BattSOC,BattPower,energyPD,activityState,event"
    MR = "event,voltageA,activityState,FlagStaProf,energyAE,energyAI,powerAI"
    MS = "event,activityState,energyAI,voltageA,powerAI"      # powerAI: consumo de la casa minuto a minuto (para detectar la carga de la batería desde la red)
    tipo = {dv["id"]["id"]: dv["type"] for dv in devs}
    tareas = []
    for s in list(SYS.values()) + SOLO_BAT:
        for r in s["inv"]: tareas.append((r["id"], IK, W0 - 4 * 3600000, W1 + 600000))
        for r in s["red"]: tareas.append((r["id"], MR, W0 - 12 * 3600000, W1 + 600000))
        for r in s["solar"]: tareas.append((r["id"], MS, W0 - 12 * 3600000, W1 + 600000))
        for r in s["pul"]: tareas.append((r["id"], "activityState", W0 - 12 * 3600000, W1 + 600000))
    D = {}
    with cf.ThreadPoolExecutor(8) as ex:
        for i, d in ex.map(lambda t: serie(*t), tareas):
            D[i] = d
    # análisis
    RS = []
    for k in sorted(SYS, key=lambda k: (ordenar_ciudad(k[0]), num_casa(k[1]))):
        s = SYS[k]
        if not (s["inv"] or s["red"]):
            continue
        R = analizar(s, D, W0, W1, dias)
        inv, _ = elegir_activo(s["inv"], D, ["BattSOC", "voltGridA", "activityState"])
        hist, dem_hist = {}, {}
        if True:
            for q in range(1, 10):
                d0 = dias[0][0] - q * 86400000
                b = bal_dia(s, d0, d0 + 86400000)
                hist[d0] = b[0] if (b and b[0] > 0) else None
                dem_hist[d0] = b[1] if (b and b[1] > 0) else None      # consumo del cliente (demanda del medidor solar) de cada día previo
        R["pv_hist"] = hist; R["dem_hist"] = dem_hist; R["inv_id"] = inv["id"] if inv else None
        RS.append(R)
    # energía exportada acumulada del mes (meta mensual): contador energyAE del medidor de red al cierre de la ventana menos el de las 00:00 del día 1
    fin_mes = fin - dt.timedelta(minutes=1) if (fin.hour == 0 and fin.minute == 0) else fin
    mes0 = ts_bog(fin_mes.year, fin_mes.month, 1)
    def _ctr_mes(R):
        rid = R.get("red_id") or (R["sys"]["red"][0]["id"] if R["sys"]["red"] else None)      # sin dato en el rango consultado, el generador no eligió medidor: se toma el registrado
        if not rid:
            return R, None
        c0 = contador(S(serie(rid, "energyAE", mes0 - 3600000, mes0 + 3600000)[1], "energyAE"), mes0)
        if R.get("exp_ctr_fin") is None and c0 is not None:      # sin dato en el rango consultado (equipo sin comunicación desde antes): último valor conocido de su contador
            c_, d_ = req("GET", f"/api/plugins/telemetry/DEVICE/{rid}/values/timeseries?keys=energyAE", timeout=60)
            u_ = S(d_ if (c_ == 200 and isinstance(d_, dict)) else {}, "energyAE")
            if u_ and isinstance(u_[-1][1], float) and u_[-1][0] <= W1 + 600000:
                R["exp_ctr_fin"] = u_[-1][1]; R["exp_ctr_fin_ts"] = u_[-1][0]
        return R, c0
    with cf.ThreadPoolExecutor(8) as ex:
        for R, c0 in ex.map(_ctr_mes, RS):
            c1 = R.get("exp_ctr_fin")
            R["exp_mes"] = (c1 - c0) / 1000 if (c0 is not None and c1 is not None and c1 >= c0) else None
    # batería llena: primera hora de cada día evaluado en que el SOC llega a BATERIA_LLENA_SOC entre las 06:00 y las 18:00. Explica un yield bajo en sistemas
    # sin exportación: con la batería llena el inversor limita la producción FV al consumo de la casa.
    def _lleno(t):
        R, d0, d1 = t
        pts = sorted((p["ts"], num(p["value"])) for p in serie(R["inv_id"], "BattSOC", d0, d1, 1000)[1].get("BattSOC", []))
        return R, d0, next((ts for ts, v in pts if v is not None and v >= BATERIA_LLENA_SOC and d0 + 6 * 3600000 <= ts <= d0 + 18 * 3600000), None)
    for R in RS:
        R["lleno"] = {}
    with cf.ThreadPoolExecutor(8) as ex:
        for R, d0, ts in ex.map(_lleno, [(R, d0, d1) for R in RS if R["inv_id"] for d0, d1 in dias]):
            R["lleno"][d0] = ts
    # casas que solo tienen baterías: cortes, SOC y eventos del inversor, sin generación FV
    RB = [analizar(s, D, W0, W1, dias) for s in SOLO_BAT if s["inv"] or s["red"]]
    if os.environ.get("DUMP_PK"):
        import pickle; pickle.dump((RS, D, W0, W1), open(os.environ["DUMP_PK"], "wb"))
    if os.environ.get("DUMP_SV"):
        json.dump([dict(casa=R["sys"]["casa"], ciudad=R["sys"]["ciudad"], en_curso=R["en_curso"], sol_v=R.get("sol_v"), bess=R.get("bess"), W1=W1) for R in RS], open(os.environ["DUMP_SV"], "w"))
    exec(open(os.path.join(HERE, "reporte_html.py"), encoding="utf8").read(), globals())
    generar(RS, W0, W1, ini, fin, es_lunes, dias, args, t_cons, RB)

if __name__ == "__main__":
    main()
