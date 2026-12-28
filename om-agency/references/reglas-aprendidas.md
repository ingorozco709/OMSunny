# Reglas aprendidas del equipo

Entradas agregadas por el Encargado de Entrenamiento y Conocimiento. No se reescribe
el archivo completo al agregar una regla nueva — solo se añade al final, conservando
las anteriores.

---

## 2026-09-25 — Detección de sistema apagado/aislado intencionalmente

**Aplica a:** Monitor de Salud de Flota, Líder de Diagnóstico de Fallas.

**Regla:** para saber si el inversor de una casa está realmente apagado o aislado de
la red (no solo con una falla de comunicación), revisar `voltGridA/B/C` (la tensión
de red que el propio inversor sensa en su entrada) — **no** el atributo `invstate`.
`invstate` puede seguir reportando `"on"` incluso cuando el equipo está efectivamente
desconectado de la red; `voltGridA/B/C = 0` sostenido (no un solo punto aislado) es
la señal confiable de que el inversor no está viendo tensión de red, ya sea porque
está apagado, aislado manualmente, o desconectado en el breaker.

**Cómo verificar que es real y no un glitch:** pedir el histórico de `voltGridA` (u
otra fase) de varios días y confirmar que el valor se mantiene en 0 de forma
sostenida (no un punto suelto) — un caso real duró 166+ horas continuas sin ningún
valor distinto de cero en medio.

**Caso confirmado:** Casa 18PR — `voltGridA/B/C` cayó a 0V el 2026-09-18 20:24 hora
Bogotá (~54 min después de la interrupción de suministro `FlagStaProf=128`
registrada por el medidor de red a las 19:30 esa misma noche — ver el diagnóstico de
fallas de esa fecha) y se ha mantenido en 0V de forma continua desde entonces (166+
horas al momento de esta nota). El mismo día se observó que el patrón de ciclado
nocturno de la batería de esa casa (bajaba cada noche a un piso de 15-45%) cambió
por completo: desde esa noche la batería quedó fija en 97-100% sin descargarse casi
nada — consistente con que el inversor dejó de operar normalmente contra la red al
mismo tiempo.

**Corrección importante (mismo día, 2026-09-25):** `latch_state`/`latch_output` del
medidor de red **son atributos que solo se actualizan cuando cambian** (no en ciclo
fijo como el timeseries) — un valor `"open"` puede estar **desactualizado** y no
reflejar el estado real actual. Caso real: Casa 48PC mostraba `latch_state="open"`
con `lastUpdateTs` del 2026-09-17, pero el medidor seguía reportando corriente real
y viva en las tres fases cada 15 minutos hasta el momento de la revisión — la casa
nunca estuvo aislada, el atributo simplemente no se había refrescado desde un evento
antiguo (posiblemente una prueba o un corte muy breve).

**Regla corregida:** nunca declarar una casa aislada solo porque `latch_state`/
`latch_output` diga `"open"`. Antes de confiar en el atributo, cruzar contra
`currentA/B/C` y/o `powerAI` del mismo medidor en la última hora (timeseries, no
atributo) — si hay corriente real distinta de cero, el relé está efectivamente
cerrado y el atributo está obsoleto; ignorarlo. Solo tratar el aislamiento por relé
como real cuando el atributo dice `"open"` **y** la corriente reciente confirma 0 en
las tres fases. La señal de `voltGridA/B/C=0` sostenido en el inversor (timeseries,
se actualiza cada muestra) sigue siendo confiable por sí sola, sin necesitar este
cruce adicional.

## 2026-09-29 — Aislamientos simultáneos en varios inversores (posible acción remota del fabricante)

**Aplica a:** Monitor de Salud de Flota, Líder de Diagnóstico de Fallas.

**Hallazgo:** el mismo día, 4 casas (Casa 10, Casa 63, Casa 70, Casa 99) aparecieron
con `voltGridA/B/C=0` sostenido **casi al mismo instante** — las 4 transiciones caen
dentro de una ventana de 7 segundos (14:24:13 a 14:24:20 hora Bogotá), confirmado
contra el histórico crudo de Casa 99 (caída limpia de ~122V a 0V a las 14:00, sin
recuperar en 2+ horas). En las 4, el **medidor de red muestra voltaje normal
(~122V) y `FlagStaProf=0`** — o sea, EMCALI está bien, el corte no es de la red.

**Regla:** cuando **más de una casa** muestre `voltGridA/B/C=0` con timestamps de
inicio casi idénticos (segundos de diferencia, no minutos/horas), **no tratarlo como
fallas independientes** — es la firma de una acción centralizada (posible comando
remoto del fabricante del inversor, actualización de firmware push, o cambio de
código de red aplicado a un lote de equipos), no de 4 problemas de sitio separados.
Revisar primero si las casas afectadas comparten marca/modelo de inversor antes de
despachar técnicos a cada una por separado — y, si el patrón se repite, preguntar
directamente al fabricante (Deye o Livoltek según la marca) si hicieron algún cambio
remoto esa fecha/hora exacta.

**Corrección de alcance (mismo día, revisión posterior):** las 4 casas de arriba eran
solo la punta del hallazgo. El chequeo de aislamiento comparaba `voltGridA/B/C === 0`
(igualdad exacta), pero una entrada realmente desconectada puede seguir leyendo unos
pocos voltios de ruido residual/inducido — confirmado en Casa 104: se mantuvo en
0.4–1.4V por 2+ horas estando genuinamente offgrid. Ese bug de igualdad exacta dejó
sin detectar **14 de 18 casas** realmente offgrid en este mismo evento. Corregido a un
umbral: `voltGridA/B/C < 5V` sostenido en las tres fases = offgrid (la red real nunca
lee tan bajo). Con el umbral corregido, el alcance real del evento del 2026-09-29 fue
**18 de 26 casas (69%) offgrid**, no 4: Casa 10, 104, 108, 11, 15, 18, 23, 29, 35, 42,
48, 56, 57, 63, 70, 76, 77, 99.

**Regla corregida:** al chequear `voltGridA/B/C` para detectar offgrid, usar siempre
un umbral (`< 5V` en las tres fases), nunca una comparación de igualdad exacta a 0 —
el ruido residual en una entrada desconectada casi nunca es exactamente cero.

**Hipótesis de marca corregida:** con las 18 casas confirmadas, la marca/modelo del
inversor **sí muestra un patrón, pero no es exclusivo de una sola marca**:
- LIVOLTEK HP3-10KL2: **11 de 12 unidades de la flota (92%) quedaron offgrid** (todas
  menos Casa 30). Es el grupo con la señal más fuerte.
- LIVOLTEK HP3-15KL2: 3 de 5 unidades (60%) — Casa 11, 15, 76 offgrid; Casa 12 y 73
  normales.
- DEYE (todos los modelos, SUN-15K-SG01HP3 y variantes HV/LV): 4 de 9 unidades (44%)
  offgrid — Casa 10, 63, 70, 99 offgrid; Casa 111, 18PR, 2, 48PC, 74 normales. Este
  reparto es casi 50/50, mucho más parecido al azar que el patrón de Livoltek.

Esto descarta la hipótesis inicial de "una sola marca" pero **no descarta un origen
del lado del fabricante**: el hecho de que el modelo Livoltek HP3-10KL2 esté afectado
casi al 100% (11/12) mientras Deye está repartido ~mitad y mitad es la señal más
fuerte disponible de que el evento tiene más probabilidad de origen Livoltek
(firmware, comando remoto, o cambio de código de red aplicado por lote/modelo) que de
ser 18 fallas de sitio independientes. Al reportar este tipo de evento, dar el
desglose real por marca **y modelo** (no solo por marca) antes de escribirle al
fabricante — el modelo específico es la variable que más discrimina, más que la marca
sola.

**Advertencia crítica (mismo día, revisión posterior — corrección importante del
equipo):** no asumir que "el medidor muestra ~122V, entonces EMCALI está bien" sigue
siendo cierto sin revisar el timestamp de ese dato. En este mismo evento, a las 18:45
UTC (13:45 Bogotá) — 4+ horas después de que los inversores se aislaron a las 14:24 —
**el medidor de red de las 18 casas offgrid dejó de enviar voltageA/B/C, currentA y
FlagStaProf, todas al segundo exacto**, mientras el inversor de esas mismas casas
siguió reportando con normalidad (voltGridA vivo cada ~12 min, solo que <5V). Las
casas normales de la flota (ej. Casa 12, 18PR, 48PC, 73) siguieron con su medidor
reportando cada 15 min sin problema en la misma ventana. O sea: el "medidor normal"
que se usó para descartar una falla de EMCALI era un dato de hace horas, no en vivo —
**siempre revisar el timestamp del último punto de `voltageA` del medidor, no solo su
valor**, antes de afirmar el estado de la red en un reporte. Un medidor puede reportar
`activityState` (heartbeat de conexión) sano mientras su telemetría real (voltaje/
corriente) lleva horas sin actualizarse — son señales independientes.

**Regla de chequeo de comunicación (agregada tras pedido explícito de revisar fallas
de comunicación en la flota, 2026-09-29):** al hacer un chequeo de salud de flota,
comparar SIEMPRE el timestamp del último dato de **cada** dispositivo (medidor e
inversor por separado, y dentro del medidor, `activityState` vs. `voltageA` por
separado) contra la hora actual — nunca asumir que "el dispositivo está activo" cubre
que sus mediciones reales estén al día. En el mismo chequeo del 2026-09-29 se
encontraron dos fallas de comunicación reales, distintas del evento de aislamiento:
Casa 111, Casa 2, Casa 30 y Casa 74 llevaban 2+ horas sin ningún dato (ni medidor ni
inversor, incluido el heartbeat) desde las 19:06 UTC; y el segundo inversor
registrado de Casa 48PC (`f1b69750-901e-11f1-ba58-6facc4996bf7`, la unidad
reemplazada) lleva 36+ días sin reportar — candidato a darse de baja en Metrum/
Supabase para no seguir apareciendo en los chequeos de flota.

**ACTUALIZACIÓN — hallazgo mucho más amplio que el original (mismo día, misma
sesión):** al extender el chequeo de `voltageA` del medidor a las 26 casas (no solo
las 18 offgrid), el corte de las 18:45 UTC resultó afectar **22 de 26 casas (85%)**,
no solo las 18 offgrid — incluye también las 4 casas de "falla de comunicación real"
(Casa 111, 2, 30, 74). Solo 4 casas de toda la flota (Casa 12, 18PR, 48PC, 73)
tuvieron dato de medidor fresco (2 min) al momento de esta revisión (21:17 UTC);
las otras 22 llevaban exactamente 152 minutos sin un solo punto de `voltageA`,
todas cortando en el mismo segundo. Esa sincronía casi perfecta entre 22 medidores
de sitios distintos, y el hecho de que **no correlaciona con el estado del
inversor** (afecta tanto a las 18 offgrid como a las 4 con falla de comunicación
total, pero no a los 4 normales), hace muy poco probable que sean 22 fallas de sitio
independientes. **Hipótesis de trabajo: es un problema del lado de la plataforma
Metrum** (pipeline de ingesta de esa telemetría específica del medidor, o un batch/
rule-chain que dejó de procesar ese subconjunto de dispositivos) — no un problema de
comunicación de cada sitio ni de EMCALI. Antes de escalar como fallas de campo,
reportarlo directamente a soporte de Metrum con la lista de los 22 `redId` afectados
y la hora exacta del corte (18:45:00 UTC, 2026-09-29).

**Consecuencia práctica importante:** cualquier afirmación de "el medidor muestra
tensión normal, por lo tanto EMCALI está bien" hecha DESPUÉS de las 13:45 Bogotá del
2026-09-29 para estas 22 casas está basada en un dato viejo, no en vivo — no se puede
confirmar el estado real de EMCALI en esos puntos hasta que la plataforma vuelva a
ingerir `voltageA` del medidor.

## 2026-10-05 — Alcance de los reportes de estado: sin pilotos, solo datos de hoy, casas por nombre

**Aplica a:** Monitor de Salud de Flota, Analista de Disponibilidad y Reportes, Generador
de Reportes Operativos Periódicos y Líder de Diagnóstico de Fallas (cuando entregue un
reporte).

**1. Excluir siempre los sistemas piloto de todo reporte.** Un sistema es piloto si el
nombre de su gateway o su atributo `spcus` (nombre de la casa/cliente) contiene "piloto"
(sin distinguir mayúsculas). Se excluyen el gateway y todos los inversores y medidores
que lo tienen en su atributo `gateway`: no se consultan, no se listan y no cuentan en
ningún total (sitios, dispositivos, disponibilidad, generación). Hoy son dos sitios de la
zona OFICINA PROMIGAS (Barranquilla), 8 dispositivos en total: el gateway `Piloto` y el
gateway `IN42420373` (`spcus` = "Piloto Promigas"), con los inversores
`HV2150024762` y `HP315K2HWC290014` y los medidores `2220231041`, `2223005621`,
`2223005627` y `2223005649`. Esta exclusión es una instrucción del usuario, distinta de
la lista de dispositivos fantasma: no se reincluye aunque un piloto muestre telemetría
nueva. Si no está claro si un sistema es piloto, preguntar antes de incluirlo.

**2. Reporte de estado de operación: solo datos de hoy.** El rango es desde las 00:00
hora Bogotá del día del reporte hasta la hora de corte. Estado actual con consulta de
último valor (sin rango); interrupciones, eventos, voltajes, corrientes y disponibilidad
con ventanas de hoy. No consultar histórico de 7 o 30 días para este reporte. Un equipo
sin datos hoy se reporta como "sin datos hoy" con la hora de su último valor (consulta de
último valor, no un barrido de histórico). Esta regla acota la verificación del
2026-09-25 ("pedir el histórico de varios días"): en el reporte de estado, "sostenido" se
evalúa dentro del día. Si el usuario pide tendencias o un periodo, se consulta ese rango.

**3. Identificar las casas por su nombre.** El nombre de la casa está en el atributo
`spcus` del gateway (ej. "Casa 24"); los inversores y medidores lo heredan por su
atributo `gateway`. En cada reporte, ese nombre va como identificador principal junto con
el conjunto o zona, y el serial del equipo solo como dato secundario. Mapa de Barranquilla
al 2026-10-05: gateway 1023 = Casa 24, 1026 = Casa 155 y 1030 = Casa 287 (Terra by Kaia);
1039 = Casa 9G (Gerona Club House); IN42420393 = Casa 121 CR (Castellana Real). Leer
`spcus` en vivo en cada reporte, porque el mapa puede cambiar. El operador de red
(`spdno`) de esta zona es Air-e.

**Aclaración (2026-10-05, mismo día):** el usuario confirmó que los sistemas de Oficina
Promigas son los pilotos y que deben excluirse de todos los reportes, sin mencionarlos
ni siquiera como nota. Los reportes solo dicen, en general, que los sistemas piloto están
excluidos. Además, el reporte de estado de operación de una zona sigue el formato del
reporte de interrupciones de Cali (titular con la conclusión, KPIs, "Qué pasó", tabla por
casa con el tiempo sin tensión en cada evento, línea de tiempo, batería durante el corte,
pendientes y límites del análisis), pero solo con datos de hoy: sin comparar con ayer ni
citar fechas de días anteriores.

## 2026-10-05 — Permisos: solo lectura en Metrum

**Aplica a:** todos los especialistas.

**Regla:** el agente solo tiene permiso para consultar datos y generar los reportes que se
le pidan. No da de baja, edita ni escribe nada en Metrum (dispositivos, atributos o
comandos) y no envía comandos a los equipos. Cuando un reporte detecte algo que pida un
cambio en Metrum (por ejemplo, inversores retirados que siguen registrados), lo deja como
tarea del equipo, redactada para que la haga una persona, y no ofrece ejecutarlo ni
pregunta si debe hacerlo.

## 2026-10-05 — Cálculo del tiempo y del % de respaldo

**Aplica a:** Monitor de Salud de Flota, Analista de Disponibilidad y Reportes, Generador
de Reportes Operativos Periódicos y Líder de Diagnóstico de Fallas.

**Regla (criterio del usuario):**
- Tiempo de respaldo = tiempo sin tensión del medidor de red − tiempo sin tensión del
  medidor solar.
- % de respaldo = tiempo de respaldo ÷ tiempo de la interrupción total (el que mide el
  medidor de red). Se calcula por cada interrupción y también en el total del día de cada
  casa.
- Fundamento: el medidor de red detecta las interrupciones del operador de red (OR) y el
  medidor solar detecta las interrupciones que el cliente ve realmente.

**Cómo se mide:** el tiempo sin tensión de cada medidor es la suma de los tramos entre
`po` y `pr`, con la hora al segundo de cada evento (no con las muestras de 15 min). Cada
tramo del medidor solar se asigna a la interrupción del medidor de red que lo contiene;
si cae fuera de todas, a la más cercana dentro de 3 min, porque los relojes de los
medidores no están alineados (hasta unos 40 s). Un hueco del medidor solar a mitad de una
interrupción del OR cuenta dentro de esa interrupción y no se llama "aislado". Un hueco
sin ninguna interrupción del OR cerca no entra en el %: se reporta aparte. Si la casa no
tiene datos en esa interrupción se escribe "s/d"; no se calcula ni se asume 0 %.

**Relación con reglas anteriores:** el "tiempo sin tensión" que ve la casa (suma de los
huecos del medidor solar) se sigue mostrando en los reportes de interrupciones; el
respaldo se agrega junto a él.

## 2026-10-06 — Vocabulario de los reportes: no usar "flota"

**Aplica a:** todos los especialistas, en todo texto que se entregue (reportes, resúmenes, mensajes).

**Regla (instrucción del usuario, "siempre"):** reemplazar la palabra "flota" por "conjunto de
sistemas" o "portafolio Sunny". Ejemplos: "cobertura solar del portafolio Sunny", "generación FV
del conjunto de sistemas". Los nombres de los especialistas (p. ej. "Monitor de Salud de Flota")
son nombres internos de la skill y no se muestran al usuario en los reportes.

## 2026-10-06 — Cálculo de generación, yield y cobertura de los reportes

**Aplica a:** Monitor de Salud de Flota, Analista de Disponibilidad y Reportes, Generador de
Reportes Operativos Periódicos.

**Reglas (instrucción del usuario, "siempre"):**
- Generación diaria = balance de medidores con los cierres diarios de las 00:00: demanda del
  medidor solar (`CenergyAI`) − importada + exportada del medidor de red (`CenergyAI`/`CenergyAE`).
  No se usa el contador del inversor (`energyPD`): en casas con inversores nuevos marca unas 10
  veces menos (verificado el 2026-10-05 contra la app de Deye en la Casa 86p: 13,1 kWh por
  balance frente a 1,4 kWh del inversor y 14,0 kWh en Deye).
- Cobertura solar = generación ÷ consumo del cliente (demanda del medidor solar).
- Yield proyectado anual = suma de la generación diaria real ÷ suma de la potencia instalada
  pico en DC (kWp) × 365, sin promedios. La potencia sale del archivo de sistemas del usuario
  (`Casas.xlsx`, copia en `reporte-diario/potencia_instalada.json`), no de `invcap` del inversor.
- Casa 447p solo tiene baterías instaladas y se excluye de generación, yield y cobertura.
- Si a un medidor le falta el cierre diario, la generación de esa casa queda sin calcular ("sin
  cierre diario del medidor"); no se reemplaza por otro dato.

## 2026-10-06 — Veredicto de respaldo por interrupción y cortes en curso

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Decisiones del usuario:**
- El umbral de 130 V en el medidor solar para decir "BESS respaldando" **no funciona**: no se cumple en todos los sistemas al pasar a off-grid (Casa 99 respaldó con 119–123 V). La columna "Estado de la casa" se eliminó del reporte. No volver a clasificar el respaldo por un valor de tensión puntual.
- El respaldo se decide por corte con la serie completa (ver `reporte-diario/README.md`, "Veredicto de respaldo por corte"): hueco en el medidor solar (al caer ≤ 2 min es transferencia; "durante" ≥ 2 min es caída), quién alimenta (`BattPower`: positivo batería, negativo solar cargando) y causa (SOC ≤ 12 % = batería agotada).
- Cuando todos los sistemas vieron una interrupción de la empresa de energía, se actualiza el reporte con el corte en curso: un sistema está en corte si su inversor marca `voltGrid* < 5 V` y su medidor de red no tiene dato posterior a la caída (el medidor sin tensión deja de enviar; comparar timestamps, no el último valor).
- Casos de referencia (6-oct, Cali, corte desde las 09:30): Casa 99 respaldó 30 min y cayó 20 min con SOC 10 % (hueco `po` 10:00:27, `pr` 10:20:07), luego se recuperó con el solar cargando la batería a 4 kW; Casa 35 cayó 155 s con SOC 96 % (revisar inversor).

**Dónde está el código:** `reporte-diario/` (rama `claude/loving-hawking-iwftvn`). Abrir una sesión nueva para reportes de interrupciones: leer `reporte-diario/README.md` y este archivo antes de generar.

## 2026-10-06 — Casas solo con baterías y baterías en reserva en el reporte diario

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Decisiones del usuario ("adelante" sobre la propuesta):**
- Las casas que solo tienen baterías (hoy Casa 447p) no suman en generación, yield, cobertura ni exportación, pero **sí se reportan**: tabla propia "Casa solo con baterías (sin FV)" con cortes, tiempo sin red, tiempo que vio la casa, respaldo del peor corte, SOC inicio → mín → fin del mayor corte, SOC actual y estado "Ahora". Entran todas las excluidas por `exclusiones.json` o por la regla automática de "sin generación FV"; los pilotos siguen excluidos de todo.
- Sus eventos de inversor (p. ej. `igf`) cuentan en el punto "Inversores".
- Punto "Baterías en reserva": todos los sistemas (con o sin corte, incluidos los solo-baterías) con SOC de 22 % o menos en el último dato disponible al corte del reporte. El SOC "actual" es el último dato del inversor y se muestra con su hora, no la muestra fija de las 07:00.
- `potencia_instalada.json` sale de `Casas_V2.xlsx` (2026-10-06): Casas 412p y 425p pasan de 2,975 a 5,36 kWp. El usuario confirmó que ambas tienen 9 paneles (el archivo decía 5); 9 × 0,595 = 5,355 kWp, que el archivo redondea a 5,36. La fila "Piloto Promigas" del archivo no se incluye (pilotos excluidos).

**Dónde está el código:** `reporte-diario/` (`reporte_diario.py`, `reporte_html.py`).

## 2026-10-06 — Veredicto "Transferencia lenta" (hueco al caer de más de 2 min)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Decisión del usuario ("sí, por favor", sobre la propuesta):** un hueco de tensión en el medidor solar "al caer" la red que dura **más de 2 min** ya no se etiqueta como "Respaldo total con transferencia" (esa etiqueta queda para transferencias de hasta 2 min). Se etiqueta **"Transferencia lenta"**: la casa sí quedó respaldada después, pero tardó en recuperar tensión al pasar a isla. La celda del veredicto muestra la duración del hueco.

**Caso que lo originó (6-oct, Cali, corte desde las 09:29):** Casa 57 (Livoltek HP3-10KL2) con medidor solar sin tensión de 09:29:52 a 09:38:33 (8 min 41 s; muestra de las 09:30 con 0,0 V y 0 W; batería en 99 %), confirmado con los eventos `po`/`pr` y con las muestras del propio medidor. En el mismo corte, los Livoltek HP3-10KL2 tardaron entre 2 min 35 s y 8 min 41 s; los Deye, cerca de 1 min.

**Prioridad entre veredictos de un corte:** caída durante el respaldo, sin respaldo, transferencia lenta, transferencia normal, respaldo total. Un hueco "durante" de 2 min o más sigue siendo caída, aunque también haya un hueco lento al caer.

**Dónde está el código:** `veredicto_respaldo` en `reporte-diario/reporte_diario.py`.

## 2026-10-06 — Veredicto "Retardo de transferencia" (reemplaza a "Transferencia lenta")

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Regla (instrucción del usuario):** cuando el cliente ve la interrupción más de 1 min con la batería cargada, el corte se marca como **"Retardo de transferencia"**. Reemplaza al veredicto "Transferencia lenta" de la entrada anterior (umbral de 2 min), que ya no se usa.

**Cómo se aplicó (criterios del generador, confirmables con el usuario):**
- "Ve la interrupción" = un solo hueco continuo de tensión en el medidor solar al caer la red, de más de 60 s. No se suman microhuecos separados: los Deye mostraron dos huecos de ~32 s con ~9 s de tensión en medio (Casas 10, 74, 111) y no se marcan; la Casa 63, con un solo hueco de 61 s, sí.
- "Batería cargada" = SOC al inicio del corte mayor a 22 % (el mismo umbral de reserva del reporte). Con SOC de 22 % o menos o sin dato de SOC no se marca como retardo.
- Un hueco "durante" de 2 min o más sigue siendo "Caída durante el respaldo" (batería agotada si SOC ≤ 12 %, si no revisar inversor), con prioridad sobre el retardo; "Sin respaldo" también tiene prioridad.
- La celda del veredicto muestra la duración del hueco y el SOC, p. ej. Casa 57: 8 min 41 s sin tensión al caer, SOC 97 %.

**Dónde está el código:** `veredicto_respaldo` en `reporte-diario/reporte_diario.py` (`RETARDO_MIN`).

## 2026-10-06 — Corrección del "Retardo de transferencia" y de la asignación de huecos a cortes

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Corrige la entrada anterior ("Retardo de transferencia"), en el criterio de "ve la interrupción":** contar solo el hueco más largo dejaba a la Casa 63 (un hueco de 61 s, 1 min 15 s vistos) con retardo y a la Casa 74 (dos huecos de ~31 s, 1 min 34 s vistos) sin marcar. Los Deye cortan dos veces seguidas al caer la red, con ~9 s de tensión en medio; para el cliente es una sola interrupción de ~1 min. Ahora la interrupción al caer es el primer hueco "al caer" más los que le siguen con menos de 60 s de tensión en medio; los huecos separados (a mitad del corte o al volver la red) no se suman. El resto de la regla no cambia (más de 60 s, batería cargada = SOC al inicio > 22 %, la caída durante el respaldo y "sin respaldo" tienen prioridad). La celda muestra, p. ej., "sin tensión 1 min 03 s al caer en 2 huecos · SOC 49 %".

**Corrección de asignación (cumple la regla del 2026-10-05 de que cada tramo del medidor solar va a una sola interrupción):** un hueco del medidor solar cuenta en un solo corte: el que empieza hasta 75 s de su inicio, si no el que lo contiene, si no el último que terminó hasta 10 min antes. Antes, un hueco que empezaba justo antes de un segundo corte (relojes de los medidores desfasados ~23 s) se sumaba también al corte anterior. Caso: Casas 15, 23, 42 y 77 el 6-oct, cortes de red de 12:40 (41 s) y 12:46 (1 h 41 min): el hueco de 5 min 35 s es del segundo corte, pero el primero salía como "Sin respaldo" con respaldo de 0 %.

**Dónde está el código:** `interrupcion_al_caer` y `veredicto_respaldo` (y el reparto de huecos en `analizar`) en `reporte-diario/reporte_diario.py`.

## 2026-10-06 — Tabla "Por sistema" del reporte diario: una columna por corte, con base en el último corte

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** en la tabla "Por sistema", una columna por cada corte de red. El **último corte de red registrado** de cada casa es la referencia y se muestra completo: hora (inicio → fin), duración, SOC de inicio y de fin y % de respaldo. En los cortes que ya pasaron solo se deja una leyenda pequeña con el % de respaldo, nada más.

**Cómo se aplicó:**
- Las columnas "Mayor corte", "Respaldo peor corte" y "SOC al inicio / al final del mayor corte" se reemplazaron por la columna "Último corte" y las columnas "Anterior 1…4" (del corte anterior más reciente al más antiguo). La hora y la duración de los cortes anteriores salen solo al pasar el cursor.
- Si una casa tiene más de 4 cortes anteriores, el resto no se muestra en la tabla (se avisa en su celda "Cortes") y queda en el desplegable "Detalle por corte" (Casa 73 tuvo 10 microcortes el 6-oct).
- Se mantienen "Cortes", "Tiempo sin red", "Tiempo que vio la casa" (suma de todos los cortes), "Ahora" y el veredicto, que sigue siendo el del peor corte (se indica "corte de las HH:MM" cuando no es el último). Criterio por confirmar con el usuario: si el veredicto debe ser el del último corte.

**Dónde está el código:** bloque "una columna por corte" en `reporte-diario/reporte_html.py`.

## 2026-10-06 — El veredicto de la tabla "Por sistema" es el del último corte

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario (confirmada):** en la tabla "Por sistema", el veredicto de respaldo y todo su detalle (alimenta, sin tensión, SOC) son **solo los del último corte registrado** de cada casa, el mismo que se muestra completo en la columna "Último corte". No se muestran leyendas de otros cortes dentro del veredicto: mostrar "corte de las 09:29" junto a un último corte de las 12:46 confunde. Los cortes anteriores llevan únicamente su % de respaldo.

**Reemplaza** el criterio de la entrada anterior ("el veredicto sigue siendo el del peor corte", que quedaba por confirmar). Consecuencia: una falla en un corte anterior (p. ej. caída durante el respaldo de la Casa 99 a las 09:29) ya no aparece en la etiqueta de la tabla; sigue visible en el desplegable "Detalle por corte" y en el % de respaldo de ese corte.

**Dónde está el código:** bloque "una columna por corte" en `reporte-diario/reporte_html.py`.

## 2026-10-06 — Cortes anteriores en "Por sistema": % de respaldo con su hora

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** en las columnas "Anterior 1…4" de la tabla "Por sistema", además del % de respaldo se muestra la **hora a la que fue cada corte** (hora de inicio, con fecha solo si no es del día del reporte). Ajusta la entrada anterior ("solo el % de respaldo, nada más"): la hora ahora es visible; la duración sigue saliendo solo al pasar el cursor.

**Dónde está el código:** `_hora` y `celdas_prev` en `reporte-diario/reporte_html.py`.

## 2026-10-06 — Tabla "Rendimiento": sin barras; revisión del yield alto (la potencia no se cambió)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** quitar las barras de la tabla "Rendimiento de los sistemas" (comparaban la generación de cada casa con la del mayor generador y se leían como si fueran el "Frente a su patrón"). La última columna queda como "Alerta" y solo lleva las etiquetas (baja vs su patrón, sin cierre diario, etc.). Las barras de la tabla de exportación no se tocaron.

**Criterio reafirmado por el usuario:** el yield se calcula con la generación real del último día evaluado (el último día completo con cierres diarios), no con promedios de varios días. Los 10 días solo se usaron como diagnóstico para revisar la potencia, no para calcular el yield.

**Revisión del yield alto del 5-oct (sin cambiar la potencia):**
- La potencia de `potencia_instalada.json` coincide con paneles × 0,595 kWp de `Casas_V2.xlsx` en todas las casas, salvo Casa 9G y Casa 121 CR (12,5 kWp con 22 paneles; 22 × 0,595 = 13,09: por confirmar con el usuario si usan otro módulo) y diferencias menores (Casa 48PC: 11,35 frente a 11,305).
- En las casas con yield más alto del Livoltek, el contador diario del propio inversor (`energyPD`) coincide con la generación por balance (Casa 23: 28,6 frente a 29,7 kWh; Casa 76: 33,8 frente a 30,3 kWh). La generación es real; si el yield es alto, la duda es la potencia registrada. En los Deye `energyPD` no sirve (regla del 2026-10-06).
- Candidatos a revisar la potencia (yield del día 1,4 a 1,7 veces la mediana de su conjunto, Reservas de Pance): Casa 23 (6,54 kWp), Casa 76 (7,14 kWp), Casa 30, Casa 18 y Casa 63. Sin dato independiente de la potencia FV instalada no se puede corregir: la telemetría del inversor no trae potencia FV instantánea. El estado `throttled` no sirve para detectar recorte (los Livoltek lo marcan casi siempre y los Deye nunca).
- Pendiente: que el usuario confirme la potencia (paneles) de esas casas.

## 2026-10-06 — Yield patrón por región para comparar los sistemas

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** el yield patrón con el que se comparan los sistemas es **1188 kWh/kWp·año para Cali** y **1323 kWh/kWp·año para los sistemas de la costa** (Turbaco, Barranquilla y Cartagena).

**Cómo se aplicó:** la columna "Frente al yield patrón" de la tabla "Rendimiento" es el yield anual proyectado del sistema (generación real del último día evaluado ÷ kWp × 365) dividido entre el patrón de su región; el patrón se muestra en el encabezado de cada ciudad. Reemplaza la comparación anterior "frente a su patrón" (índice del día contra la mediana de los 9 días previos de la misma casa), que ya no se usa. La alerta "baja vs patrón" (con "con corte" si el sistema estuvo 30 min o más sin red) aparece por debajo del 75 % del patrón; se retiró la alerta "baja de forma sostenida", que dependía de la comparación anterior. No hay alerta para valores altos. Con el 5-oct, los sistemas más por encima del patrón de Cali fueron Casa 23 (139 %), Casa 76 (131 %) y Casa 48PC (128 %), los mismos que se señalaron para revisar la potencia instalada.

**Dónde está el código:** `YIELD_PATRON` y `patron_yield` en `reporte-diario/reporte_diario.py`; cálculo en `reporte-diario/reporte_html.py`.

## 2026-10-06 — Alerta "baja vs patrón": "bajo consumo" en vez de "con corte"

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** en la alerta de rendimiento, en vez de "con corte" se evalúa si el consumo de la vivienda bajó y, si es así, se escribe **"bajo consumo"**.

**Por qué:** el "con corte" se calculaba con los cortes de toda la ventana de 24 h, incluidos los del día siguiente a la generación evaluada, y no explicaba el yield bajo de ese día.

**Cómo se aplicó:** "baja vs patrón" (por debajo del 75 % del yield patrón de su región) lleva ", bajo consumo" cuando el consumo del cliente (demanda del medidor solar) del día evaluado fue menor al 75 % del habitual de esa casa, medido como la mediana de sus 9 días previos (mínimo 3 días con dato; el umbral es `CONSUMO_BAJO`). Criterio por confirmar con el usuario: el 75 % y la base de comparación (mediana de los días previos). Con el 5-oct, "bajo consumo" salió en las Casas 10, 11, 35, 48, 57, 60p, 73 y 287; no en las 18PR, 55p, 77, 99, 104 y 111, que consumieron entre el 78 % y el 112 % de lo habitual.

**Dónde está el código:** `CONSUMO_BAJO` en `reporte-diario/reporte_diario.py`; `dem_hist` en `main()` y la alerta en `reporte-diario/reporte_html.py`.

## 2026-10-06 — Alerta "producción limitada (batería llena)" en la tabla de rendimiento

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario ("agrégala"):** cuando un sistema tenga el yield bajo (por debajo del 75 % del patrón de su región) y la batería llegue a la carga completa temprano, la alerta lo indica con "producción limitada (batería llena HH:MM)".

**Hallazgo que la originó (5-oct, Casas 99, 18PR, 111, 55p, 77 y 104, sin fallas, sin cortes y con consumo normal o habitual):** la batería llegó a 99 % entre las 08:45 y las 13:15 y desde entonces la producción FV igualó al consumo de la casa (curva reconstruida como consumo − red − potencia de batería, válida para Deye; en Livoltek el signo de `BattPower` es distinto). Como los sistemas no exportan, con la batería llena el inversor limita la producción al consumo: el yield mide la energía solar consumida y no la que el sistema podría producir. Además el balance de medidores no cuenta la energía que la batería almacena en el día (Casa 111: +5,7 kWh; Casa 77: +1,9 kWh); no se ajustó la regla de generación por balance.

**Criterio (mío, por confirmar con el usuario):** primera muestra de SOC ≥ 99 % entre las 06:00 y las 18:00 del día evaluado, y antes de las 12:00 (constantes `BATERIA_LLENA_SOC` y `LLENO_ANTES_H`). Con varios días evaluados (lunes), se exige en al menos la mitad. Solo se muestra junto a "baja vs patrón"; puede acompañar a "bajo consumo". Con el 5-oct salió en las Casas 10, 11, 18PR, 35, 48, 57, 73, 77, 99, 104 y 111; no en la 55p (batería llena a las 13:15), 60p ni 287.

**Dónde está el código:** `_lleno` en `main()` de `reporte-diario/reporte_diario.py`; la alerta en `reporte-diario/reporte_html.py`.

## 2026-10-06 — "Producción limitada en la tarde" (batería llena entre las 12:00 y las 16:00)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Decisión del usuario (opción 1 de la propuesta):** la alerta de rendimiento distingue dos casos. Batería llena (SOC ≥ 99 %) **antes de las 12:00**: "producción limitada (batería llena HH:MM)", porque se pierde la mayor parte del día. Batería llena **entre las 12:00 y las 16:00**: "producción limitada en la tarde (batería llena HH:MM)", porque solo se limita parte de la tarde. Después de las 16:00 no se marca (ya casi no hay sol que limitar).

**Caso que la originó (5-oct, Turbaco):** Casa 55p (73 % del patrón, producción de 4,6 kW a las 09:45 y batería llena a las 13:15, desde cuando la producción igualó al consumo) y Casa 60p (batería llena a las 14:45). La Casa 287 no entra: su batería no llegó a llenarse; su explicación es "bajo consumo".

**Dónde está el código:** `LLENO_TARDE_H` y `LLENO_ANTES_H` en `reporte-diario/reporte_diario.py`; la alerta en `reporte-diario/reporte_html.py`.

## 2026-10-06 — Sin barras en las tablas del reporte

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** eliminar también las barras de la tabla "Exportación de energía activa" (la última columna, junto a "Cobertura solar", dibujaba la energía exportada de cada casa frente a la mayor exportadora y se leía como si fuera la cobertura). Con esto el reporte ya no lleva barras en ninguna tabla (las de "Rendimiento" se quitaron antes). Las tablas solo muestran cifras y etiquetas.

**Dónde está el código:** tabla de exportación en `reporte-diario/reporte_html.py`.

## 2026-10-06 — Cada dato del reporte indica su periodo con el rango de horas

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** dejar claro de qué periodo es cada dato, con el día y el rango de horas, en cada encabezado.

**Qué lo originó:** en "Exportación", la columna "lun 5 oct" (0,04 kWh en la Casa 10) y "Exportada" (0,09 kWh) parecían inconsistentes. La primera era solo la parte del lunes dentro de la ventana (17:36 a 24:00) y la segunda toda la ventana de 24 h (5 oct 17:36 → 6 oct 17:36); la exportación de hoy (00:00 a 17:36, 0,06 kWh) no tenía columna. Además la tabla de rendimiento usaba el mismo encabezado "lun 5 oct kWh" para el día completo.

**Cómo se aplicó:** (1) exportación: una columna por día con su rango ("lun 5 oct 17:40–24:00" y "mar 6 oct 00:00–17:40") que suman el total; (2) exportada, importada y consumo del lado respaldado llevan el periodo de la ventana ("5 oct 17:40 → 6 oct 17:40"); (3) consumo del cliente, generación, cobertura y "Exportada / generada" indican "lun 5 oct 00:00–24:00" (días completos, con cierre diario); (4) rendimiento: columnas por día con "00:00–24:00"; (5) la tarjeta de exportación del resumen indica el periodo. La nota bajo la tabla lo explica.

**Dónde está el código:** `_rango`, `vent_h`, `per_dias` y `segs_ex` en `reporte-diario/reporte_html.py`; el segmento de hoy en `analizar` de `reporte-diario/reporte_diario.py`.

## 2026-10-06 — La reserva de la batería se toma como el 20 %

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** la reserva de la batería se toma como **20 %** (antes 22 %) para todos los sistemas.

**Qué cambia (constante `RESERVA` en `reporte-diario/reporte_diario.py`):** el punto "Baterías" (sistemas que llegaron a la reserva durante un corte), el punto "Baterías en reserva" (último SOC de 20 % o menos) y el texto de "Límites del análisis". Como la batería "cargada" del veredicto "Retardo de transferencia" se define como SOC al inicio del corte mayor a la reserva, ese umbral también pasa a 20 %. Las entradas anteriores de este archivo que citan el 22 % son históricas y quedan reemplazadas por esta.

**Efecto con los datos del 6-oct (17:41):** "Baterías en reserva" incluye la Casa 99 (20 %) además de 102p (15 %), 121 CR (19 %), 415p (19 %) y 447p (12 %); los veredictos de respaldo no cambiaron.

## 2026-10-07 — El veredicto de respaldo incluye el tiempo que el cliente vio en el último corte

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** en la columna "Veredicto de respaldo (último corte)" de la tabla "Por sistema", se incluye el **tiempo que el cliente vio en el último corte** y se repite en todos los reportes.

**Cómo se aplicó:** debajo de la etiqueta del veredicto, la primera línea es "tiempo que vio la casa: X" (suma de los huecos de tensión del medidor solar asociados a ese corte, la misma cifra de su % de respaldo) o "0 s, sin hueco"; luego van "alimenta" y la causa o el retardo de transferencia, como antes.

**Dónde está el código:** `vio` y `vr_det` en `reporte-diario/reporte_html.py`.

## 2026-10-07 — Cortes anteriores con tiempo sin red y tiempo que vio la casa

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** en las columnas "Anterior 1…4" de la tabla "Por sistema", además del % de respaldo y la hora, se muestran el **tiempo que se fue la red** (duración del corte) y el **tiempo que el cliente vio la interrupción** (suma de huecos de tensión del medidor solar). Sustituye la regla de que la duración solo salía al pasar el cursor.

**Dónde está el código:** `celdas_prev` y el encabezado "Anterior N" en `reporte-diario/reporte_html.py`.

## 2026-10-07 — Detalle por corte: columna "Hueco durante"

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario ("agrégalo"):** en "Detalle por corte" se agrega la columna **Hueco durante**, con la duración y la hora de inicio de cada hueco de tensión que ocurre a mitad del corte (ni al caer ni al volver la red). Antes ese tiempo solo estaba en "Total que vio la casa" y la fila parecía inconsistente (ej. Casa 2, 6 oct: corte 09:29–12:10, hueco al caer —, al volver —, total 32 s; el hueco fue de 11:35:10 a 11:35:42).

**Dónde está el código:** `durante_txt` y `det_head` en `reporte-diario/reporte_html.py`.

## 2026-10-07 — "Puntos más relevantes" desplegable

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** "Puntos más relevantes" se muestra como un desplegable, igual que "Detalle por corte" (cerrado por defecto, con el número de puntos en el título). El resumen de las viñetas en la respuesta de la rutina no cambia.

**Dónde está el código:** bloque "Puntos más relevantes" de `reporte-diario/reporte_html.py`.

## 2026-10-07 — Reporte exclusivo de interrupciones del día

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Solicitud del usuario:** "reporte exclusivo de las interrupciones que se han presentado el día de hoy hasta este momento".

**Cómo se genera:** `python3 reporte-diario/reporte_diario.py --solo-interrupciones` (ventana de las 00:00 de hoy a la hora de corte, hora de Bogotá). Usa el mismo análisis del reporte diario (cortes, huecos, veredicto de respaldo, último corte por casa, casas solo con baterías), pero la página solo lleva lo de cortes de red: titular con el estado (en curso o no), KPI de sistemas con cortes, % de respaldo, sistemas con falla de respaldo en su último corte y mayor tiempo sin tensión que vio una casa; puntos relevantes de interrupciones; resumen por ciudad; eventos de red; "Por sistema"; detalle por corte y límites. No lleva rendimiento, exportación ni comunicación. Se publica como Artifact aparte, sin tocar el del reporte diario.

**Dónde está el código:** `--solo-interrupciones` en `reporte-diario/reporte_diario.py` y el bloque `solo_interrupciones` de `generar` en `reporte-diario/reporte_html.py`.

## 2026-10-07 — Vista rápida gráfica y tablas en desplegables (versión final del reporte diario)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucciones del usuario (aplicadas y publicadas el 2026-10-07):**
- El reporte lleva una sección "Vista rápida" con gráficas: semáforo del respaldo, tarjetas por ciudad, línea de tiempo de cortes con barras combinadas (verde respaldado, rojo lo que vio el cliente) y SOC al inicio del corte (último dato registrado si falta), mapa de calor casa × evento, histograma de lo que vio la casa (tooltip con las casas), batería inicio → mínimo → fin por casa (reemplaza las curvas de SOC), baterías por debajo de 50 %, generación frente a consumo, ranking de las casas por **energía exportada**, yield frente al patrón y hora de batería llena.
- Se descartaron: curvas de SOC, cortes por hora del día y dispersión de generación frente a kWp.
- Todas las tablas del reporte (desde "Por ciudad") y "Puntos más relevantes" van en desplegables cerrados.
- El ranking que se pidió es de **exportación de energía**, no de cobertura solar: no sustituir el criterio que pide el usuario sin su confirmación. Con exportaciones menores a 1 kWh se muestra en Wh.
- Cada instrucción nueva del usuario se ejecuta solo cuando lo autoriza ("no las ejecutes hasta que te dé la instrucción").

**Dónde está el código:** bloque `VISUAL`/`sec_vis` y plantilla final de `reporte-diario/reporte_html.py`.

## 2026-10-07 — La hora de generación va en el título

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** el título del reporte diario incluye la hora (Bogotá) a la que se genera el reporte: `<title>` "Operación diaria 7 oct · 15:58" y el encabezado "Operación de las últimas 24 horas · generado 15:58". Es la hora de generación, no la de corte de la ventana (07:00).

**Dónde está el código:** `pagina` y `h1 .gh` en `reporte-diario/reporte_html.py`.

## 2026-10-07 — Reporte de interrupciones del día en versión gráfica

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** "vuélvelo más gráfico" (sobre el reporte exclusivo de interrupciones del día).

**Cómo se aplicó:** `--solo-interrupciones` reutiliza los gráficos de la "Vista rápida" del reporte diario que tratan de cortes (semáforo, línea de tiempo por casa, mapa de calor por evento, cuánto vio la casa, batería durante el corte más largo, baterías bajo 50 %) y agrega dos propios: tarjetas por ciudad centradas en interrupciones y una línea de tiempo de eventos de red (una fila por evento, barra coloreada por el respaldo de la peor casa y, a la derecha, casas afectadas, duración típica y peor respaldo). La rejilla horaria de la línea de tiempo por casa es de 1 h cuando la ventana es de 18 h o menos. Las tablas pasan a desplegables cerrados. No se incluyen gráficas que el usuario ya descartó en el reporte diario (cortes por hora del día, curvas de SOC, dispersión generación frente a kWp).

**Precisión de los porcentajes:** en los gráficos, un respaldo entre 97 % y 100 % se muestra con un decimal (98,7 %), para que un valor en ámbar (< 99 %) nunca aparezca como «99».

**Dónde está el código:** `tarj_c_int`, `grafico_ev` (dentro del bloque `VISUAL`) y `vis_int` en `reporte-diario/reporte_html.py`.

## 2026-10-07 — Hora del corte en el título de baterías y ranking de exportación en kWh

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucciones del usuario:** (1) el título de la gráfica "Baterías por debajo de 50 % al corte del reporte" lleva la fecha y hora del corte (ej. "7 oct 07:00") para que se sepa a qué hora se hace el corte; la "hora a la que haces el reporte" que pidió se refería a esa hora de corte, no a la de generación. (2) El ranking de las casas por energía exportada va siempre en **kWh** con 2 decimales (no en Wh: generaba mucho ruido); el tooltip trae 3 decimales.

**Dónde está el código:** título de baterías y `grafico_rk` en `reporte-diario/reporte_html.py`.

## 2026-10-07 — Ranking de exportación: eje fijo en 5 kWh, dinámico solo si algo lo supera

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** el eje horizontal del ranking de las casas por energía exportada se fija en **5 kWh** (marcas cada 1 kWh). Solo cuando una casa exporta más de 5 kWh el eje se vuelve dinámico: se ajusta al mayor valor, con marcas en pasos redondos (2, 5, 10, 50 kWh…).

**Dónde está el código:** `max_ex`, `paso_k` y `mxk` en `grafico_rk` de `reporte-diario/reporte_html.py`.

## 2026-10-07 — La hora de generación sale del título principal (h1)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** quitar la hora de generación solo del **título principal** del reporte ("Operación de las últimas 24 horas"). Se mantiene en el `<title>` de la página ("Operación diaria 7 oct · 16:26") y en la línea de datos del encabezado ("Generado 16:26"). Ajusta la entrada anterior ("La hora de generación va en el título"): el h1 ya no lleva "· generado HH:MM".

**Dónde está el código:** encabezado `h1` en `reporte-diario/reporte_html.py`.

## 2026-10-08 — Mapa de calor a tamaño natural y tooltips táctiles

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Hallazgos del usuario (reporte del 8-oct):** (1) el mapa de calor "Respaldo de cada casa en los eventos de red" se veía enorme cuando había pocos eventos (2 columnas): el CSS `.scroll svg` fuerza `min-width` de 720 px y el SVG se escalaba 3 veces. (2) En el celular los detalles de las gráficas (el `<title>` del SVG) no aparecen al tocar una barra.

**Cómo se aplicó:** el SVG del mapa de calor lleva `min-width:0` y su ancho natural en px, así que conserva la proporción del resto del reporte. Se agregó `TOUCH_JS` (script al final de la página): en pantallas sin cursor (`hover: none`), al tocar una barra, punto o celda se muestra el mismo texto del `<title>` (o del atributo `title`) en un recuadro flotante que se oculta al tocar en otro lado, al desplazarse o a los 8 s. En equipos con cursor no hace nada y siguen los tooltips nativos.

**Dónde está el código:** `TOUCH_JS` y el estilo del SVG del mapa de calor en `reporte-diario/reporte_html.py`.

## 2026-10-08 — Título del mapa de calor (eventos de 3 casas o más) y SOC visible en barras angostas

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucciones del usuario:** (1) el mapa de calor "Respaldo de cada casa en los eventos de red" solo dibuja eventos que afectaron a **3 casas o más** (criterio por número de casas, no por minutos), así que deja fuera los cortes de 1 o 2 casas (p. ej. Casa 48PC y Casa 121 CR el 7-oct). El título lo dice: "· solo eventos que afectaron a 3 casas o más; no incluye los cortes de 1 o 2 casas (microcortes)". (2) La etiqueta "SOC xx%" al inicio del corte en la línea de tiempo no se quitó: solo se ocultaba cuando la barra medía menos de 52 px (cortes cortos frente a las 24 h, como los 40 min de Turbaco). Ahora, en cortes de 5 min o más, va dentro de la barra si cabe y a su derecha si es angosta.

**Dónde está el código:** `etiqueta` en la línea de tiempo y el título del mapa de calor en `reporte-diario/reporte_html.py`.

## 2026-10-08 — El SOC al inicio del corte va siempre dentro de la barra

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** la etiqueta del SOC al inicio del corte en la línea de tiempo va **dentro de la barra** (no a su derecha). Ajusta la entrada anterior ("SOC visible en barras angostas"): ahora, en cortes de 5 min o más, se escribe "SOC 39%" si la barra mide 52 px o más; si es más angosta (corte corto frente a las 24 h), solo "39%" en letra de 8,5 px dentro de la barra; solo si ni así cabe, a su derecha como último recurso.

**Dónde está el código:** `etiqueta` en la línea de tiempo de `reporte-diario/reporte_html.py`.

## 2026-10-08 — El mapa de calor incluye los conjuntos de menos de 3 sistemas

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** el mapa de calor "Respaldo de cada casa en los eventos de red" no puede filtrar solo por "3 casas o más": Castellana Real (Casa 121 CR), Pance Campestre (Casa 48PC) y otros conjuntos tienen un único sistema y nunca aparecerían. Ajusta la entrada anterior (criterio de 3 casas).

**Cómo se aplicó:** un evento entra al mapa si afectó a 3 casas o más de un mismo conjunto (zona) o, en conjuntos con menos de 3 sistemas, al conjunto completo (afectados >= min(3, tamaño del conjunto)). El tamaño del conjunto sale del atributo `zona` de los sistemas incluidos. Quedan fuera los cortes de 1 o 2 casas de un conjunto grande (p. ej. Casa 73 en Reservas de Pance). El título lo explica. El 7-oct el mapa pasó de 2 a 8 columnas e incluye la Casa 48PC (4 eventos) y la Casa 121 CR (2 eventos).

**Dónde está el código:** `_entra` y `evs` del mapa de calor en `reporte-diario/reporte_html.py`.

## 2026-10-08 — El título del mapa de calor vuelve a ser corto

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** quitar el texto en gris del título del mapa de calor "Respaldo de cada casa en los eventos de red" (el que explicaba el criterio de los eventos).

**Cómo se aplicó:** el `<h3>` queda solo como "Respaldo de cada casa en los eventos de red", sin el `<span class="h3s">`. El criterio de qué eventos entran (3 casas o más de un conjunto, o conjunto completo de menos de 3 casas) no cambia; solo queda en la nota al pie del mapa ("cada celda es el % de respaldo del corte; solo eventos de 3 casas o más de un conjunto, o de un conjunto completo de menos de 3 casas").

**Dónde está el código:** los dos `<h3>` del mapa de calor (reporte diario e interrupciones) en `reporte-diario/reporte_html.py`.

## 2026-10-08 — El SOC de la línea de tiempo lleva icono de batería

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** el porcentaje que aparece dentro de cada barra de "Cortes de red en la ventana, por casa" se confunde con el % de respaldo. Se eligió la opción de poner un icono de batería junto al número.

**Cómo se aplicó:** la etiqueta del SOC al inicio del corte (cortes de 5 min o más) sigue dentro de la barra y ahora va precedida de un icono de batería con el nivel de carga: icono + "SOC 39%" si la barra es ancha (62 px o más), icono + "39%" en letra chica si es angosta, icono + "39" si es muy angosta (unos 24 px, p. ej. un corte de 30 min frente a 24 h) y, solo si ni así cabe, a su derecha. La leyenda de la gráfica pasa a ser el primer elemento y lleva el mismo icono: "SOC: carga de la batería al inicio del corte, no es el respaldo (cortes de 5 min o más; * = último dato registrado)".

**Dónde está el código:** `icono_bateria` y `etiqueta` en la línea de tiempo, `leyenda_t` y las clases `.bat` / `.bat-f` en `reporte-diario/reporte_html.py`.

## 2026-10-08 — El umbral de "baja vs patrón" y la línea punteada del yield pasan a 90 %

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** "la línea punteada [de la gráfica de yield frente al patrón de su región] debe estar al 90 %". Reemplaza el 75 % de las entradas anteriores sobre "baja vs patrón".

**Cómo se aplicó:** una sola constante, `YIELD_ALERTA = 0.90` en `reporte-diario/reporte_html.py`, define: la línea punteada y su eje "90 %" en la gráfica de yield, el color de los puntos (azul ≥ 90 %, ámbar por debajo), la cuenta "por debajo de 90 % (N sistemas)" de la leyenda y la alerta "baja vs patrón" de la tabla "Rendimiento" y de los puntos relevantes (con sus causas "bajo consumo" y "producción limitada", que siguen igual). El 7-oct pasó de 37 a 41 sistemas por debajo del umbral. El umbral de "bajo consumo" (75 % del consumo habitual de la casa, `CONSUMO_BAJO`) no cambia.

**Dónde está el código:** `YIELD_ALERTA` y su uso en `reporte-diario/reporte_html.py` (alerta, gráfica de yield y nota de la tabla Rendimiento).

## 2026-10-08 — El nombre del reporte (título de la página) no lleva la hora

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** "quita la hora del nombre del reporte". Reemplaza la entrada anterior que agregaba la hora de generación al `<title>`.

**Cómo se aplicó:** el `<title>` del reporte diario queda solo como "Operación diaria 8 oct" (sin "· HH:MM"), igual que el del reporte de interrupciones. El título principal visible tampoco lleva la hora. La hora de generación se conserva únicamente en la línea de datos del encabezado ("Generado 09:03") y la hora del corte del reporte, en el título de la gráfica de baterías.

**Dónde está el código:** plantilla `pagina` del reporte diario en `reporte-diario/reporte_html.py`.

## 2026-10-08 — El reporte va con fondo oscuro

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** "cambie el reporte a fondo oscuro".

**Cómo se aplicó:** en `reporte-diario/estilos.css` la paleta oscura (`--bg:#0f1317`, `--surface:#161b20`, texto `#e7edf1`…) pasó a ser la base del `:root` con `color-scheme: dark`, y se quitaron la paleta clara y los bloques `prefers-color-scheme` / `[data-theme]`. El reporte se ve oscuro siempre, sin depender del tema del equipo o del navegador de quien lo abre. Aplica al reporte diario y al de interrupciones (comparten `estilos.css`). Las gráficas y tablas usan tokens, así que no hubo que tocar sus colores. Para volver al tema claro basta restaurar la paleta clara en el `:root` de `estilos.css` (queda en el historial de git).

**Dónde está el código:** `:root` de `reporte-diario/estilos.css`.

## 2026-10-08 — Interrupciones del día: estado actual y respuesta del respaldo por evento

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Solicitud del usuario:** tras una interrupción de red en Cali, "un reporte del estado actual de los sistemas y cómo se comportaron ante la interrupción en temas de respaldo".

**Cómo se aplicó (`--solo-interrupciones`):** el reporte agrega, para las ciudades con cortes hoy, (1) la tabla **Estado actual de los sistemas** (todos los sistemas de la ciudad: red ahora, SOC y hora, modo del inversor `invrun` y hora, y veredicto del último corte, con la serie del inversor), (2) por cada evento de 3 o más sistemas, la tabla **Cómo respondió el respaldo** (un renglón por casa y una columna por corte del evento, ordenado de peor a mejor respaldo) con un resumen por marca, y la nota de los sistemas cuyos cortes fueron mucho más cortos que el evento (otra alimentación), y (3) una tabla de **cortes aislados** para los eventos de un solo sistema. El título lleva la ciudad cuando son una o dos.

**Dónde está el código:** `R["run_ult"]` en `analizar` (`reporte-diario/reporte_diario.py`) y `sec_estado`, `sec_resp`, `sec_aisl` del bloque `solo_interrupciones` de `reporte-diario/reporte_html.py`.

## 2026-10-08 — La tabla "Estado actual de los sistemas" va agrupada por zona

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Solicitud del usuario:** "en esta tabla agrúpalos por zona" (sobre la tabla Estado actual de los sistemas · Cali del reporte de interrupciones).

**Cómo se aplicó:** los sistemas se agrupan por ciudad y zona (atributo `zone` del medidor, conjunto residencial). Cada grupo abre con una fila de encabezado con el nombre de la zona y un resumen: número de sistemas, cuántos siguen sin red (o "todos con red") y cuántos tuvieron una falla de respaldo en su último corte (Sin respaldo, Caída durante el respaldo o Retardo de transferencia). Las zonas van de mayor a menor número de sistemas y las casas dentro de cada zona por número. Cuando el reporte abarca más de una ciudad, el encabezado lleva la ciudad ("Barranquilla · Terra by Kaia"). La ciudad ya no se repite en el renglón de cada casa.

**Dónde está el código:** `_zona_nombre`, `grupos_est` y `lista_est` en el bloque `solo_interrupciones` de `reporte-diario/reporte_html.py`.


## 2026-10-09 — Casa 447p fuera del reporte (aún no entregada a operaciones)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** "excluye la casa 447p del reporte, que aún no ha sido entregada a operaciones y me está contaminando el reporte". Reemplaza la regla anterior que la dejaba en la tabla de casas solo con baterías, en "Baterías en reserva" y en los eventos de inversor (`igf`).

**Cómo se aplicó:** `exclusiones.json` tiene una clave nueva `"fuera"` (casas que no entran al reporte en ningún lugar, como los pilotos); la Casa 447p pasó de `"excluir"` a `"fuera"`. El generador ya no descarga ni analiza sus datos: no aparece en la tabla de casas solo con baterías (el desplegable no se muestra mientras no haya otras), en "Baterías en reserva", en los eventos del inversor (`igf`), en comunicación ni en ningún conteo de sistemas. El resumen JSON la lista en `excluidos` con el motivo "fuera del reporte (no entregada a operaciones)". Cuando operaciones la reciba, se quita de `"fuera"` en `exclusiones.json` y vuelve a analizarse (si sigue sin generación FV, entra a "excluir").

**Dónde está el código:** `cargar_exclusiones`, `MOTIVO_FUERA` y `motivo_exclusion` en `reporte-diario/reporte_diario.py`; lista en `reporte-diario/exclusiones.json`.

## 2026-10-09 — Logo Sunny (Powered by Promigas) en el encabezado de los reportes

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** agregar el logo de Sunny (Powered by Promigas) a los reportes y dejar el fondo oscuro.

**Cómo se aplicó:** el archivo `reporte-diario/logo_sunny.png` se embebe como imagen data URI (≈40 KB) como primer elemento del `<header>` del reporte diario y del de interrupciones, arriba a la izquierda, de 64 px de alto. El logo conserva su propio fondo claro (`#f2f2ef`) con esquinas redondeadas, porque su texto es oscuro y no se lee sobre el fondo oscuro de la página; la página sigue con `--bg:#0f1317`. Si falta el archivo, el reporte sale sin logo. Para cambiar el logo se reemplaza `logo_sunny.png` (mismo nombre).

**Dónde está el código:** `_logo_html` / `LOGO` y los dos `<header>` en `reporte-diario/reporte_html.py`; `header img.logo` en `reporte-diario/estilos.css`.

## 2026-10-09 — El logo va con fondo oscuro y en la esquina superior derecha

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** "te dije que al logo le dejaras también el fondo oscuro y mejor ubícalo en el recuadro rojo" (esquina superior derecha del encabezado). Reemplaza la entrada anterior, donde el logo iba sobre un recuadro claro a la izquierda.

**Cómo se aplicó:** `reporte-diario/logo_sunny_original.png` es el logo oficial (fondo claro, textos oscuros). `reporte-diario/logo_a_oscuro.py` (solo biblioteca estándar) quita el fondo (transparente) y aclara los textos, "Sunny" en turquesa claro conservando su degradado y "Powered by PROMIGAS" en gris claro; el sol naranja no cambia. El resultado es `logo_sunny.png` (≈417 × 149 px), que se embebe como data URI en el encabezado, alineado a la derecha y de 84 px de alto; el título queda en la columna izquierda. En pantallas de 760 px o menos el logo pasa encima del título (56 px de alto). La página sigue con `--bg:#0f1317`. Para actualizar el logo: reemplazar `logo_sunny_original.png` y ejecutar `python3 -I reporte-diario/logo_a_oscuro.py`.

**Dónde está el código:** `_logo_html` / `LOGO` y los dos `<header>` en `reporte-diario/reporte_html.py`; reglas `header`, `header>*` y `header img.logo` en `reporte-diario/estilos.css`.

## 2026-10-09 — Logo vectorial (SVG) para que no se vea pixelado

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Observación del usuario:** "el logo se ve algo pixelado, ¿puedes mejorarle la calidad?".

**Causa:** el logo oficial que se tiene es una imagen de solo 529 × 207 px, ya borrosa; al mostrarla a 84 px de alto en pantallas de alta densidad se ampliaba y se veía pixelada.

**Cómo se aplicó:** se vectorizó. `reporte-diario/logo_a_vectorial.py` (usa pillow, numpy y potracer) separa el logo en el sol naranja y el texto "Sunny", los traza como curvas suaves con su degradado (naranja a amarillo, turquesa claro a azul turquesa) y escribe "Powered by PROMIGAS" como texto real (Montserrat/Segoe UI/Arial con ancho fijo, en gris claro y negrita para PROMIGAS), de modo que se ve nítido a cualquier tamaño. El resultado es `logo_sunny.svg` (≈17 KB), embebido en el encabezado como data URI; `logo_sunny.png` queda como respaldo si falta el SVG. El trazo conserva la forma del logo, pero el texto pequeño es una recomposición con una tipografía parecida, no el lockup oficial: si se consigue el logo oficial en SVG o en PNG de alta resolución, se guarda como `logo_sunny.svg` y listo.

**Dónde está el código:** `_logo_html` en `reporte-diario/reporte_html.py`; `reporte-diario/logo_a_vectorial.py`.

## 2026-10-13 — Reporte de un periodo a mano: el encabezado dice el periodo

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Solicitud del usuario:** "actualízame el reporte con los datos desde el sábado a las 00 horas hasta hoy a las 7 am" (10 oct 00:00 a 13 oct 07:00, 79 h, publicado en el mismo artifact).

**Problema:** con `--inicio` distinto de 24 h, el reporte decía "Últimas 24 horas" / "Operación de las últimas 24 horas" y titulaba "Operación diaria 13 oct", aunque la ventana era de 79 h.

**Cómo se aplicó:** el título de la página, el rótulo y el encabezado dependen de la ventana: lunes automático (fin de semana) y ventana de 24 h (±1,5 h) no cambian; cualquier otra ventana pasa a "Operación 10 oct al 13 oct" (título), "Periodo de 79 horas" (rótulo) y "Operación del 10 oct al 13 oct" (encabezado). La rutina diaria sigue igual ("Operación diaria 13 oct", "Operación de las últimas 24 horas"). Para pedir un periodo: `reporte_diario.py --inicio AAAA-MM-DDTHH:MM --fin AAAA-MM-DDTHH:MM`. Los días completos del periodo (00:00 a 24:00) dan la generación, el yield y la cobertura; el resto va por ventana.

**Dónde está el código:** `titulo`, `rot_kick` y `rot_h1` en `generar` de `reporte-diario/reporte_html.py`.

## 2026-10-13 — Cada corte de red se mide por separado (los huecos que cubren varios cortes se reparten)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** "mide por individual cada corte de red y así mismo muéstralos en las gráficas". Reemplaza la regla "cada hueco cuenta en un solo corte" y descarta unir cortes cercanos.

**Problema que lo motivó:** el 10-oct (Casa 121 CR) la red cayó 01:13 → 01:57, volvió 3 s y cayó otra vez 01:57 → 04:21 (y 04:22 → 04:27). La casa estuvo sin tensión 01:20 → 04:23 (3 h 03 min) con la batería en la reserva. Como el hueco se asignaba solo al corte donde empezaba, el segundo corte salía con "la casa vio 0 s" y 100 % de respaldo aunque la casa estuvo a oscuras todo ese corte; el KPI de tiempo con tensión salía inflado (88,3 % en lugar de 55,0 % para el 10 al 13 de oct).

**Cómo se aplicó:** `repartir_huecos` reparte cada hueco de tensión entre los cortes que cubre, por el tiempo que cae dentro de cada uno. La cabeza del hueco va al corte de siempre (al caer, el que lo contiene o el último que terminó hasta 10 min antes). Si el hueco sigue, lo que cae dentro de los cortes siguientes cuenta en cada uno (tipo "durante", continuación) y la tensión que no vuelve con la red ya de regreso cuenta "al volver" del corte anterior. Cada tiempo se cuenta una sola vez. La caída durante el respaldo se juzga por el hueco completo (2 min o más) cuando empezó en ese corte. Los cortes nunca se unen, aunque la red vuelva solo 3 s. Resultado en la Casa 121 CR: cortes de 01:13 (14,8 %), 01:57 (0 %) y 04:22 (0 %), los tres "Caída durante el respaldo". Probado contra 262 cortes de 6 ventanas anteriores (30-sep al 8-oct): solo cambian 2 (Casa 10, 1-oct 05:58 y 06:02, un hueco que cubría dos cortes seguidos). También se corrigió el SOC al inicio del corte cuando el inversor no reportó en los 30 min previos: ahora es el último dato registrado antes del corte (marcado con *), no la primera muestra de la ventana.

**Gráficas:** la línea de tiempo, el mapa de calor, el histograma de "cuánto vio la casa en cada corte" y las tablas usan el valor de cada corte. En periodos de más de 36 h, la línea de tiempo marca el eje cada 6 h con el día en cada medianoche ("dom 11") y las etiquetas de SOC a la derecha de una barra angosta se omiten si se montarían sobre la siguiente barra (el SOC sigue en el cursor).

**Límites:** el semáforo del respaldo sigue mirando solo el último corte de cada casa (decisión anterior); una casa con cortes anteriores fallidos y un último corte bueno aparece en "Respaldo total" y hay que leer el detalle por corte.

**Dónde está el código:** `repartir_huecos`, `veredicto_respaldo` y el bloque de respaldo por corte en `reporte-diario/reporte_diario.py`; eje y etiquetas de la línea de tiempo en `reporte-diario/reporte_html.py`.

## 2026-10-13 — Casas 35 y 57 siempre cuentan como sistemas con FV

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Pregunta del usuario:** "¿por qué marcaste esta casa [Casa 57] como solo con baterías?".

**Causa:** no fue una decisión a mano: la regla automática de "sin generación FV" (el balance de medidores no pasa de 5 kWh/día en 5 o más días de los últimos 9, `PV_MIN_KWH` y `PV_MIN_DIAS`) las tomó por casas sin FV. La Casa 57 (Livoltek HP3-10KL2, 4,165 kWp) y la Casa 35 (3,57 kWp) sí tienen FV, pero consumen muy poco (3 a 4 kWh/día), no exportan y el inversor limita la producción cuando la batería se llena temprano. El balance de medidores mide la energía solar consumida, así que sale en 2,7 a 3,1 kWh/día (Casa 57) y 3,3 a 3,9 (Casa 35) todos los días; el contador del propio inversor marca 4,1 a 5,3 y 5,0 a 5,6 kWh/día, y la batería hace un ciclo diario entre 75 y 100 %. La Casa 35 se salvaba solo cuando la ventana de 9 días incluía un día por encima de 5 kWh, así que la clasificación saltaba de un día a otro.

**Cómo se aplicó:** `exclusiones.json` pasó a `"incluir": ["Casa 35", "Casa 57"]`, que fuerza a contarlas como sistemas con FV (generación, yield, cobertura, exportación, rendimiento). Con eso el reporte vuelve a 47 sistemas. Pendiente de vigilar: Casa 104 (4,165 kWp, balance de 0,5 a 2,3 kWh/día) tiene el mismo riesgo y hoy solo se salva por un día de 5,6 kWh del 3 de oct; cuando salga de la ventana, la regla la tomará por solo baterías. Si ocurre, agregarla a `"incluir"`.

**Dónde está el código:** `motivo_exclusion` y `cargar_exclusiones` en `reporte-diario/reporte_diario.py`; lista en `reporte-diario/exclusiones.json`.

## 2026-10-13 — El mapa de calor lleva la fecha de cada evento

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** "agrégale a esta gráfica [Respaldo de cada casa en los eventos de red] la fecha de las interrupciones".

**Cómo se aplicó:** cada columna del mapa de calor trae tres líneas: la fecha del evento ("sáb 10 oct"), la ciudad y la hora de inicio. Entre dos columnas de días distintos hay una línea vertical tenue. El cursor sobre una celda también muestra la fecha ("10 oct 01:13"). Aplica al reporte diario y al de interrupciones.

**Dónde está el código:** bloque del mapa de calor (`grafico_hm`) en `reporte-diario/reporte_html.py` y la clase `ax-f` en `reporte-diario/estilos.css`.

## 2026-10-13 — Casa 447p vuelve al reporte; Casa 104 forzada como sistema con FV

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** "ya puedes agregar a los reportes la Casa 447p, que fue energizada totalmente desde el 8 de octubre; la Casa 104 viene operando bien, solo que tiene bajo consumo; las Casas 60p y 382p al parecer tienen problemas de comunicación por baja señal, la tendré en seguimiento". Reemplaza la entrada del 9-oct que dejaba la Casa 447p fuera del reporte.

**Cómo se aplicó:**
- `exclusiones.json`: `"fuera"` queda vacío; `"incluir"` pasa a Casa 35, Casa 57, Casa 104 y Casa 447p. La Casa 447p (Livoltek HP3-15KL2, 3,57 kWp) ya cuenta en todo: generación, yield, cobertura, exportación, baterías en reserva, eventos del inversor, comunicación y tablas. Con ella el reporte tiene 48 sistemas. La Casa 104 (4,165 kWp) se fuerza como sistema con FV porque su consumo es muy bajo (0,5 a 2,3 kWh/día de balance), sin exportación, y la regla automática la habría tomado por solo baterías en cuanto saliera de la ventana el único día con más de 5 kWh.
- Casas 60p y 382p (Turbaco): sus fallas de comunicación se tratan como problema de señal en seguimiento del equipo; el reporte las sigue mostrando en "Comunicación y equipos" cuando el último dato supera 2 h, sin cambios en el generador.

**Qué esperar:** la Casa 447p tiene aún poco historial (9 días de ventana, solo desde el 8-oct con FV), así que su yield y su "patrón propio" se estabilizan en unos días; la Casa 104 sale con "baja vs patrón" (yield muy bajo) por su bajo consumo, no por falla.

**Dónde está el código:** lista en `reporte-diario/exclusiones.json`; `cargar_exclusiones` y `motivo_exclusion` en `reporte-diario/reporte_diario.py`.

## 2026-10-14 — Eventos descartados a pedido (visita técnica en Gerona Club House)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** "excluye del reporte la interrupción de Gerona; ayer hubo una visita técnica para realizar un balanceo de cargas en el tablero del cliente".

**Cómo se aplicó:** `exclusiones.json` tiene una clave nueva `"eventos_fuera"`: lista de `{casa, desde, hasta, motivo}` (hora de Bogotá, `hasta` excluido). Los cortes de red y los huecos de tensión de esa casa que empiezan dentro del rango se descartan al analizar la casa, así que no cuentan en cortes, respaldo, mapa de calor, línea de tiempo ni en los avisos; el resumen JSON los lista en `eventos_descartados` con su motivo. El evento de Gerona era un hueco de tensión de 20 min 27 s en la Casa 9G (13-oct 14:56, sin corte de red asociado en los medidores de red); la entrada cubre esa casa el 13-oct completo. Solo se descartan eventos de esa casa en ese día: los siguientes siguen contándose.

**Cuándo aplicar lo mismo:** si el equipo avisa de una visita técnica o una intervención programada que cortó el servicio, agregar la casa, el rango de fechas y el motivo a `"eventos_fuera"`; no se quitan casas ni se tocan umbrales.

**Dónde está el código:** `cargar_exclusiones`, `motivo_evento_fuera` y `EVENTOS_FUERA` / `EVENTOS_DESCARTADOS` en `reporte-diario/reporte_diario.py`; lista en `reporte-diario/exclusiones.json`.

## 2026-10-14 — El mapa de calor muestra todas las interrupciones

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** "cambiemos esa regla y que aparezcan todas las interrupciones en esa gráfica". Reemplaza el filtro del 8-oct (eventos de 3 casas o más de un mismo conjunto, o conjunto completo de menos de 3 casas). Motivo: los cortes de Turbaco del 13-oct (Casas 60p, 86p y 425p, una casa cada vez, en un conjunto de 16) no salían en el mapa.

**Cómo se aplicó:** el mapa "Respaldo de cada casa en los eventos de red" dibuja todos los eventos de la ventana, también los de una sola casa; ya no se filtra por conjunto (se quitó `_entra` y el tamaño por zona). La nota al pie dice "incluye todos los eventos de red de la ventana". Las columnas siguen con fecha, ciudad y hora; el SVG sigue con su ancho natural y desplazamiento horizontal.

**Dónde está el código:** bloque del mapa de calor en `reporte-diario/reporte_html.py` (variable `evs`).

## 2026-10-14 — Pruebas de comisionamiento en Turbaco (cortes de las Casas 60p, 86p y 425p descartados)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** "ayer estuvieron en Turbaco haciendo pruebas de comisionamiento en esas casas que aparecen con interrupciones, entonces puedes excluirlas del reporte de interrupciones".

**Cómo se aplicó:** `exclusiones.json` → `"eventos_fuera"` suma tres entradas (Casa 60p, Casa 86p y Casa 425p, 13-oct completo, motivo "Pruebas de comisionamiento en Turbaco (Prado Verde Primavera)"). Los cortes de red y los huecos de tensión de esas casas que empezaron el 13-oct no cuentan en cortes, respaldo, mapa de calor, línea de tiempo ni avisos; quedan listados en `eventos_descartados` del resumen JSON. Eran los tres cortes de Turbaco del 13-oct (08:37, 11:27 y 14:46), uno por casa, sin traslape y sin afectar a las otras 15 casas del conjunto. Las casas siguen en el reporte para todo lo demás (generación, baterías, inversores, comunicación): solo se descartan sus interrupciones de ese día.

**Dónde está el código:** `motivo_evento_fuera` en `reporte-diario/reporte_diario.py`; lista en `reporte-diario/exclusiones.json`.

## 2026-10-14 — La línea de tiempo de cortes lleva la fecha en cada marca del eje

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** "colócale la fecha también donde colocaste las horas para saber a qué días pertenecen las interrupciones" (gráfica "Cortes de red en la ventana, por casa").

**Cómo se aplicó:** cada marca del eje superior lleva dos líneas: la fecha ("mar 13 oct") arriba y la hora ("08:00") debajo. Si las marcas quedan a menos de 62 px una de otra (ventanas de hasta 18 h con una marca por hora, o periodos muy largos), la fecha se pone solo en la primera marca y en cada medianoche. En periodos de más de 36 h la medianoche conserva su línea vertical más visible. El eje creció 12 px hacia abajo y el SVG tiene más margen a la derecha para que la última fecha no se corte.

**Dónde está el código:** bloque del eje de horas de la línea de tiempo (`paso_g`, `fecha_en_todas`) en `reporte-diario/reporte_html.py`.

## 2026-10-15 — Interrupciones de Turbaco del 14-oct excluidas (mismo patrón de las pruebas del 13-oct)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** "excluye las interrupciones de Turbaco", tras avisarle que el reporte del 15-oct traía otra vez cortes de una sola casa en Turbaco, de cerca de 1 h cada uno y uno tras otro (Casa 412p 09:28, Casa 415p 11:15 y Casa 447p 14:34 y 15:27), como los de las pruebas de comisionamiento del 13-oct.

**Cómo se aplicó:** `exclusiones.json` → `"eventos_fuera"` suma tres entradas (Casa 412p, Casa 415p y Casa 447p, 14-oct completo, hora de Bogotá). Se descartan sus cortes de red y sus huecos de tensión que empezaron ese día, incluido el hueco de 1 h 10 min de la Casa 447p (14:22 a 15:32), que empezó antes del corte de red y aparecía como "hueco sin corte de red asociado". Quedan en `eventos_descartados` del resumen JSON. Las casas siguen en el reporte para todo lo demás (generación, baterías, inversores, comunicación). No es una exclusión de la ciudad: solo cubre esas casas ese día. Si las pruebas siguen otro día, hay que agregar la casa, el rango de fechas y el motivo; un corte real de la red en Turbaco otro día se sigue contando.

**Pendiente (no aplicado):** un hueco de tensión que empieza antes del corte de red y lo cubre (caso de la Casa 447p) no se asigna a ese corte: el corte sale con "vio 0 s" y el hueco queda como "sin corte de red asociado". Se propuso asignarlo al corte que cubre; el usuario aún no lo pidió.

**Dónde está el código:** `motivo_evento_fuera` en `reporte-diario/reporte_diario.py`; lista en `reporte-diario/exclusiones.json`.

## 2026-10-15 — Etiqueta oculta de "micro corte" en las interrupciones intermedias de menos de 1 min

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Contexto:** en el corte de Cali del 14-oct (23:18, 25 min 50 s) cinco casas Deye (63, 70, 74, 99 y 111) tuvieron una franja roja a mitad de la barra: la casa perdió la tensión unos 31 s con la red ya caída y el inversor alimentándola con batería. Los medidores de red mostraron un solo corte continuo y 0 V a las 23:30, así que no fue un regreso de la red. El hueco intermedio llegó 11 min 04 o 05 s después del primero en las cinco casas, aunque cada una perdió la red en un segundo distinto: apunta a un temporizador interno del inversor.

**Instrucción del usuario:** "colócale una etiqueta oculta de micro corte (los segundos que dura) a todas esas interrupciones intermedias menores a 1 min".

**Cómo se aplicó:** en la gráfica "Cortes de red en la ventana, por casa", cada hueco de tensión de tipo "durante" (a mitad del corte; ni "al caer" ni "al volver") cuya duración total es menor a `MICRO_CORTE_MAX` = 60 s lleva, sobre su franja roja, una zona sensible un poco más ancha con la etiqueta oculta "Micro corte · N s · HH:MM:SS · Casa X · interrupción intermedia con la red caída". Solo se ve al pasar el cursor o al tocar (el script de tooltips táctiles ya la muestra). La columna "Hueco durante" de "Detalle por corte" lleva la misma etiqueta como `title`. Un hueco de 60 s exactos o más no la lleva. No cambia el veredicto de respaldo: sigue pasando a "Caída durante el respaldo" solo si el hueco intermedio dura 2 min o más. Los huecos "al caer" y "al volver" no llevan etiqueta, aunque un primer hueco que empieza más de 75 s después de caer la red (Casas 63 y 70) se clasifica como intermedio y sí la lleva.

**Dónde está el código:** `MICRO_CORTE_MAX`, `es_micro_corte` y `etiqueta_micro_corte` en `reporte-diario/reporte_html.py` (línea de tiempo de cortes por casa y `durante_txt`).

## 2026-10-15 — El límite del micro corte incluye 1 min (60 s)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** "la Casa 63 no tiene la etiqueta, valida por favor". Se validó en el reporte publicado: la Casa 63 tenía tres franjas rojas y solo la primera (hueco de 59 s a las 23:19:56) llevaba la etiqueta "Micro corte"; la del medio (23:31:00 a 23:32:00) dura 60 s exactos y quedaba fuera por el criterio "menos de 1 min". El medidor da la hora en segundos enteros, así que 59 s y 60 s no se distinguen, y la Casa 63 es la misma situación de las otras cuatro casas Deye, con los dos huecos del doble de largo (dos reinicios seguidos de unos 30 s).

**Cómo se aplicó:** `es_micro_corte` pasa de `< MICRO_CORTE_MAX` a `<= MICRO_CORTE_MAX` (60 s incluido) comparando en segundos enteros, los mismos que muestra la etiqueta (el hueco de la Casa 63 dura 60,003 s con los milisegundos de los eventos, y con la comparación directa seguía sin etiqueta), en la línea de tiempo de cortes por casa y en la columna "Hueco durante" de "Detalle por corte". Un hueco de más de 60 s sigue sin etiqueta. Los huecos "al caer" y "al volver" (el de 15 s de la Casa 63 al volver la red, p. ej.) siguen sin ella: la etiqueta es solo para las interrupciones intermedias.

**Dónde está el código:** `MICRO_CORTE_MAX` y `es_micro_corte` en `reporte-diario/reporte_html.py`.

## 2026-10-18 — Balanceo de cargas en la Casa 121 CR (viernes 16-oct): huecos de tensión descartados

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** "para que lo tengas en cuenta en el reporte de mañana: en la Casa 121 CR estuvimos haciendo balanceo de cargas el viernes para evitar el disparo de la protección de carga del sistema". Se refiere a los tres huecos de tensión del viernes 16-oct que el análisis del fin de semana había marcado como "sin corte de red asociado": 11:41 (19 s), 12:26 a 12:38 (11 min 57 s) y 13:23 a 13:31 (7 min 33 s), con el medidor de red en 124 V y el inversor encendido.

**Cómo se aplicó:** `exclusiones.json` → `"eventos_fuera"` suma una entrada para la Casa 121 CR con el 16-oct completo (hora de Bogotá; motivo "Balanceo de cargas en la casa el viernes 16 oct, para evitar el disparo de la protección de carga del sistema"). Los cortes de red y huecos de tensión de esa casa que empiecen ese día no cuentan en el reporte (el del lunes 19-oct, que va desde el viernes 07:00, los trae) y quedan en `eventos_descartados` del resumen JSON. La casa sigue en el reporte para todo lo demás. Mismo tratamiento que la visita técnica de Gerona (13-oct) y las pruebas de Turbaco.

**Dónde está el código:** `motivo_evento_fuera` en `reporte-diario/reporte_diario.py`; lista en `reporte-diario/exclusiones.json`.

## 2026-10-20 — Casas nuevas en pruebas y estabilización: fuera del reporte hasta que el usuario lo pida (Casa 101)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** "La Casa 101 es nueva y aún no se ha entregado a operaciones, por favor sácala del reporte; cuando identifiques que son casas nuevas no las incluyas en el reporte hasta que yo te lo pida, porque son sistemas que energizan pero están en etapa de pruebas y estabilización".

**Qué la originó:** el reporte del 20-oct (publicado a las 07:00) salió con 49 sistemas en vez de 48: apareció la Casa 101 (Terra by Kaia, Barranquilla), nueva en Metrum (su inversor reporta desde el 19-oct ~16:00 y el medidor de red desde el 17-oct; sin marca, modelo ni capacidad en los atributos y sin kWp en `potencia_instalada.json`). Entraba al reporte con tres cortes (dos sin respaldo, con SOC de 6 % y 12 %), `igf` ×3, batería en reserva y la mayor exportación (1,81 kWh): todo de una casa en pruebas.

**Cómo se aplicó:**
- `exclusiones.json` → `"fuera": ["Casa 101"]`.
- Regla general (`MOTIVO_NUEVA` y `motivo_exclusion` en `reporte-diario/reporte_diario.py`): toda casa que Metrum tiene y que no está en `potencia_instalada.json` (el registro de las casas en operación) se trata como casa nueva y queda fuera del reporte: no se analiza y aparece en `excluidos` del resumen JSON con el motivo "casa nueva en pruebas y estabilización". `"incluir"` la deja entrar aunque no tenga kWp. Si `potencia_instalada.json` no carga, la regla no se aplica (no se saca a todas las casas). Probado con datos del 20-oct: sin la entrada manual, la Casa 101 sale como casa nueva (48 sistemas); con `"incluir"` entra (49).
- Al revisar el resumen, `sistemas` debe ser 48 (más las casas que el usuario haya pedido incluir). Las casas nuevas excluidas se mencionan en una sola línea al final de la respuesta, para que el usuario decida cuándo incluirlas; no se incluyen por iniciativa propia.
- Para incluir una casa nueva cuando el usuario lo pida: quitarla de `"fuera"` (si está), agregar su kWp a `potencia_instalada.json` (o ponerla en `"incluir"` si aún no hay kWp) y actualizar el número de sistemas esperado en la rutina. Al actualizar `potencia_instalada.json` con un archivo nuevo del usuario no se agregan las casas nuevas que él no haya pedido incluir.
- Mismo criterio para el tablero de baterías (artifact aparte): no incluye casas nuevas.

**Efecto con los datos del 20-oct:** el reporte pasa de 49 a 48 sistemas; los cortes, de 10 en 4 eventos a 7 en 3 (la Casa 101 aportaba tres); y el respaldo global, de 20,2 % a 2,1 %, porque queda dominado por el corte de 1 h 52 min de la Casa 12 (0 % de respaldo).

**Dónde está el código:** `MOTIVO_NUEVA`, `motivo_exclusion` y `main` en `reporte-diario/reporte_diario.py`; lista en `reporte-diario/exclusiones.json`.

## 2026-10-20 — Casa 435p: falla despejada el 19-oct; sigue con problemas de comunicación (en seguimiento del equipo)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Aviso del usuario:** "Ayer se despejó la falla de la Casa 435p, pero sigue con problemas de comunicación". La telemetría de Metrum lo confirma: el inversor (Livoltek HP3-10KL2) estuvo en falla del 19-oct 02:15 al 17:45 (eventos `igf` de 02:00 a 17:30) y desde las 17:45 reporta modo normal. La comunicación del sitio (Turbaco, Prado Verde Primavera) es inestable: caídas del enlace del gateway, del medidor de red, del medidor solar y del inversor el 18 y el 19-oct, y fuera de línea desde el 20-oct 06:29 (último dato del inversor 05:45, con la batería en 13 %).

**Cómo se aplica:**
- La Casa 435p ya no se presenta como inversor en falla. El reporte del 20-oct la listó en "Inversores" (igf ×38) solo porque esos eventos caen dentro de su ventana (19-oct 07:00 a 20-oct 07:00); el punto cuenta los estados de falla de la ventana, no el estado actual. Si vuelve a reportar `fault` o `alarm` después del 19-oct 17:45, se informa como una falla nueva.
- Su problema de comunicación se trata igual que el de las Casas 60p y 382p: está en seguimiento del equipo y, si aparece sin datos, se dice en una línea al final del resumen, sin pedir acciones. A diferencia de ellas, el usuario no ha dicho que la causa sea baja señal; no se afirma una causa.
- Sin cambios en el generador. La nota quedó también en el texto de la rutina diaria.

## 2026-10-21 — El resumen del reporte pasa a medidores circulares con meta y realidad

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos.

**Instrucción del usuario:** "quiero volver este resumen con gráficos circulares tipo desaborad [dashboard] que marquen las metas y la realidad" (21-oct), sobre las seis tarjetas de indicadores de la parte alta del reporte; y, sobre la cobertura: "la cobertura solar es del 90%". Al ver el borrador: "Me gusta, puedes publicarlo por favor". El 22-oct, cuando la rutina de las 06:50 publicó el reporte con las tarjetas anteriores: "Porq al reporte de hoy no le aplicaste los cambios que definimos ayer con los graficos circulares ?"; autorizó subir el cambio al generador del repositorio ("Si subelo").

**Qué la originó:** el 21-oct los medidores se armaron en una copia de trabajo y se publicaron a mano. La rutina diaria genera con el código de la rama `claude/loving-hawking-iwftvn` del repositorio y su regla es no modificar código ni hacer commits, así que el 22-oct salió con el formato anterior. **Un cambio de formato aprobado por el usuario solo llega a la rutina cuando está en el repositorio:** al aprobarlo hay que pedir de inmediato el OK para subirlo (la rutina no puede hacerlo) y decir que, sin eso, el siguiente reporte sale con el formato anterior.

**Cómo se aplicó:** seis medidores (arco = realidad, marca clara = meta, marca tenue = umbral de alerta) y el desplegable "Metas y cálculo de cada indicador":
- Sistemas sin cortes de red: meta, ninguno con cortes (propuesta, por confirmar con el usuario).
- Respaldo: 99 % o más (el umbral de "Respaldo total").
- Generación FV: patrón del portafolio (mediana de la generación total de los días previos, mínimo 3, × los días de la ventana).
- Yield proyectado: yield patrón de la región (1188 Cali, 1323 costa) ponderado por kWp.
- Cobertura solar: 90 % o más (instrucción del usuario).
- Energía exportada del mes: tope de 30 kWh al mes de todo el portafolio (propuesta, por confirmar), acumulado desde el día 1: contador `energyAE` del medidor de red al cierre de la ventana menos el de las 00:00 del día 1; sin dato al cierre se usa el último valor del contador (Casa 447p el 22-oct). El 22-oct iba en 20,6 kWh (69 % del tope).
- La nota de cobertura dice con cuántos sistemas se calculó ("47 de 48 que tienen datos de todos los días de la ventana") y "Límites del análisis" lista las casas y los días sin cierre diario, en vez de un texto fijo. En el mismo cambio quedaron los ajustes para reportes de periodo largo (rótulo del periodo, eje por día, hora mediana de batería llena); en el diario el único efecto es que el yield se divide entre los días con cierre diario de cada casa, lo que solo cambia el lunes.

**Dónde está el código:** `METAS`, `_medidor`, `_estado_ratio` y el bloque "resumen en medidores circulares" en `reporte-diario/reporte_html.py`; `exp_mes` y `exp_ctr_fin` en `analizar` y `main` de `reporte-diario/reporte_diario.py`.

## 2026-10-22 — Datos cada minuto: la lectura de series de Metrum pagina las respuestas

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos.

**Qué la originó:** el 21-oct la Casa 2 pasó de datos cada 15 min a cada minuto (inversor y medidores desde las 10:28–10:31, hora de Bogotá; el usuario: "la frecuencia de datos de la casa 2 cambió a minutal, puedes verlo ?"). Ese mismo día 21 sistemas ya estaban a 1 min y 23 seguían a 15 min. Metrum devuelve a lo sumo `limit` puntos por clave y, en orden ascendente, los más antiguos primero: con una sola respuesta el final del rango se pierde sin avisar. Con datos cada minuto le pasaría al historial de 10 días de `energyPD` (más de 14 000 puntos con un límite de 5000; desde el 25-oct), a la ventana del lunes del medidor de red (84 h, unos 5 050 puntos) y a la hora de batería llena de un día completo (1440 puntos con un límite de 1000).

**Cómo se aplicó:** `serie()` pide el resto de las claves que llegan al límite, desde su último punto y sin duplicar, hasta cubrir el rango; las claves que no llegan al límite no se vuelven a pedir. Probado contra Metrum con la Casa 2: la serie paginada con límites de 1 a 500 es idéntica a la de una sola respuesta, y el reporte del 22-oct y el del lunes 19-oct con el límite en 300 (150 para la batería llena) salen idénticos a los normales (HTML y JSON).

**Dónde está el código:** `serie` en `reporte-diario/reporte_diario.py`.

## 2026-10-22 — Los medidores del resumen son de las últimas 24 horas; el de exportación deja de ser del mes

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos.

**Instrucción del usuario (22-oct):** "te recuerdo que en el reporte diario estos datos son de las ultimas 24 horas de operación" (sobre los seis medidores). Antes había propuesto cambiar el primer medidor: "Los cortes de red del OR yo no los puedo evitar, cambiemos ese kpis por sistemas con respaldo. O no se que opinas tu ?"; al ver el borrador de «Sistemas con respaldo» (sin corte de red, o con respaldo total en todos sus cortes: 47 de 48 el 22-oct, falla la Casa 9G por un corte de red de 6 s) respondió: "como así que 47 sistemas sin respaldo ? mejor deja la metrica de sistemas sin corte de red".

**Cómo se aplicó:**
- El primer medidor sigue siendo «Sistemas sin cortes de red» (informativo: los cortes del operador de red no dependen de Sunny; la meta de que ninguno tenga cortes es una propuesta por confirmar). No volver a proponer «Sistemas con respaldo» salvo que el usuario lo pida; el respaldo ya lo mide el medidor «Respaldo».
- «Energía exportada» pasa de acumulado del mes a las últimas 24 h de la ventana (72 h el lunes): el arco es lo exportado en la ventana (suma de la exportación de cada sistema con dato) y la meta es la parte del tope mensual de 30 kWh que le toca (30 ÷ días del mes × días de la ventana: 0,97 kWh por día en octubre; propuesta, por confirmar). El 22-oct: 0,8 kWh frente a ≤ 1,0 kWh. Debajo va el acumulado del mes ("En oct: 20,6 de 30 kWh (69 %); proyección del mes: 30 kWh"), que no pinta el arco pero pasa el medidor a rojo si supera el tope.
- Generación FV, yield y cobertura siguen siendo del último día completo con cierre diario (regla de cierres), no de las 24 h móviles.

**Dónde está el código:** bloque "6) energía activa exportada en la ventana" del resumen en medidores, en `reporte-diario/reporte_html.py`.

## 2026-10-22 — Meta de exportación: 1 kWh por día

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos.

**Instrucción del usuario:** "la meta de exportación es 1kWh dia". Reemplaza el tope de 30 kWh al mes (una propuesta del agente, nunca confirmada) de las entradas del 21 y del 22-oct.

**Cómo se aplicó:** `METAS["exportacion"] = 1.0` (kWh por día de todo el portafolio). El medidor «Energía exportada» compara lo exportado en la ventana con 1 kWh × los días de la ventana (1,0 kWh en 24 h; 3,0 kWh el lunes): verde dentro de la meta y ámbar por encima. El acumulado del mes y su promedio por día van como texto debajo (22-oct: 20,6 kWh, 0,97 kWh por día); ya no hay tope mensual ni rojo por el mes. Con los datos del 22-oct: 0,8 kWh frente a ≤ 1,0 kWh.

**Dónde está el código:** `METAS` y el bloque "6) energía activa exportada" del resumen en medidores, en `reporte-diario/reporte_html.py`.

## 2026-10-22 — SOC al apagarse la casa sin lectura reciente: el último dato registrado ese mismo día, con *

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos (reporte diario y reporte ejecutivo del periodo).

**Instrucción del usuario:** el 7-oct, para la leyenda del corte: "a la leyenda del corte le incluiría el SOC al inicio del corte y donde no encuentras dato usa el ultimo dato registrado". El 22-oct, al ver la barra «Sin dato de SOC» en la diapositiva de causas del reporte ejecutivo de octubre: "yo te dije que cuando pase eso tomas el ultimo dato del soc registrado del mismo dia del evento y le puedes colocar un * con la aclaración".

**Cómo se aplicó (reporte ejecutivo de octubre):** el SOC al apagarse la casa es el dato de hasta 30 min antes. Si no hay (inversor sin comunicación), se toma el último dato registrado el mismo día del evento (hora Bogotá), antes del apagón o, si ese día no hubo ninguno antes, el primero posterior; queda marcado con * y la diapositiva (nota al pie y notas del orador) y el libro de soporte (hoja "Huecos por causa") dicen de dónde salió. No hay barra «Sin dato de SOC» mientras exista algún dato ese día. Si ese día no hay ningún dato y el apagón empieza con la red ya de vuelta, se clasifica como demora al volver a la red (con la red de vuelta el SOC no es la causa). No poner un tope de horas al dato: el de 6 h que se había usado era un invento del agente (se atribuyó al generador, que no lo tiene). Octubre: 31 huecos con * (1,2 h de 25,1 h); los dos que estaban sin clasificar eran la Casa 121 CR (02/10, inversor sin comunicación desde la tarde anterior) y la Casa 382p (18/10, inversor sin comunicar 10 días).

**Pendiente de confirmar con el usuario:** el reporte diario (`soc0_viejo` en `reporte-diario/reporte_diario.py` y la leyenda con * de `reporte_html.py`) usa el último dato registrado antes del corte sin límite de día; no se ha ajustado al "mismo día".

## 2026-10-26 — Cambio del breaker de carga de la Casa 121 CR (sábado 24-oct): huecos de tensión descartados

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** "Por favor excluye lo de castellana real", como respuesta a la pregunta de si los huecos de tensión de la Casa 121 CR del sábado 24-oct se descartaban del reporte del lunes, como los del 16-oct. Ese día el equipo cambió el breaker de carga de 50 A de la casa (se disparaba) por otro de la misma capacidad y de mejor marca. Son los dos huecos de tensión del medidor solar (lado de las cargas) que el reporte del lunes 26-oct mostraba sin corte de red asociado: 07:49:40 a 13:00:47 (5 h 11 min) y 13:16:43 a 13:17:28 (45 s), con el medidor de red en 126 a 127 V.

**Cómo se aplicó:** `exclusiones.json` → `"eventos_fuera"` suma una entrada para la Casa 121 CR con el 24-oct completo (hora de Bogotá; motivo "Cambio del breaker de carga de 50 A de la casa el sábado 24 oct, por los disparos de la protección de carga del sistema"). Los cortes de red y huecos de tensión de esa casa que empiecen ese día no cuentan en el reporte (el del lunes 26-oct, que va desde el viernes 07:00, los traía) y quedan en `eventos_descartados` del resumen JSON. La casa sigue en el reporte para todo lo demás: su inversor sin datos desde el 24-oct 07:45 (estado `noResponse`) no se descarta, sigue siendo un tema de comunicación. Mismo tratamiento que el balanceo de cargas del 16-oct.

**Dónde está el código:** `motivo_evento_fuera` en `reporte-diario/reporte_diario.py`; lista en `reporte-diario/exclusiones.json`.

## 2026-10-26 — Corte de red cuyo `po` no llegó: el inicio se estima con la tensión, no con el inicio de la ventana

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Observación del usuario:** "No entiendo esas interrupciones tan largas si en metrum aparecen los datos normales", sobre los cortes de 36 h 26 min que el reporte del lunes 26-oct mostraba en seis casas de Cali (2, 23, 29, 42, 48 y 56). Tenía razón: no eran cortes reales, sino un artefacto del generador ante un evento que faltaba en Metrum.

**Qué pasó:** el sábado 24-oct la red de Cali cayó a las 18:20, volvió a las 19:26 por unos 50 s y cayó de nuevo hasta las 20:41. A esas seis casas Metrum no les tenía el `po` de las 18:20: su primer evento era el `pr` de las 19:26. El `po` apareció después, entre las 10:25 y las 11:05 del lunes 26-oct (unas 40 h tarde; fue el único cambio en los eventos de los medidores de red y solar entre las dos lecturas). El generador, ante un `pr` sin `po`, daba el corte por empezado antes del historial y lo contaba desde el inicio de la ventana (viernes 23-oct 07:00): 36 h 26 min, de las que 35 h tenían tensión normal en el medidor de red y en el inversor (2 116 muestras por minuto del medidor, entre 115 y 126 V, desde el inicio de la ventana hasta las 18:15 del sábado). Efectos en el reporte de las 06:54 y el de las 10:25: el respaldo global del fin de semana salía 98,1 % en vez de 90,2 %; las baterías «llegaron a reserva» por el ciclo normal de dos noches (Casas 2, 42 y 56, 7 casas en vez de 4); y los huecos de las Casas 23, 42 y 48 salían como «caída durante el respaldo» cuando eran retardo de transferencia (42: 5 min 41 s; 48: 2 min 36 s) o falta de respaldo con la batería en 17 % (23: sin tensión toda la hora del corte).

**Cómo se aplicó:** el inicio de un corte que llega solo con su `pr` se estima con la última muestra con red (≥ 90 V) del medidor de red o de la entrada de red del inversor anterior al `pr`, más 30 s; queda marcado con ≈. Para esas seis casas el corte pasa a 24-oct 18:20:30 → 19:26, 1 h 05 min, igual que las otras 20 casas de Cali (cuyo `po` está entre las 18:20:04 y las 18:20:23). Solo si ni el medidor ni el inversor vieron red en el historial consultado se asume que el corte venía de antes y se cuenta desde el inicio de la ventana, como antes. Con el `po` presente el resultado no cambia. Probado con los datos guardados de cuatro lecturas (22 y 23-oct sin cambios; fin de semana, solo esas seis casas) y con la lectura completa de las 11:05. Lección: los eventos de un medidor pueden llegar a Metrum con horas de retraso; ante un corte larguísimo que empieza justo al inicio de la ventana, comparar con la tensión y volver a leer más tarde.

**Dónde está el código:** `inicio_sin_po` y `RED_PRESENTE_V` en `reporte-diario/reporte_diario.py`; se usa en `analizar`, en la lectura de los cortes del medidor de red.

## 2026-11-04 — Casa 101 entra al reporte (a pedido del usuario)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** "Por favor incluye la casa 101" (4-nov), después de preguntar qué sistemas quedaban excluidos del reporte (los dos pilotos y las Casas 6, 101 y 205).

**Qué la originó:** la Casa 101 (Terra by Kaia, Barranquilla; Livoltek HP3-10KL2) estaba fuera desde el 20-oct por ser nueva y no estar entregada a operaciones (entrada del 2026-10-20). El usuario pide ahora que entre al reporte, tal como esa entrada prevé ("hasta que yo te lo pida").

**Cómo se aplicó:**
- `exclusiones.json` → la Casa 101 sale de `"fuera"` (queda vacío) y pasa a `"incluir"`. Hace falta `"incluir"` porque `potencia_instalada.json` aún no tiene su kWp: sin esa entrada, la regla de casa nueva (`MOTIVO_NUEVA`) la volvería a dejar fuera.
- Sin kWp, la casa entra con cortes, respaldo, baterías, exportación, comunicación y generación por balance de medidores, pero sin yield ni % del patrón (no se inventa un kWp). El medidor de yield cuenta solo los sistemas con kWp (47 el 4-nov); la cobertura solar sí la cuenta (48 de 49 ese día, porque la Casa 382p no entregó el cierre diario).
- Sistemas esperados en el resumen JSON: 49 (antes 48). La rutina diaria se actualizó con esa cifra y con la Casa 101 como incluida; las Casas 6 y 205 siguen fuera como casas nuevas sin kWp.
- Pendiente: el kWp de la Casa 101. Cuando llegue, agregarlo a `potencia_instalada.json` (clave en minúsculas, `casa 101`); entonces se puede quitar de `"incluir"` y pasa a tener yield y alerta "baja vs patrón".
- No se tocó el tablero de baterías (artifact aparte), que sigue con el criterio anterior de no incluir casas nuevas; queda por decidir si incluye la 101.

**Efecto con los datos del 4-nov (ventana 3-nov 07:00 a 4-nov 07:00):** el reporte pasa de 48 a 49 sistemas; la generación FV, de 667 a 674 kWh (la 101 aportó 7,2 kWh); la cobertura solar, de 71,6 % a 68,4 % (su consumo fue de 55,0 kWh: cobertura de 13 %); y la importación, de 261 a 311 kWh. Sin cambios en los cortes (15 en 1 evento), el yield (940) ni el respaldo. La Casa 101 no tuvo cortes, estados de falla ni códigos de evento y terminó con la batería en 15 %.

**Dónde está el código:** rama `nombre in manual_in` de `motivo_exclusion` en `reporte-diario/reporte_diario.py`; lista en `reporte-diario/exclusiones.json`.

## 2026-11-04 — kWp de la Casa 101: 3,57 kWp (dato del usuario)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Dato del usuario:** "La casa 101 tiene 3,57kWp" (4-nov), respuesta al pendiente de la entrada anterior (Casa 101 incluida sin kWp).

**Cómo se aplicó:**
- `potencia_instalada.json` → `"casa 101": 3.57` (pico DC, como las demás casas).
- La Casa 101 sale de `"incluir"` en `exclusiones.json`: con kWp registrado la regla de casa nueva (`MOTIVO_NUEVA`) no la saca, y la regla de "sin generación FV" no la toma por solo baterías (su máximo diario reciente por balance de medidores fue de 24,8 kWh, frente al umbral de 5 kWh). Probado con los datos del 4-nov: 49 sistemas, `solo_baterias` vacío y excluidos solo los pilotos y las Casas 6 y 205. Si más adelante produjera menos de 5 kWh al día durante 5 o más días, habría que volver a ponerla en `"incluir"`.
- La Casa 101 ahora tiene yield y % del patrón: el 3-nov generó 7,2 kWh, 740 kWh/kWp·año, 56 % del patrón de la costa (1323), con la alerta "baja vs patrón". Con ella, el yield del portafolio pasa de 940 a 937 kWh/kWp·año, el medidor de yield cuenta 48 sistemas (antes 47) y hay 33 sistemas con producción baja (antes 32).
- Consumo: la Casa 101 consume mucho más que el resto (55,0 kWh el 3-nov; entre 27 y 75 kWh en los días previos), por eso su cobertura solar es de 13 % y baja la del portafolio.
- La rutina diaria se actualizó: la 101 es un sistema con FV normal de 3,57 kWp (49 sistemas).

**Dónde está el dato:** `reporte-diario/potencia_instalada.json`; lista en `reporte-diario/exclusiones.json`.

## 2026-11-04 — Coordenadas de los sistemas y mapa de su estado en el reporte (a pedido del usuario)

**Aplica a:** Monitor de Salud de Flota, Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos.

**Pregunta y pedido del usuario (4-nov):** «tú tienes acceso a las coordenadas de cada sistema a través de Metrum?» y, ya con la respuesta: «Quiero que las uses para armar el mapa de los sistemas con su estado en el reporte y también que las tengas en cuenta para el tema de la irradiancia».

**Dónde están las coordenadas:** atributos `latDev` (latitud) y `lonDev` (longitud) del **gateway** de cada casa (dispositivo de tipo `pulsar`); el medidor de red, el medidor solar y el inversor no los traen. La casa se une con su gateway por el atributo `spcus` (el nombre de la casa). Verificado en solo lectura el 4-nov: 53 gateways con coordenadas válidas (los 49 sistemas del reporte, las Casas 6 y 205 y los dos pilotos), ninguna vacía ni en cero y todas distintas (son de cada casa, no del conjunto); 36 con 7 decimales, 10 con 6, 6 con 5 y 1 con 4 (unos 10 m). No se sabe si salieron del GPS del equipo o se digitaron en la instalación: sin confirmar que apunten al predio. **Son ubicaciones de viviendas de clientes**: no van en `resumen_diario.json` ni en tableros compartidos como números sin que el usuario lo pida (el mapa del reporte las dibuja como posición relativa dentro de cada conjunto, con rejilla y escala, sin mostrar latitud ni longitud).

**Cómo se aplicó (mapa):**
- `reporte_diario.py` lee `latDev` y `lonDev` con el resto de los atributos (`ATTR_KEYS`; `coordenadas()` descarta valores que no sean plausibles para Colombia) y las guarda en `s["lat"]` y `s["lon"]` junto con `s["zona_gw"]` (la zona del gateway).
- Nuevo `reporte-diario/mapa_sistemas.py` y `_estado_mapa` en `reporte_html.py`: tarjeta «Mapa de los sistemas y su estado» dentro de la «Vista rápida» de los reportes diario y de interrupciones, después de «Por ciudad». Sin mapa base ni recursos externos (SVG en línea); si el módulo falla, el reporte sale sin mapa y avisa por stderr. Probado: sin el módulo el reporte se genera igual.
- **Tres vistas** (botones): *Estado* (incidente más grave: rojo = sin red, inversor aislado o sin producción; naranja = falla o código de evento del inversor; gris = sin datos del inversor en 2 h o sin cierre diario; ámbar = tuvo cortes de red en la ventana; verde = normal), *Rendimiento* (yield frente al patrón: `YIELD_ALERTA` y `G_GRAVE`) y *Batería* (SOC al corte). **La batería en reserva (SOC de 20 % o menos) va como anillo naranja, no como color**: con el corte de las 07:00 más de la mitad de las baterías (25 de 49 el 4-nov) está en reserva y, como color, tapaba todo lo demás. Decisión de diseño mía, por confirmar con el usuario.
- Un recuadro por conjunto de 3 o más casas, a escala de casa (los conjuntos miden unos 300 m y sus casas quedan a 10-60 m), y un recuadro por ciudad para los conjuntos de 1 o 2 casas.
- **Dato de Metrum que conviene corregir:** la Casa 73 tiene dispositivos con zona `LLANOS DE PANCE` y otros con `RESERVAS DE PANCE`; su gateway y su ubicación (a unos 3 km de Reservas de Pance) dicen `LLANOS DE PANCE`. El mapa usa la zona del gateway; el resto del reporte sigue agrupándola por la zona de sus medidores (Reservas de Pance). Los 22 «pares» del análisis de la Casa 104 incluían a la Casa 73 como si fuera de Reservas de Pance.

**Efecto con los datos del 4-nov (ventana 3-nov 07:00 a 4-nov 07:00):** el resumen (`resumen_diario.json`) no cambia; la página crece de unos 193 KB a unos 231 KB. Estado: 32 sistemas verdes, 12 con cortes en la ventana (los 15 cortes del evento de Turbaco, menos los que además tienen otro incidente), 4 con falla o código de evento del inversor y 1 sin datos; 25 con anillo de batería en reserva.

**Dónde está el código:** `reporte-diario/mapa_sistemas.py` y `_estado_mapa` en `reporte-diario/reporte_html.py` (sección «Mapa de los sistemas» del README).

## 2026-11-04 — Irradiancia: cada sistema con sus coordenadas y no un punto por ciudad (a pedido del usuario)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Pedido del usuario (4-nov):** «que las tengas en cuenta para el tema de la irradiancia», junto con el mapa, después de confirmar que Metrum trae las coordenadas de cada sistema (entrada anterior).

**Regla:** la irradiancia de un sistema sale de **sus coordenadas** (`latDev` y `lonDev` del gateway de su casa), no de un punto por ciudad. Herramienta: `reporte-diario/irradiancia_goes.py` (GOES-19, producto ABI-L2-DSRF, ventana de 3 × 3 píxeles; los sitios por defecto son los 49 sistemas del reporte con sus coordenadas de Metrum). Probada contra la descarga por sistema del 5-oct, 12:00 hora de Bogotá: 24 valores, ninguna diferencia. Las salidas van fuera del repositorio (son ubicaciones de viviendas de clientes).

**Qué se usaba antes:** el análisis de curtailment del 1-20 oct (`modelo.py`) tomaba la irradiancia de tres «cielos» con puntos escritos a mano en `goes.py`: Cali (3,33 / −76,54), Turbaco (10,33 / −75,42, también para el sistema de Cartagena, «a ~20 km») y Barranquilla (10,98 / −74,82). Distancia de los sistemas al punto que se usaba: Cali, mediana de 1,3 km y máxima de 3,1; Turbaco, 2,0; Barranquilla, 6,4; la Casa 78T (Cartagena), 21,3 km. Con las coordenadas, los 49 sistemas caen en 9 píxeles distintos de GOES (Cali 4, Barranquilla 2, Turbaco 2, Cartagena 1).

**Qué cambia (GOES-19 del 1 al 20 oct, de 05:00 a 18:59 hora de Bogotá, descarga nueva por sistema de 3 107 MB):**
- Acumulado de los 20 días frente al punto que se usaba: Cali (26 sistemas) −0,4 % a +0,6 %; Turbaco (16) −0,5 % a 0,0 %; Barranquilla (6) +0,2 % a +0,6 %; Casa 78T (Cartagena) +2,3 %. Solo 1 de 49 sistemas cambia más de 1 %.
- Día a día: diferencia típica de 0,7 % en Cali, 0,0 % en Turbaco, 3,2 % en Barranquilla y 4,4 % en la Casa 78T; la mayor en un día fue de 3 % en Cali y Turbaco, 11 % en Barranquilla y 28 % en la Casa 78T.
- Lectura: los resultados del curtailment del 1-20 oct **no deberían cambiar de forma material** (el modelo calibra a cada sistema en sus ranuras sin limitación, así que el nivel absoluto pesa menos que el momento de las nubes); las excepciones esperables son la Casa 78T y algunos días de Barranquilla. No se recalculó el modelo ni el libro de curtailment: queda por decidir con el usuario.
- **Casa 104** (análisis de la Casa 104, Open-Meteo): con sus coordenadas Open-Meteo devuelve la misma celda y la misma serie que el punto de Cali que ya se usaba (0 horas distintas de 3 768): sin cambios. Pero Open-Meteo y GOES difieren como fuente: para la Casa 104 el acumulado del 1-20 oct es de 99,0 kWh/m² con Open-Meteo y 106,1 con GOES (+7,2 %; diferencia diaria típica de 12,6 %). Es consistente con que el «escenario alto» del reporte de la Casa 104 (PR de 0,75 con Open-Meteo) dé el potencial del análisis del equipo: 0,75 × 99,0 ≈ 0,70 × 106,1, unos 309 kWh con 4,165 kWp. Para comparar la Casa 104 con el análisis de curtailment conviene usar la misma fuente en los dos.
- Open-Meteo (API de radiación satelital, malla de ~5 km) ubica los 49 sistemas en solo 4 celdas, una por ciudad: con esa fuente las coordenadas de cada casa no aportan nada frente a un punto por ciudad. Para distinguir casas dentro de una ciudad hay que usar GOES (píxeles de ~2 km).

**Dónde está el código:** `reporte-diario/irradiancia_goes.py` (sección «Irradiancia por sitio» del README).

## 2026-11-04 — Mapa base de OpenStreetMap debajo de los puntos del mapa de sistemas (a pedido del usuario)

**Aplica a:** Generador de Reportes Operativos Periódicos, Analista de Disponibilidad y Reportes, Monitor de Salud de Flota.

**Pedido del usuario (4-nov):** «se ven muy feos esos puntos sin un mapa base» (sobre el mapa de sistemas de la entrada anterior).

**Regla:** el mapa de sistemas del reporte lleva un mapa base: calles, edificios, piscinas, agua y zonas verdes de OpenStreetMap (© colaboradores de OpenStreetMap, licencia ODbL), dibujados como vectores en los colores del tema oscuro del reporte. **Se guardan en el repositorio y el reporte no pide nada a internet**: la rutina no necesita llegar a OpenStreetMap y el mapa sale igual sin conexión. La atribución «© colaboradores de OpenStreetMap» va en cada recuadro con mapa base y en la nota bajo el mapa; es parte de la licencia y no se quita.

**Cómo se aplicó:**
- `reporte-diario/mapas_base.py` baja de la API de OpenStreetMap (`/api/0.6/map.json`, una petición por recuadro, partida en cuatro si trae demasiados nodos; Overpass no respondió desde este entorno) lo que se ve en cada recuadro, lo clasifica en capas (calles principales, residenciales, de servicio y senderos; edificios, piscinas, agua y cauces, zonas verdes y uso residencial) y lo guarda en `reporte-diario/mapas_base/<recuadro>.json` como geometrías simplificadas (millonésimas de grado, cada punto respecto al anterior), unos 200 KB en total. Los archivos solo traen el entorno de cada recuadro, no las casas ni sus coordenadas.
- `mapa_sistemas.py` los dibuja debajo de los puntos con el detalle que permite la escala (a escala de casa todo; a escala de ciudad solo calles, agua y verde, con menos puntos), con los rótulos sobre un contorno para que se lean encima del mapa. Un recuadro sin archivo, con el archivo dañado o con casi nada mapeado cae a la rejilla de antes sin afectar a los demás (probado con un JSON dañado, con `capas` mal formadas y sin carpeta `mapas_base/`). Los recuadros se reparten en dos columnas de alto parecido.
- La página del reporte pasa de unos 231 KB a unos 334 KB.

**Cobertura al 4-nov:** Reservas de Pance (edificios y calles), Terra by Kaia (edificios, piscina y zonas verdes) y los recuadros «otros conjuntos» de Cali y Barranquilla: bien. Prado Verde Primavera (Turbaco): solo calles, sin edificios. Cartagena (Casa 78T): nada mapeado, queda la rejilla. Se mejora mapeando en OpenStreetMap (es un proyecto abierto de terceros, no un cambio nuestro) y refrescando el archivo.

**Mantenimiento:** reconstruir con `python3 reporte-diario/mapas_base.py [--solo <clave>]` solo cuando cambie la lista de recuadros (una casa en un conjunto nuevo, un conjunto que pasa de 2 a 3 casas) o se quiera refrescar el mapa; son pocas peticiones, con pausas, como pide la política de uso de OpenStreetMap. No correrlo dentro del reporte diario ni en un bucle. Cada archivo guarda el área que cubre (`bbox`); si entra una casa que agranda un recuadro más allá de esa área, el generador avisa por la salida de errores («el mapa base de … no cubre todo el recuadro») y hay que reconstruirlo.

**Privacidad:** el mapa base más los puntos muestran la ubicación relativa de las casas dentro de cada conjunto (sin latitud ni longitud escritas y sin direcciones); los archivos de `mapas_base/` traen solo el área de cada recuadro y datos públicos de OpenStreetMap, no las casas. Quien vea el reporte ve esa ubicación relativa: antes de compartirlo más allá del equipo conviene decidir si se dejan los números de casa en el mapa.

**Dónde está el código:** `reporte-diario/mapa_sistemas.py` (`_capa_base`, `cargar_bases`), `reporte-diario/mapas_base.py` y `reporte-diario/mapas_base/` (sección «Mapa de los sistemas» del README).

## 2026-11-04 — Un solo mapa con zoom para todos los sistemas (a pedido del usuario)

**Aplica a:** Generador de Reportes Operativos Periódicos, Analista de Disponibilidad y Reportes, Monitor de Salud de Flota.

**Pedido del usuario (4-nov):** «Es posible mostrar todos los sistemas en un solo mapa donde se puede hacer zoom para ver más cerca los sistemas?» (después del mapa por recuadros con mapa base de OpenStreetMap de la entrada anterior).

**Regla:** el mapa de la «Vista rápida» es un solo lienzo con zoom, desde todos los sistemas hasta una casa, y no un recuadro por conjunto. Los recuadros por conjunto (`mapa_sistemas.py`) quedan como respaldo si el módulo nuevo falla.

**Cómo se aplicó:**
- `reporte-diario/mapa_zoom.py` arma el bloque y `reporte-diario/mapa_zoom.js` lo dibuja en un canvas (Web Mercator, sin librerías ni teselas, sin pedir nada a internet): contorno de países y ciudades de Natural Earth de lejos; calles, agua, verde, edificios, senderos y piscinas de OpenStreetMap a medida que se acerca; los puntos que se tocarían se agrupan en una rosca con el número de sistemas y la mezcla de estados. Mismas vistas, leyendas y textos que el mapa por recuadros; botones «Ir a» por ciudad y conjunto.
- Gestos: arrastrar con el ratón; Ctrl + rueda, botones + y −, doble clic o teclado para acercar; en el celular dos dedos (un dedo sigue desplazando la página, para que el mapa no atrape el scroll del reporte). Probado en Chromium de escritorio y con tacto emulado (toque, pellizco, dos dedos, un dedo); no probado en un celular real ni en el visor del artefacto.
- `reporte-diario/mapas_base.py` ganó `--zoom` (detalle ±300 m alrededor de las casas de «otros conjuntos» y contexto de Turbaco, Barranquilla y Cartagena) y `--geo` (contorno de países y ciudades de Natural Earth); los archivos nuevos van en `reporte-diario/mapas_base/`.
- La página del reporte pasa de unos 334 KB a unos 618 KB (los vectores van dentro del bloque). Los fotogramas cuestan de 2 a 8 ms en escritorio y hasta unos 35 ms con la CPU 4 veces más lenta (celular de gama media) en los zooms de ciudad.

**Privacidad:** los datos del mapa llevan las **coordenadas de las casas** dentro del código de la página (los recuadros solo dibujaban posiciones relativas). El reporte diario se comparte con «cualquiera con el enlace»: conviene decidir con el usuario si se deja así, se restringe quién lo ve o se redondean las coordenadas.

**Dónde está el código:** `reporte-diario/mapa_zoom.py`, `reporte-diario/mapa_zoom.js`, `reporte-diario/mapas_base.py` y `reporte_html.py` (sección «Mapa de los sistemas» del README).
## 2026-11-04 — Vista «Estado» del mapa: cuatro estados excluyentes al momento del reporte (a pedido del usuario)

**Aplica a:** Generador de Reportes Operativos Periódicos, Analista de Disponibilidad y Reportes, Monitor de Salud de Flota.

**Pedido del usuario (4-nov):** «en el estado solo quiero que me marques en verdes si están operativos en el momento de reporte, naranja si están offgrid y gris si están desconectados o rojos si tienen una falla, sin combinar los estados».

**Regla:** en la vista «Estado» del mapa de sistemas cada sistema tiene **un solo estado, al momento del reporte (el corte)**, y no se combinan:
- **Verde, operativo:** ninguna de las condiciones de abajo.
- **Naranja, off-grid:** el inversor sin entrada de red al corte (menos de 5 V): corte de red en curso (`en_curso`, con la casa respaldada o no) o inversor aislado (`aislado`: sin entrada de red mientras el medidor de red marca tensión).
- **Gris, desconectado:** el inversor sin datos hace más de 2 h al corte o sin registro (la misma regla de «Comunicación») o el gateway offline después del último dato del inversor.
- **Rojo, falla:** el inversor en modo falla o alarma (último `invrun`, `fault` o `alarm`) o con un código de evento del inversor en los 15 min anteriores al corte.
- **Prioridad si coinciden varias:** gris (si no se ve el sistema no se sabe más), luego rojo, luego naranja.

**Lo que sale de esta vista:** «tuvo cortes de red en la ventana» (ámbar), «sin producción», «sin cierre diario del medidor», los códigos de evento y fallas de horas antes del corte (si el inversor ya opera, es verde) y el anillo de la batería en reserva. Los cortes siguen en «Puntos más relevantes» y en las tablas de interrupciones, la reserva en la vista «Batería» y la falta de producción en «Rendimiento». El texto de cada punto trae un solo estado con su detalle (hora del último dato, modo del inversor, código) y la batería con «en reserva».

**Efecto con los datos del 4-nov (corte de las 07:00):** 48 sistemas operativos y 1 desconectado (Casa 382p, sin registro del inversor); ninguno off-grid ni con falla. Con la definición anterior eran 32 normales, 12 con cortes en la ventana, 4 con falla o código (23p, 102p y 435p con falla de la noche anterior y la Casa 24 con códigos `igf` de 8 h antes, todas ya operando) y 1 sin datos.

**Dónde está el código:** `_estado_mapa` y la leyenda en `reporte-diario/reporte_html.py` (sección «Mapa de los sistemas» del README). Reemplaza la definición de «Estado» de la entrada «Coordenadas de los sistemas y mapa de su estado en el reporte».

## 2026-11-04 — El mapa único con zoom queda fijo en el reporte diario (decisión del usuario)

**Aplica a:** Generador de Reportes Operativos Periódicos, Analista de Disponibilidad y Reportes, Monitor de Salud de Flota.

**Pedido del usuario (4-nov):** «actualiza el reporte diario con los datos actuales incluyendo el mapa para ver como se ve» y, después de verlo (versión 107 del reporte diario, con los datos de las 16:56), «Dejalo Fijo».

**Regla:** el reporte diario y el de interrupciones llevan el mapa único con zoom (entrada «Un solo mapa con zoom para todos los sistemas») con la vista «Estado» de cuatro estados al momento del reporte (entrada «Vista «Estado» del mapa»). Los recuadros por conjunto solo salen si `mapa_zoom.py` falla; en ese caso el generador deja una línea «aviso:» en su salida de errores. Quedó en la rama de la rutina (`claude/loving-hawking-iwftvn`), así que el reporte de las 7:00 del 5-nov ya lo trae.

**Privacidad:** el usuario sabe que el reporte diario está compartido como «cualquiera con el enlace» y que el mapa lleva las coordenadas de las casas dentro de la página; lo dejó así (el menú Compartir del artefacto permite restringirlo). Las coordenadas van solo dentro del HTML del reporte: no se copian al resumen de la rutina ni a ningún otro archivo.

**Mantenimiento:** una casa nueva que cae fuera de lo ya bajado se ve sin mapa base hasta reconstruirlo con `reporte-diario/mapas_base.py --zoom` (y `mapas_base.py` para los recuadros); el generador avisa cuando el mapa base de un recuadro no cubre todo.

## 2026-11-05 — Los paneles de la Casa 104 están conectados (dato del usuario)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Dato del usuario (5-nov):** «Los paneles de la 104 sí están conectados», respuesta a la nota del reporte del 5-nov: el punto «Casas en operación plena» decía que el contador del inversor de la Casa 104 marcaba 3,4 kWh y que convenía confirmar que sus paneles estuvieran conectados al inversor.

**Contexto:** la Casa 104 (Livoltek HP3-10KL2, 4,165 kWp) tiene un consumo muy bajo (de 0,5 a 4 kWh/día) y no exporta: con la batería llena el inversor limita la producción FV al consumo de la casa, así que su generación diaria es baja por producción limitada y no por falta de conexión (análisis independiente de la Casa 104: yield bajo desde el 24-sep, asociado a consumo bajo y batería llena).

**Regla:** el punto «Casas en operación plena» ya no menciona la Casa 104 ni pide confirmar la conexión de sus paneles. Las demás casas de `"incluir"` con menos de 5 kWh en la ventana (Casas 35, 57 y 447p) siguen con el punto, tal como estaba.

**Cómo se aplicó:** `exclusiones.json` → lista nueva `"paneles_conectados"` (`[{"casa", "fecha", "nota"}]`; hoy la Casa 104, 2026-11-05); `paneles_confirmados()` en `reporte_diario.py`; `reporte_html.py` quita esas casas del punto. Probado con los datos del 5-nov: con la lista, el reporte trae 6 puntos (sin ese) y el resto no cambia; sin la lista, vuelve a salir el punto con la Casa 104 (3,4 kWh). La casa sigue en el reporte para todo lo demás: su generación baja sigue saliendo en «Rendimiento» (baja vs patrón, producción limitada) y en las cifras del portafolio, y si algún día el contador no sumara generación, la alerta «sin producción» de «Rendimiento» la marcaría.

**Dónde está el código:** `paneles_confirmados` en `reporte-diario/reporte_diario.py`, el punto en `reporte-diario/reporte_html.py` y la lista en `reporte-diario/exclusiones.json`.

## 2026-11-05 — La Casa 73 es de Llanos de Pance (dato del usuario)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Dato del usuario (5-nov):** «la casa es de llanos de pance», sobre la Casa 73, que el reporte agrupaba en Reservas de Pance por la zona de uno de sus dispositivos.

**Qué había (lectura de Metrum del 5-nov):** de los cuatro dispositivos de la Casa 73, solo el inversor (`HP315K2HWC290038`, Livoltek HP3-15KL2) trae `zone = RESERVAS DE PANCE`; sus dos medidores y su gateway traen `LLANOS DE PANCE`, y las coordenadas del gateway la ubican a unos 3 km de Reservas de Pance. El generador tomaba la zona del primer dispositivo que la tenía (el inversor) y solo el mapa usaba la del gateway. Es la única casa de los 53 sistemas cuya zona difiere entre sus dispositivos.

**Regla:** la zona (conjunto) de cada casa es la de su gateway, en todo el reporte. Aplicado en `construir_sistemas` de `reporte-diario/reporte_diario.py`. El único sistema que cambia es la Casa 73; Reservas de Pance pasa de 23 a 22 casas en las tablas por zona («Estado actual de los sistemas» del reporte de interrupciones, probado con el corte del 24-oct 21:00: «Reservas de Pance · 22 sistemas» y «Llanos de Pance · 1 sistema»). El reporte diario no agrupa por zona: no cambia (el mapa ya la mostraba en Llanos de Pance).

**Pendiente, tarea para una persona del equipo (el agente solo lee Metrum):** corregir en Metrum el atributo `zone` del inversor de la Casa 73 a `LLANOS DE PANCE`.

**Efecto en análisis previos:** el análisis independiente de la Casa 104 comparó su yield con 22 casas «de Reservas de Pance» que incluían a la Casa 73; con la zona correcta son 21 pares. No se rehízo; queda por decidir si el usuario lo pide.

**Dónde está el código:** `construir_sistemas` en `reporte-diario/reporte_diario.py` (sección «Mapa de los sistemas» del README).

## 2026-11-11 — Casa 205 entra al reporte (a pedido del usuario)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** «Por favor de ahora en adelante incluye la casa 205 de Terra en los reportes» (11-nov), el mismo día en que pidió incluirla en el tablero de baterías (artifact aparte).

**Qué la originó:** la Casa 205 (Terra by Kaia, Barranquilla; Livoltek HP3-15KL2, con datos de batería desde el 27-oct) estaba fuera como casa nueva en pruebas y estabilización y sin kWp (entrada del 2026-10-20). El usuario pide ahora que entre al reporte, tal como esa entrada prevé («hasta que yo te lo pida»).

**Cómo se aplicó:**
- `exclusiones.json` → la Casa 205 pasa a `"incluir"`: sin su kWp en `potencia_instalada.json`, la regla de casa nueva (`MOTIVO_NUEVA`) la volvería a dejar fuera.
- Sin kWp, la casa entra con cortes, respaldo, baterías, exportación, comunicación y generación por balance de medidores, pero sin yield ni % del patrón (no se inventa un kWp): en «Rendimiento» figura con «— kWp». El medidor de yield no la cuenta; la cobertura solar sí.
- Sistemas esperados en el resumen JSON: 50 (antes 49); `solo_baterias` sigue vacío. Siguen fuera los pilotos y las casas nuevas sin kWp: hoy la Casa 6 y la Casa 300 (nueva en Terra by Kaia, apareció en Metrum el 10-nov). La rutina diaria se actualizó con esas cifras.
- Pendiente: el kWp de la Casa 205. Cuando llegue, agregarlo a `potencia_instalada.json` (clave en minúsculas, `casa 205`) y quitarla de `"incluir"`; entonces tiene yield y alerta «baja vs patrón».
- El tablero de baterías (artifact aparte) ya la incluye desde el 11-nov.

**Efecto con los datos del 11-nov (ventana 10-nov 07:00 a 11-nov 07:00):** el reporte pasa de 49 a 50 sistemas y los excluidos quedan en los pilotos y las Casas 6 y 300. La Casa 205 generó 22,5 kWh el 10-nov, exportó 0,01 kWh, importó 2,1 kWh y su consumo fue de 24,6 kWh (cobertura solar de 91 %). El yield del portafolio casi no cambia (1131 → 1133) porque la Casa 205 no tiene kWp, y no hay cambios en los cortes (3 en 3 eventos).

**Dónde está el código:** rama `nombre in manual_in` de `motivo_exclusion` en `reporte-diario/reporte_diario.py`; lista en `reporte-diario/exclusiones.json`.

## 2026-11-15 — La Casa 63 de Barranquilla (nueva) queda fuera del reporte; el registro distingue por ciudad las casas del mismo nombre (a pedido del usuario)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** «No, cuando yo te diga es que vas a agregar esas casas nuevas al reporte, ya que las que van entrando están en pruebas de estabilización» (13-nov) y, sobre la Casa 63 de Barranquilla, «Dejala por fuera yo te dije que las vas a incluir es cuando yo te diga» (15-nov). Confirma la regla del 2026-10-20: las casas nuevas no entran al reporte hasta que el usuario lo pida.

**Qué la originó:** el 13-nov a las 11:03 se dio de alta en Metrum una «Casa 63» en Barranquilla (Terra by Kaia; inversor HP310K2HWC290030 sin marca en los atributos, medidor de red y gateway IN42621813, sin medidor solar), y ya existía una Casa 63 en Cali (Reservas de Pance, Deye, 3,57 kWp). El generador reconocía la casa nueva solo por el nombre (`nombre not in KWP`), así que la de Barranquilla no se veía como nueva y habría entrado al reporte del lunes 16-nov como un sistema más, con los 3,57 kWp de la de Cali. Ponerla en `"fuera"` por nombre habría sacado también a la de Cali.

**Cómo se aplicó:**
- `potencia_instalada.json`: la clave `casa 63` pasa a `casa 63 (cali)` (un nombre repetido en otra ciudad lleva la ciudad en el registro).
- `reporte_diario.py`: nueva `kwp_de(s)`, que busca primero `nombre (ciudad)` y, si el nombre tiene claves con ciudad en el registro, no usa el nombre solo para las demás ciudades. `motivo_exclusion` y `analizar` la usan: la casa que no está en el registro sigue saliendo con `MOTIVO_NUEVA`. `mapas_base.py` e `irradiancia_goes.py` también la usan (antes filtraban por nombre).
- Los nombres de `"fuera"`, `"excluir"` e `"incluir"` en `exclusiones.json` pueden llevar la ciudad: `"Casa 63 (Barranquilla)"` vale solo para esa ciudad; sin ciudad valen para todas. Hoy no hace falta ninguna entrada; queda para cuando el usuario pida incluirla.
- Para incluir la Casa 63 de Barranquilla cuando el usuario lo pida: agregar `"casa 63 (barranquilla)": kWp` al registro, o `"Casa 63 (Barranquilla)"` a `"incluir"` si aún no hay kWp.
- La rutina diaria se actualizó: hoy siguen fuera las Casas 6, 124 y 300 y la Casa 63 de Barranquilla (nuevas y sin kWp).

**Efecto (corrida de prueba con la ventana del 14-nov 07:00 al 15-nov 07:00):** `sistemas` sigue en 50 y `solo_baterias` vacío; `excluidos` lista los dos pilotos y las Casas 6, 63 (Barranquilla), 124 y 300, estas cuatro con el motivo «casa nueva en pruebas y estabilización»; la Casa 63 de Cali sigue en el reporte con 3,57 kWp y es la única «Casa 63» de las tablas.

**Dónde está el código:** `kwp_de` y `motivo_exclusion` en `reporte-diario/reporte_diario.py`; registro en `reporte-diario/potencia_instalada.json`.

## 2026-11-20 — Un hueco de tensión que cruza un corte cuenta en ese corte (corrección del reporte del 20-nov, a pedido del usuario)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** «Seguro que la casa 18Ap tuvo 100% de respaldo ?» y, después, «Por favor revisa bien todos los datos y corrige porque ya no me genera confianza presentar ese reporte» (20-nov).

**Qué la originó:** el reporte del 20-nov (ventana 19-nov 07:00 a 20-nov 07:00) mostró a la Casa 18Ap (Turbaco) con «Respaldo total, vio 0 s, 100 %» en el corte de las 21:56 del 19-nov, pero la casa estuvo sin tensión 1 h 52 min (20:45:54 a 22:38:23). Esa tarde, el medidor de red de la casa registró `po` 19:57:21 y `pr` 20:07:03; después, subtensión (`uv1`, `uv3`), neutro faltante (`mn`) y secuencia de fases invertida (`rps`) hasta las 21:54; `po` 21:56:08 y `pr` 22:38:02, con tensión normal (`nv1`, `nv3`) a las 22:38:03. Con la red degradada el inversor alimentó la casa con la batería hasta que llegó a 15 % (20:45) y se apagó; volvió a las 22:40.

**Causa:** `repartir_huecos` solo asociaba un hueco de tensión de la casa a un corte si empezaba cerca de su inicio, dentro de él o hasta 10 min después de que terminó. El hueco de la 18Ap empezó entre dos cortes (a casi 39 min del anterior), así que quedó entero como «hueco sin corte asociado» y el corte de las 21:56, que la casa vivió a oscuras, salió con 0 s y 100 %. Eso contradecía la regla de que ningún corte sale con 100 % si la casa estuvo a oscuras durante él. El barrido de los reportes diarios del 5 al 20-nov con el generador anterior encontró un único hueco que cruzaba un corte de su casa: el de la Casa 18Ap del 20-nov.

**Cómo se corrigió:**
- `repartir_huecos`: un hueco que empieza fuera de todo corte pero cruza cortes posteriores de la misma casa cuenta, dentro de cada uno de esos cortes, como «durante» (y «al volver» lo que sigue tras el último); solo su cabeza, antes del primero, queda como «sin corte asociado». Probado con casos sintéticos (hueco entre cortes que no cruza ninguno, dentro de un corte, al caer, 5 min después de un corte, cruzando dos cortes): el comportamiento anterior no cambia.
- `soc_ult` y `run_ult` (SOC y estado del inversor «al corte del reporte») usan solo datos hasta `W1`. Al regenerar después del corte entraban datos de hasta 10 min posteriores (p. ej. de las 07:09); la rutina, que genera a las 06:51, no tenía ese efecto.
- README actualizado.

**Auditoría independiente (con consultas nuevas a Metrum):** coinciden con el reporte, para los 50 sistemas: generación del día (balance de cierres, 733,5 kWh), importación (377,2 kWh), exportación (1,46 kWh) y consumo de la ventana, SOC al corte (33 casas en reserva), hora de batería llena, fallas del inversor (6 casas; `igf` ×513, `bsuf` ×109) y la conservación del tiempo sin tensión (todo el hueco de cada casa queda en un corte o sin corte asociado, sin pérdidas ni dobles conteos). Las 32 filas de «Detalle por corte» y las de Rendimiento y Exportación del HTML coinciden con los datos.

**Efecto en el reporte del 20-nov:** respaldo global 97,4 % → 92,3 %; cortes sin hueco 19 → 18; la Casa 18Ap pasa de «Respaldo total» a «Caída durante el respaldo» (0 %; 42 min 15 s sin tensión en el corte; «SOC 15 %: revisar inversor»); su hueco sin corte asociado baja de 1 h 52 min a 1 h 10 min (la cabeza). Al regenerar con datos hasta las 07:00, las baterías en reserva pasan de 34 a 33 (la Casa 111 deja de estar en 20 %) y la importación de 375 a 377 kWh.

**Pendiente (decisión del usuario):** entre 20:07 y 21:54 los medidores de red de Turbaco registraron subtensión, neutro faltante y secuencia de fases invertida; el reporte cuenta ese periodo como red presente (umbral < 5 V), aunque siete inversores entraron en falla o standby (`igf`, `bsuf`). Falta decidir si esas condiciones deben contarse como corte o mostrarse en el reporte.

**Dónde está el código:** `repartir_huecos` y `analizar` (`soc_ult`, `run_ult`) en `reporte-diario/reporte_diario.py`.

## 2026-11-23 — Las Casas 63 de Barranquilla y 124 entran al reporte; kWp de la Casa 205 (a pedido del usuario)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** «la potencia instalada de la 205 es 5,95kWp, por favor para los siguientes reportes incluye las casas 63 (2,97kWp) y 124 (5,95kWp)» (23-nov), después de preguntar por qué el gráfico de yield mostraba solo 5 de los 7 sistemas de Barranquilla (faltaban la Casa 205, sin kWp, y la Casa 101, sin datos desde el 20-nov 17:00).

**Qué la originó:** la Casa 205 seguía sin kWp (pendiente de la entrada del 2026-11-11), y las Casas 63 de Barranquilla (entrada del 2026-11-15) y 124 estaban fuera como casas nuevas en pruebas y estabilización, a la espera de que el usuario pidiera incluirlas.

**Cómo se aplicó:**
- `potencia_instalada.json`: `casa 205` = 5,95, `casa 124` = 5,95 y `casa 63 (barranquilla)` = 2,97 (el registro pasa de 49 a 52 casas). Con su kWp en el registro dejan de ser «casa nueva» y entran como sistemas con FV normales.
- `exclusiones.json`: la Casa 205 sale de `"incluir"` (ya no hace falta; mismo trámite que la Casa 101). Siguen en `"incluir"` las Casas 35, 57, 104 y 447p.
- Nombre único en el reporte (`construir_sistemas` en `reporte_diario.py`): con las dos Casas 63 dentro del reporte, el nombre dejó de servir como identificador (tablas, gráficas, tarjetas y diccionarios del HTML lo usan como clave). Si el mismo nombre de Metrum existe en más de una ciudad, la de la primera ciudad (CALI, TURBACO, BARRANQUILLA, CARTAGENA) conserva el nombre y las demás llevan el sufijo de su ciudad (`ABREV_CIUDAD`: CLO, TBC, BAQ, CTG): «Casa 63» es la de Cali (Reservas de Pance) y «Casa 63 BAQ» la de Barranquilla (Terra by Kaia). `casa_md` conserva el nombre de Metrum y con él buscan `kwp_de`, `motivo_exclusion` y `motivo_evento_fuera`, así que el registro (`casa 63 (cali)`, `casa 63 (barranquilla)`) y las listas de `exclusiones.json` no cambian.
- Sistemas esperados en el resumen JSON: 52 (antes 50); `solo_baterias` vacío; `excluidos` trae los dos pilotos y las casas nuevas sin kWp: hoy las Casas 6, 230 y 300 (Barranquilla). La rutina diaria se actualizó con esas cifras.

**Efecto (corrida de prueba con la ventana del lunes 20-nov 07:00 → 23-nov 07:00):** `sistemas` 50 → 52; los 105 cortes y 11 eventos no cambian y las filas de la Casa 63 de Cali son idénticas a las del reporte publicado. Casa 63 BAQ (Livoltek HP3-10KL2, 2,97 kWp): 24,4 kWh en 3 días, yield 999 kWh/kWp·año, 76 % del patrón (baja vs patrón). Casa 124 (Livoltek HP3-15KL2, 5,95 kWp): 70,8 kWh, 1448, 109 %. Casa 205 (5,95 kWp): 69,7 kWh, 1425, 108 %. La generación del portafolio pasa de 2396 a 2573 kWh y el yield proyectado de 1101 a 1126 kWh/kWp·año. El gráfico de yield pasa de 48 a 51 puntos (la Casa 101 sigue sin yield porque no tiene datos).

**Dónde está el código:** `construir_sistemas`, `kwp_de`, `motivo_exclusion` y `motivo_evento_fuera` en `reporte-diario/reporte_diario.py`; registro en `reporte-diario/potencia_instalada.json`; lista en `reporte-diario/exclusiones.json`.

## 2026-11-25 — Reporte de interrupciones de un solo conjunto (`--zona`) y de una sola interrupción (`--inicio`) (a pedido del usuario)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** «Genérame un reporte de la última interrupción que hubo en Terra» y, al recibir el reporte de todo Barranquilla, «yo dije claramente que el reporte era solo del conjunto Terra, no de todos los sistemas de Barranquilla» (25-nov).

**Qué la originó:** `--solo-interrupciones` solo sabía de ventanas de día completo y de todo el portafolio. El primer intento salió como «Interrupciones de hoy · Barranquilla»: 52 sistemas y 4 ciudades en el encabezado, el estado actual con Castellana Real y Gerona Club House, y los dos cortes del día (09:02 y 10:24) en vez de la última interrupción.

**Regla:** cuando el usuario nombre un conjunto (Terra, Reservas de Pance…), el reporte es solo de ese conjunto: no se mezclan los demás sistemas de la ciudad. Cuando pida «la última interrupción», la ventana es solo la de ese evento (empieza unos minutos antes del primer corte y termina ahora), no el día completo.

**Cómo se aplicó:**
- `--zona "Terra by Kaia"` (solo con `--solo-interrupciones`; sin importar tildes ni mayúsculas): `main()` deja en `SYS` solo los sistemas de esa zona (la del gateway) justo después de `construir_sistemas`, así que no se consultan ni se cuentan los demás (cifras, eventos, estado actual, mapa). Si la zona no existe, lista las zonas de Metrum. Las casas nuevas siguen fuera por `exclusiones.json`.
- En el HTML el conjunto ocupa el lugar de la ciudad: `ALIAS_CIUDAD`, `_nc` y `_nc_corto` en `reporte_html.py` sustituyen a `ciudad.title()` en títulos, tablas, tarjeta «Por conjunto», eventos, mapa de calor y línea de tiempo (sin zona, el alias está vacío y el resultado es idéntico al de antes; comprobado con la misma ventana, solo difieren tres datos de las 11:20 y 11:22 que llegaron después). El rótulo superior dice el conjunto y el número de sistemas.
- `--inicio` con `--solo-interrupciones` ya acotaba la ventana; ahora «Límites del análisis» dice el periodo real y no «desde las 00:00 de hoy».
- Arreglos de texto de paso: «1 evento» en vez de «1 eventos» en la tarjeta de sistemas con cortes; «Cada dato del inversor lleva su hora» en lugar de «muestras cada 15 min» en el estado actual, y «cada minuto o cada 15 min, según el sistema» en «Límites del análisis» (desde el 21-oct los sistemas pasan a datos cada minuto).

**Efecto (Terra by Kaia, corte del 25-nov 10:24, ventana 10:15 → 11:37):** 7 sistemas (Casas 24, 63 BAQ, 101, 124, 155, 205 y 287; las Casas 230 y 300 son nuevas y siguen fuera), 1 evento de 34 s: 4 con respaldo total, 2 con transferencia (101: 15 s, 124: 14 s) y 1 sin respaldo (Casa 205, 59 s).

**Dónde está el código:** `--zona` en `main()` de `reporte-diario/reporte_diario.py`; `ALIAS_CIUDAD`, `_nc`, `_nc_corto`, `ZONA_REP`, `kick_int`, `lim_ventana` y `lim_zona` en `reporte-diario/reporte_html.py`.

## 2026-11-26 — El reporte diario de operación solo incluye interrupciones de 2 min o más (a pedido del usuario)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** «Por favor de ahora en adelante en los reportes diarios de operación solo vas a incluir las interrupciones mayores o iguales a 2 min» (26-nov).

**Qué la originó:** el reporte diario contaba todos los cortes de red, también los de unos segundos (microcortes del medidor de red). El del 26-nov traía 35 cortes en 11 eventos en 9 de 52 sistemas; casi todos duraron menos de 1 min (los de Barranquilla, de 33 a 34 s) y tapaban el único corte largo del día (Cali, 25-nov 14:25, 14 min 12 s).

**Regla:** en el reporte diario solo se cuentan las interrupciones de red de 2 min o más. La duración es la del corte completo (de `po` a `pr`), no la parte que cae dentro de la ventana. El corte en curso (sin `pr`) siempre entra: aún no se sabe cuánto va a durar y es lo más urgente. El mismo mínimo vale para los huecos de tensión sin corte de red asociado. El reporte de interrupciones bajo demanda (`--solo-interrupciones`) no filtra por defecto.

**Cómo se aplicó:**
- `MIN_INTERRUPCION_S` en `reporte_diario.py` (0 en el módulo; `main()` lo fija en 120 s en el reporte diario y en 0 en `--solo-interrupciones`). Nueva opción `--min-interrupcion SEGUNDOS` para fijarlo a mano en cualquiera de los dos (`--min-interrupcion 0` devuelve el comportamiento anterior).
- El filtro está en `analizar()`, después de `repartir_huecos`: `R["cortes"]` solo trae los cortes de la duración mínima (o en curso) y `R["huecos_fuera"]` los huecos sin corte de esa duración. Así todo lo demás (puntos relevantes, eventos de red, por ciudad, «Por sistema», respaldo, baterías durante el corte, mapa y `resumen_diario.json`) ya ve solo esas interrupciones, y los huecos de un corte descartado no reaparecen como huecos sin corte asociado.
- Textos de `reporte_html.py`: «sistemas tuvieron cortes de red de 2 min o más», «Ningún sistema registró cortes de red de 2 min o más en la ventana», «huecos de tensión de 2 min o más sin un corte de red asociado» y la nota «Solo se incluyen los cortes de 2 min o más; un corte en curso siempre entra» junto a la definición de corte. Ya no sale «microcortes de menos de 1 min» ni «incluidos los de pocos segundos». Concordancia de «1 sistema tuvo» y «1 corte no dejó ningún hueco».

**Efecto (ventana del 26-nov 07:00):** antes 9 de 52 sistemas con cortes, 35 cortes, 11 eventos y 7 huecos sin corte de 10 s o más; ahora 1 de 52 sistemas, 1 corte (Cali, 25-nov 14:25, 14 min 12 s, respaldo del 100 %), 1 evento y ningún hueco sin corte. Los 52 sistemas y las exclusiones no cambian.

**Dónde está el código:** `MIN_INTERRUPCION_S`, `analizar()` y `main()` en `reporte-diario/reporte_diario.py`; `min_txt`, `umbral_h`, `nota_min` y `pocos_seg` en `generar()` de `reporte-diario/reporte_html.py`.

## 2026-11-27 — La interrupción de la Casa 48PC del 26-nov fue la instalación del VTI: fuera del reporte (a pedido del usuario)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario:** «por favor excluyeme del reporte la interrupción de la 48PC, a esa hora estaban instalando el VTI en esa casa y por eso desenergizaron» (27-nov).

**Qué la originó:** el reporte del 27-nov (ventana del 26-nov 07:00 al 27-nov 07:00) traía un solo corte de 2 min o más: Cali, Casa 48PC, 26-nov de 15:21 a 15:31 (9 min 44 s), con veredicto «Sin respaldo» (3,9 %; la casa vio 9 min 21 s sin tensión con la batería en 96 %). No era una falla: estaban instalando el VTI y desenergizaron la casa a propósito.

**Regla:** los cortes y huecos de tensión que son maniobras del equipo (visitas técnicas, instalación de equipos como el VTI) no se cuentan como fallas: se descartan con `eventos_fuera` de `exclusiones.json`, con su motivo, y quedan listados en `eventos_descartados` del resumen JSON.

**Cómo se aplicó:** una entrada nueva en `eventos_fuera`: Casa 48PC, de `2026-11-26T15:15` a `2026-11-26T15:45` (hora de Bogotá), que cubre el corte (15:21) y el hueco de tensión de la casa (15:22).

**Efecto (ventana del 27-nov 07:00):** de 1 corte en 1 de 52 sistemas a ningún corte de 2 min o más: el reporte dice «Ningún sistema registró cortes de red de 2 min o más en la ventana» y `eventos_descartados` trae el corte y el hueco de la Casa 48PC. El resto de las cifras no cambia (generación 818 kWh, yield 1061, cobertura 67 %). Sin cortes no salen el semáforo del respaldo, el mapa de calor ni el SOC del corte: es normal.

**Dónde está:** `reporte-diario/exclusiones.json` (`eventos_fuera`).

## 2026-11-27 — Meta de generación y patrón de yield por mes: el 100 % del yield patrón × el factor del mes (a pedido del usuario)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario (27-nov):** pidió una meta fija de generación diaria «de acuerdo a los yield que manejamos» y eligió la meta del 100 % del yield patrón con alerta en 90 % «porque el yield patrón con el que nos estamos midiendo ya tiene un recorte del 10 %». También dijo que le gusta la meta por mes «porque no todos los meses es la misma generación» y lo confirmó: «Quiero esa opción 3 de la meta por mes». El factor mensual se aplicó tanto a la meta de generación del portafolio como al «% del patrón» de cada sistema (así los medidores de generación y de yield dan el mismo %), que era lo recomendado y el usuario no lo objetó.

**Qué la originó:** el medidor «Generación FV» se comparaba con la mediana de la generación total de los días previos: una referencia que se mueve con el desempeño reciente y no dice si el portafolio cumple lo esperado según el yield patrón. Y el patrón anual, sin estacionalidad, hacía ver bajo al portafolio en octubre y noviembre (sobre todo en la costa).

**Regla:** el patrón de un día es el yield patrón anual de la región (Cali 1188, costa 1323 kWh/kWp·año) × el factor de su mes. Meta diaria de un sistema = kWp × patrón × factor del mes ÷ 365; la del portafolio es la suma, multiplicada por los días de la ventana (el lunes, 3, cada día con el factor de su mes: una ventana que cruza dos meses los mezcla). La marca tenue y la alerta están en el 90 % de la meta (`YIELD_ALERTA`), igual que el yield. El «% del patrón» de cada sistema, la alerta «baja vs patrón», el medidor y la gráfica de yield, el mapa y la tarjeta por ciudad usan el mismo patrón del mes. El promedio anual de los factores es 1, así que la meta anual no cambia: 966 kWh/día con los 52 sistemas (281,5 kWp: Cali 480 y costa 485).

**Factores mensuales (`FACTOR_MES` en `reporte_diario.py`):** irradiación horizontal media del mes ÷ la del año (ponderada por los días de cada mes), por región; promedio de PVGIS-NSRDB (2005-2015) y NASA POWER (climatología) de cada ciudad, y la costa pondera Turbaco, Barranquilla y Cartagena por su kWp. Cali: ene 1,00, feb 1,01, mar 0,99, abr 1,02, may 0,98, jun 0,98, jul 1,03, ago 1,05, sep 1,06, oct 1,01, nov 0,94, dic 0,94. Costa: ene 1,06, feb 1,13, mar 1,12, abr 1,05, may 0,97, jun 1,00, jul 1,03, ago 1,00, sep 0,95, oct 0,88, nov 0,86, dic 0,96. Meta del portafolio (kWh/día): ene 993, feb 1036, mar 1021, abr 999, may 944, jun 957, jul 997, ago 987, sep 968, oct 909, nov 868, dic 914. Son valores climatológicos aproximados (irradiación horizontal, no generación real); con 12 meses de datos propios se pueden reemplazar (editar `FACTOR_MES`; con todos en 1 vuelve el patrón anual sin estacionalidad).

**Cómo se aplicó:** en `reporte_diario.py`: `FACTOR_MES`, `MESES_LARGO`, `region_yield`, `factor_mes` y `patron_ventana(ciudad, meses)`. En `generar()` de `reporte_html.py`: `meses_v` (mes de cada día completo de la ventana), `R["patron"]` (patrón del mes de los días con dato de cada sistema), `pv_pat` = meta de la ventana (`meta_gen_dia` × `ndias`; `meta_gen_kwh` en el resumen JSON) y `pv_med`, la mediana de los días previos, solo como referencia. El medidor, la tarjeta de generación y el punto «Rendimiento» dicen «meta» («818 kWh en 1 día (94 % de la meta de noviembre, 868 kWh; −3 % frente a la mediana de los días previos)»); la columna de la tabla es «Frente al patrón del mes» y la fila de cada ciudad trae el patrón del mes («Cali · yield patrón de noviembre 1120 kWh/kWp·año (1188 × 0,94)»).

**Efecto (ventana del 27-nov 07:00):** generación 818 kWh = 94 % de la meta de noviembre (868 kWh); yield 1061 frente a un patrón del mes de 1126 = 94 %; sistemas con producción baja: 25 (con el patrón anual eran 31). En los últimos 15 días el portafolio generó entre 653 y 920 kWh/día: con la meta de noviembre, mediana del 96 % (12 de 15 días al 90 % o más); con el patrón anual (966) era 86 % (5 de 15).

**Dónde está el código:** `FACTOR_MES`, `patron_ventana` y `YIELD_PATRON` en `reporte-diario/reporte_diario.py`; `METAS`, `meses_v`, `pv_pat` y `meta_gen_dia` en `generar()` de `reporte-diario/reporte_html.py`.

## 2026-11-30 — El reporte diario ya no lleva la hora de generación (a pedido del usuario)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario (30-nov):** «Por favor elimina esto del reporte "Generado 06:52"».

**Qué la originó:** la línea de datos del encabezado del reporte diario terminaba en «Generado 06:52», la hora a la que corrió la rutina (antes del corte de las 07:00).

**Regla:** el encabezado del reporte diario no lleva la hora de generación. Esto reemplaza lo que decían las entradas del 7 y el 8 de octubre (la hora de generación se conservaba en la línea de datos del encabezado). El título de la página y el título principal siguen sin hora, y la hora del corte del reporte (la de la ventana, 07:00) sigue en el título de la gráfica de baterías. El reporte de interrupciones bajo demanda (`--solo-interrupciones`) conserva su «Generado HH:MM»: el usuario pidió quitarlo solo del reporte diario.

**Cómo se aplicó:** se quitó `<span>Generado …</span>` de la línea de datos del encabezado del reporte diario. El reporte del 30-nov se republicó sin esa línea, con los mismos datos de las 06:52. En la rutina diaria, ya no se espera «Generado HH:MM» en el encabezado: si aparece, es un error del generador.

**Dónde está el código:** plantilla `pagina` del reporte diario en `generar()` de `reporte-diario/reporte_html.py` (la del reporte de interrupciones no cambia).

## 2026-12-01 — La Casa 2 de Barranquilla (nueva) queda fuera del reporte; una casa nueva de nombre repetido no hereda el kWp de otra ciudad (a pedido del usuario)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario (1-dic):** «ya estoy cansado de decirte que cuando veas una casa nueva no la incluyas en el reporte hasta que yo te lo pida, porq esas casas que energizan deben pasar primero por un periodo de pruebas». Confirma por tercera vez la regla del 2026-10-20 (ya repetida el 13 y el 15-nov): las casas nuevas no entran al reporte hasta que el usuario lo pida.

**Qué la originó:** el reporte de las 06:51 del 1-dic salió con 53 sistemas en vez de 52. La sobrante era la «Casa 2 BAQ» (Las Palmeras, Barranquilla), una casa nueva con el mismo nombre que la Casa 2 de Cali (Reservas de Pance, 7,14 kWp). El registro `potencia_instalada.json` tenía la clave `casa 2` sin ciudad, y `kwp_de` solo protegía a los nombres repetidos que ya tenían claves con ciudad (`casa 63 (cali)`), así que la de Barranquilla heredó los 7,14 kWp de la de Cali, no salió como casa nueva y entró al reporte (batería, exportación, un corte de 9 min 53 s y la meta de generación del portafolio, 890 kWh en vez de 868). La rutina decía «avísalo al final y no la excluyas tú» y se publicó así.

**Regla:** una casa nueva (la que Metrum tiene y no está en el registro de las casas en operación) no entra al reporte hasta que el usuario lo pida, y eso incluye a la que repite el nombre de una casa de otra ciudad. Si en el resumen aparece una casa que no se conoce (`sistemas` mayor que 52), es una casa nueva: no se deja en el reporte publicado. Se le avisa al usuario.

**Cómo se aplicó:**
- `potencia_instalada.json`: la clave `casa 2` pasa a `casa 2 (cali)`, como se hizo con la Casa 63 el 15-nov.
- `construir_sistemas` (`reporte_diario.py`) marca cada sistema con `nombre_repetido` (el nombre de Metrum existe en más de una ciudad) y `primera_ciudad` (la que conserva el nombre en el reporte), y `kwp_de` devuelve `None` para la casa de nombre repetido que no es de la primera ciudad aunque el registro tenga el nombre solo. Así, ninguna casa nueva de nombre repetido hereda un kWp ajeno: sale con `MOTIVO_NUEVA`, sin tener que acordarse de poner la ciudad en el registro.
- Error que salió a la luz: `main()` sacaba de `SYS` las casas excluidas con su nombre del reporte (`del SYS[(ciudad, casa)]`), pero la clave de `SYS` es el nombre de Metrum; con una casa excluida de nombre repetido («Casa 2 BAQ») daba `KeyError`. Ahora borra por la clave original (`claves_fuera`).
- Prueba sin red (`kwp_de`, `construir_sistemas` y `motivo_exclusion` con casas de mentira) y corrida real con la ventana del 30-nov 07:00 al 1-dic 07:00.
- Para incluir la Casa 2 de Barranquilla cuando el usuario lo pida: agregar `"casa 2 (barranquilla)": kWp` al registro, o `"Casa 2 (Barranquilla)"` a `"incluir"` si aún no hay kWp.

**Efecto (ventana del 1-dic 07:00):** `sistemas` 53 → 52; `solo_baterias` vacío; `excluidos` trae los dos pilotos y las Casas 2 BAQ, 6, 230 y 300 («casa nueva en pruebas y estabilización»); cortes de 2 min o más 2 → 1 (solo la Casa 18PR, Cali); meta de generación del portafolio 890 → 868 kWh; exportación 1,0 → 0,6 kWh (la Casa 2 BAQ encabezaba el ranking con 0,4). El reporte publicado se reemplazó por la versión sin la casa.

**Dónde está el código:** `kwp_de` y `construir_sistemas` en `reporte-diario/reporte_diario.py`; `claves_fuera` en `main()`; registro en `reporte-diario/potencia_instalada.json`.

## 2026-12-02 — Pruebas en la Casa 205: sus interrupciones desde las 15:16 del 1-dic salen del reporte (a pedido del usuario)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario (2-dic):** «Por favor incluye las interrupciones, deja por fuera la interrupciones de la 205 de las 15:16 en adelante porq Estabamos haciendo pruebas». La dio después de preguntar si hubo interrupciones de menos de 2 min en la ventana del reporte.

**Qué la originó:** el reporte de las 06:51 del 2-dic (mínimo de 2 min) traía 4 cortes en 3 eventos y 3 huecos de tensión de 2 min o más de la Casa 205 sin corte de red asociado (1-dic 15:16, 15:35 y 16:32; el mayor, 13 min 02 s). Con todos los cortes (`--min-interrupcion 0`) la ventana trae 11 cortes en 4 eventos: se suma uno de 35 s en Barranquilla a las 07:15 del 1-dic que afectó a 7 de 9 sistemas (Casas 24, 63 BAQ, 101, 124, 155, 205 y 287; la Casa 205 quedó 54 s sin tensión, respaldo 0 %), y la Casa 205 tuvo 14 huecos de tensión entre las 15:16 y las 18:01.

**Regla:** las interrupciones de la Casa 205 desde las 15:16 del 1-dic no son fallas: el equipo estaba haciendo pruebas. Se descartan con `eventos_fuera` y quedan listadas en `eventos_descartados` del resumen JSON. La exclusión cubre hasta el final de la ventana del reporte del 2-dic (2-dic 07:00); si las pruebas siguen, el usuario lo dirá. Las alarmas `igf` del inversor de la Casa 205 no se tocaron: el usuario habló de interrupciones.

**Cómo se aplicó:**
- `exclusiones.json`: entrada nueva de `eventos_fuera`, Casa 205, de `2026-12-01T15:16` a `2026-12-02T07:00` (hora de Bogotá).
- El reporte del 2-dic se regeneró con `--min-interrupcion 0` (todas las interrupciones, también las de menos de 2 min) y se republicó en el artifact fijo (versión 135). Al preguntarle si eso valía solo para ese reporte, el usuario respondió que también de ahora en adelante: ver la entrada siguiente, que reemplaza la regla del 26-nov (mínimo de 2 min).

**Efecto (ventana del 2-dic 07:00):** 11 cortes en 4 eventos en 9 de 52 sistemas (con el mínimo de 2 min eran 4 cortes en 3 eventos en 4 sistemas); `eventos_descartados` trae los 14 huecos de la Casa 205; queda 1 hueco de tensión de 29 s sin corte asociado (Casa 63 BAQ, 10:40). Los 52 sistemas y las demás exclusiones no cambian.

**Dónde está:** `reporte-diario/exclusiones.json` (`eventos_fuera`).

## 2026-12-02 — El reporte diario vuelve a incluir todas las interrupciones, también las de menos de 2 min (a pedido del usuario)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario (2-dic):** «Por favor incluye las interrupciones» (las de menos de 2 min, después de preguntar si las hubo en la ventana del reporte) y, a la pregunta de si valía solo para ese reporte o de ahora en adelante: «de ahora en adelante tambien».

**Qué la originó:** con el mínimo de 2 min (regla del 26-nov) el reporte de las 06:51 del 2-dic no mostraba un corte de 35 s en Barranquilla (1-dic 07:15) que afectó a 7 de los 9 sistemas de la ciudad (Casas 24, 63 BAQ, 101, 124, 155, 205 y 287); la Casa 205 quedó 54 s sin tensión, con respaldo de 0 %. El usuario quiere ver ese tipo de cortes.

**Regla:** el reporte diario incluye todas las interrupciones de red, de cualquier duración, y los huecos de tensión sin corte de red asociado de 10 s o más. Esto **reemplaza la regla del 26-nov** (solo interrupciones de 2 min o más), que estuvo vigente del 26-nov al 2-dic. La regla de no incluir casas nuevas y las exclusiones de `eventos_fuera` (pruebas, visitas técnicas) siguen igual.

**Cómo se aplicó:**
- `reporte_diario.py`: `MIN_INTERRUPCION_S` queda en 0 por defecto en el reporte diario (antes `main()` lo fijaba en 120 s) y en `--solo-interrupciones`; la ayuda de `--min-interrupcion` lo dice. Con `--min-interrupcion 120` se obtiene el comportamiento del 26-nov.
- `reporte_html.py`: los textos ya cambiaban según `MIN_INTERRUPCION_S`; con 0 dicen «cortes de red» (sin «de 2 min o más») y los huecos sin corte asociado se listan desde 10 s. Solo se actualizó el comentario.
- `README.md`: viñeta de la regla y comando de ejemplo (`--min-interrupcion 120` pasa a ser la opción para filtrar).
- Rutina diaria (prompt del scheduled task): el comando de generación lleva `--min-interrupcion 0` explícito, para no depender de la versión del generador; la viñeta «Solo interrupciones de 2 min o más» se reemplazó por «Todas las interrupciones», y las viñetas de «Por sistema» y de la respuesta ya no dicen «2 min o más».

**Efecto (ventana del 2-dic 07:00):** 11 cortes en 4 eventos en 9 de 52 sistemas (con el mínimo de 2 min eran 4 cortes en 3 eventos en 4 sistemas). Es esperable que, con todos los cortes, los eventos de pocos segundos (como en el reporte del 26-nov, que traía 35 cortes en 11 eventos, casi todos de menos de 1 min) vuelvan a aparecer y a ocupar «Puntos más relevantes»: es lo que el usuario pidió.

**Dónde está el código:** `MIN_INTERRUPCION_S` y `main()` en `reporte-diario/reporte_diario.py`; `min_txt`, `umbral_h`, `nota_min` y `pocos_seg` en `generar()` de `reporte-diario/reporte_html.py`.

## 2026-12-02 — La Casa 230 de Terra by Kaia entra al reporte (a pedido del usuario)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario (2-dic):** «Por favor de ahora en adelante incluye en el reporte la casa 230 de terra».

**Qué la originó:** la Casa 230 (Terra by Kaia, Barranquilla; inversor Deye SUN-15K-SG01HP3) era una casa nueva sin kWp registrado: el generador la dejaba fuera y la listaba en `excluidos` como «casa nueva en pruebas y estabilización», igual que las Casas 2 BAQ, 6 y 300. El usuario pidió incluirla: terminó su periodo de pruebas.

**Regla:** la Casa 230 es un sistema con FV normal del reporte desde el 2-dic: aparece en generación, exportación, baterías, comunicación, cortes y mapa. Como no tiene kWp, no tiene yield ni % del patrón; su generación suma en el total y en la cobertura, pero no cuenta en la meta del portafolio, que se calcula con los kWp. Las Casas 2 BAQ, 6 y 300 siguen fuera hasta que el usuario pida incluirlas.

**Cómo se aplicó:**
- `exclusiones.json`: `"Casa 230 (Barranquilla)"` en `"incluir"` (con la ciudad, por precisión; `incluir` la deja entrar aunque no esté en `potencia_instalada.json`, como pasó con la Casa 205 antes de su kWp).
- `README.md`: la Casa 230 en la lista de `"incluir"` y el reporte con 53 sistemas desde el 2-dic.
- Rutina diaria (prompt): 53 sistemas, la Casa 230 como sistema incluido y `excluidos` con los pilotos y las Casas 2 BAQ, 6 y 300.
- Cuando llegue su kWp: agregar `"casa 230": kWp` a `potencia_instalada.json` y quitarla de `"incluir"` (como la Casa 205 el 23-nov).

**Efecto (ventana del 2-dic 07:00):** `sistemas` 52 → 53 y `solo_baterias` vacío; con la Casa 230 el reporte trae 13 cortes en 5 eventos en 10 sistemas (sin ella, 11 cortes en 4 eventos): el de las 07:15 del 1-dic de Barranquilla pasa a afectar a 8 de 10 sistemas (en la Casa 230, 35 s sin red y la casa vio 1 min 10 s, respaldo 0 %, SOC 20 %) y se suma uno de la Casa 230 a las 12:41 (1 min 06 s, respaldo 100 %). Generación 780 → 789 kWh, cobertura 67,0 → 66,7 %; la meta (914 kWh) y el yield (1025) no cambian.

**Dónde está:** `reporte-diario/exclusiones.json` (`incluir`).

## 2026-12-02 — La Casa 230 tiene kWp: 4,17 (dato del usuario)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario (2-dic):** «tiene una capacidad instalada de 4,17kWp», en respuesta a la entrada anterior (la Casa 230 entró sin kWp y se pidió el dato para dejarla con yield).

**Regla:** la Casa 230 (Terra by Kaia, Barranquilla) queda con 4,17 kWp: es un sistema con FV normal, con yield, % del patrón y aporte a la meta de generación del portafolio, igual que la Casa 205 desde el 23-nov. Se usó el valor del usuario (4,17), como se hizo con la Casa 63 de Barranquilla (2,97).

**Cómo se aplicó:**
- `potencia_instalada.json`: `"casa 230": 4.17` (el nombre no se repite en otra ciudad, así que no lleva la ciudad en la clave).
- `exclusiones.json`: `"Casa 230 (Barranquilla)"` sale de `"incluir"`: con su kWp en el registro ya no es casa nueva.
- `README.md`: la Casa 230 con kWp y las metas de generación con 53 sistemas.
- Rutina diaria (prompt): la Casa 230 como sistema con yield y % del patrón (4,17 kWp).

**Efecto (ventana del 2-dic 07:00):** `sistemas` sigue en 53 y `solo_baterias` vacío. La meta de generación de diciembre pasa de 914 a 928 kWh (+14: 4,17 kWp × 1323 × 0,96 ÷ 365); el yield proyectado del portafolio, de 1025 a 1021 kWh/kWp·año; el medidor de generación sigue en el 85 % de la meta (789 kWh). La Casa 230 sale con 784 kWh/kWp·año, 62 % del patrón del mes: «baja vs patrón, producción limitada en la tarde (batería llena 12:51)»; los sistemas con producción baja pasan de 28 a 29. Metas del portafolio con los 53 sistemas (285,7 kWp; kWh/día): ene 1010, feb 1053, mar 1038, abr 1015, may 958, jun 972, jul 1012, ago 1002, sep 983, oct 923, nov 881, dic 928; promedio anual 981 (Cali 480 y costa 500). Antes, con 52 sistemas: 993, 1036, 1021, 999, 944, 957, 997, 987, 968, 909, 868 y 914 (promedio 966).

**Dónde está:** `reporte-diario/potencia_instalada.json` y `reporte-diario/exclusiones.json`.

## 2026-12-03 — «Posible ausencia» (🧳) en las presentaciones mensuales: 3 días seguidos o más (a pedido del usuario)

**Aplica a:** Generador de Reportes Operativos Periódicos, Analista de Disponibilidad y Reportes.

**Instrucción del usuario (3-dic):** «actualicemos la regla a 3 dias o mas de bajo consumo».

**Qué la originó:** el usuario preguntó por qué la lámina de batería de la presentación de noviembre marcaba casas con 🧳. Al revisar los días que activaban la marca, 7 de las 10 casas tenían un consumo claramente de casa vacía, pero la 18Ap (9,2 y 9,5 kWh/día frente a una línea de 10,2) y la 48PC (24,1 y 27,4 kWh/día frente a 27,6) apenas pasaban la línea con 2 días, y la 124 se marcaba por dos días en cero del arranque del sistema (medidor e inversor sin registrar), no por ausencia.

**Regla:** una casa se marca 🧳 «posible ausencia» cuando, en el periodo de la presentación, tiene **al menos 3 días seguidos** con demanda diaria menor al **50 %** de su propia mediana diaria del periodo.
- Demanda diaria = energía del medidor solar (`CenergyAI`), diferencia de cierres de las 00:00 de Bogotá entre días consecutivos; solo cuentan los días con dato.
- Con menos de 5 días con dato no se evalúa.
- Es una pista automática, no un dato confirmado: avisa que las cifras de batería y consumo de esa casa pueden estar afectadas por una ausencia.
- Antes (presentación de octubre y primera versión de la de noviembre) el mínimo era de 2 días seguidos. Sigue valiendo el resto del criterio.

**Cómo se aplicó (presentación de noviembre):**
- `ausentes(S, frac=0.5, minimo=3)` en el cálculo de la presentación (carpeta de trabajo de la sesión, fuera de este repositorio; hay que reimplementarlo con la regla de arriba si se rehace).
- Textos: la nota de la lámina de batería dice «al menos 3 días seguidos». Las frases que daban por hecha la ausencia de la Casa 104 (lámina de consumo: «posible ausencia del hogar»; lámina de demanda: «posible ausencia») ahora salen solo si la casa está marcada. La nota de la lámina de variación de la demanda cita las casas de octubre marcadas con la regla vigente (57 y 48; la 104 ya no).
- La presentación de octubre ya entregada conserva la regla anterior (2 días): no se rehizo.

**Efecto (noviembre, 1 al 30):** pasa de 10 a 4 casas marcadas: 10, 23, 73 y 76. Salen la 18Ap, 35, 48PC, 63, 104 y 124. Con los datos de octubre (1 al 31) pasaría de 16 a 9 casas.

**Límites conocidos:** la regla compara contra la mediana de la propia casa. Una casa que consume casi nada todo el mes (Casa 104: mediana de 4,4 kWh/día) no se marca con 3 días, y las caídas reales de solo 2 días (Casas 35 y 63 en noviembre) tampoco. En el otro extremo, una casa de alto consumo (48PC: mediana de 55 kWh/día) se marcaba con 2 días tranquilos de 24 a 27 kWh, y por eso se pidió el mínimo de 3.

**Pendiente (decisión del usuario):** los dos días en cero de la Casa 124 (7 y 8-nov) siguen contando como días válidos en la presentación de noviembre (24 en vez de 22), así que su rendimiento sale 9 % bajo (1226 frente a 1337 kWh/kWp·año; 92,6 % frente a 101,1 % del patrón). No se cambió porque el usuario solo pidió la regla de ausencia.

**Dónde está:** esta entrada; el cálculo, en el pipeline de la presentación mensual (`ausentes()`).

## 2026-12-03 — Presentación mensual: solo las casas en operación (53 en noviembre) y línea base de consumo de diseño desde Casas V4 (a pedido del usuario)

**Aplica a:** Generador de Reportes Operativos Periódicos, Analista de Disponibilidad y Reportes.

**Instrucción del usuario (3-dic), al enviar `Casas_V4.xlsx`:** «La presentación solo debe tener las 53 casas que tengo en operación».

**Qué la originó:** `Casas_V4.xlsx` trae 55 casas. Frente a los 53 sistemas en operación, trae de más la Casa 6 (Palmeras, 8,925 kWp), la Casa 300 (Terra, 5,95 kWp) y el Piloto Promigas, y no trae la Casa 63 BAQ.

**Regla:**
- La lista de casas de la presentación mensual es la de los sistemas en operación (53 en noviembre), no la del archivo `Casas_Vx.xlsx`. Las filas del archivo que no están en operación no entran (Casa 6, Casa 300 y Piloto Promigas); un sistema en operación que el archivo no trae (Casa 63 BAQ) se queda, sin línea base de diseño. Va en la misma línea de las reglas vigentes: las casas nuevas no entran hasta que el usuario lo pida y los pilotos se excluyen.
- La línea base de consumo de diseño es la columna «Consumo Mensual Diseño» de la versión más reciente del archivo de casas (hoy `Casas_V4.xlsx`, recibido el 3-dic-2026), tomada solo para las casas en operación.

**Cómo se aplicó (presentación de noviembre):**
- La línea base mensual (`BASE_MES` en `rend.py` de la presentación, carpeta de trabajo de la sesión, fuera de este repositorio) sale de un JSON generado desde la V4 con las 53 casas de la lista (`mk_base_v4.py`). Se recalculó solo el consumo contra el diseño (`recalc_cons_v4.py`) y se comprobó que el resto de los resultados queda idéntico.
- Textos: la nota y el pie de la lámina de consumo, la nota de la Casa 121 CR y la nota del plan de acción pasan de «Casas V3» a «Casas V4»; los conteos y la lista de casas sin línea base salen de los datos.
- Las barras de la lámina de consumo tienen un tope de largo (≈ +88 %): una barra más larga se recorta con una raya blanca y el pie de la lámina lo indica.
- La presentación de octubre ya entregada conserva la línea base de la V3.

**Efecto (noviembre, 1 al 30):** las Casas 101, 124, 205 y 230 entran a la comparación de consumo contra el diseño (52 de 53 casas; solo falta la 63 BAQ). El total pasa de +13,5 % a +16,9 % (33.467 → 36.648 kWh medidos frente a 29.492 → 31.355 de diseño), las casas sobre el diseño de 32 de 48 a 36 de 52 y las que superan +30 % de 15 a 17. Con las mismas 48 casas el total sigue en +13,5 %: la V4 conserva la línea base de esas casas (diferencias de hasta 1 kWh/mes por redondeo; incluye el ajuste de la Casa 78T en 1.226 kWh/mes y la 121 CR en 1.419). Casa 101: 1.536 kWh medidos frente a 425 de diseño (+262 %, cobertura 23 %; la carga del inversor es 0,95 de la del medidor, así que no es un error de medición) y pasa a ser la mayor alza (antes, la Casa 35 con +86 %). Casa 124: +17 % (24 días); Casa 205: +8 %; Casa 230: +31 % (12 días).

**Pendiente (decisión del usuario):** la V4 trae 13,09 kWp para las Casas 9G y 121 CR (22 paneles × 0,595), mientras que `potencia_instalada.json` y la presentación siguen con 12,5. No se cambió: afectaría su yield (−4,5 %) en el reporte diario y en las presentaciones. Casa 230: la V4 trae 4,165 kWp y el registro tiene 4,17 (el valor que dio el usuario).

**Dónde está:** esta entrada; el cálculo, en el pipeline de la presentación mensual (`base_diseno_v4.json`, `rend.py`, `recalc_cons_v4.py`).

## 2026-12-04 — Un inversor que deja de reportar con la red en 0 V cuenta como corte en curso, y su respaldo queda «sin dato» (a pedido del usuario)

**Aplica a:** Generador de Reportes Operativos Periódicos, Analista de Disponibilidad y Reportes, Monitor de Salud de Flota.

**Instrucción del usuario (4-dic):** «ajustalo», respuesta a mi propuesta de que un inversor que calla con la red en 0 V cuente como corte en curso y de republicar el reporte de ese día.

**Qué la originó:** el reporte de las 7:00 del 4-dic (corte de red en Cali desde las 05:14) decía 11 de 53 sistemas con cortes y 9 en curso, y el usuario preguntó por el medidor «Sistemas sin cortes» (42 de 53) y si en Cali no todos los sistemas habían visto el corte de red. Al revisar, 13 casas de Cali (Reservas de Pance: Casas 2, 10, 11, 18, 23, 30, 35, 42, 56, 57, 76, 77 y 104) tenían el inversor sin reportar desde las 05:18–05:58, con la entrada de red en 0 V y la batería en 10–20 %. Sin batería ni comunicación el inversor calla, así que la regla del 6-oct (`voltGrid* < 5 V` con el último dato reciente) ya no las veía, y su medidor de red tampoco había enviado aún el `po`.

**Regla:**
- Un sistema cuenta como corte de red en curso si su inversor dejó de reportar y su último dato dentro de la ventana marcaba menos de 5 V en todas sus fases de entrada de red, siempre que la red no haya vuelto según el medidor de red (ni un `pr` ni una muestra de 90 V o más posterior a la caída). El corte cuenta desde ese último dato; el reporte dice a qué hora dejó de reportar y que desde entonces no se confirma su estado. Si el medidor de red aún no envió el `po`, el inicio se estima con la primera muestra de la racha de 0 V.
- Un inversor que calla con la red normal, o con el medidor de red viendo tensión después de la caída, no cuenta.
- **«Sin dato del respaldo»:** si ese corte abierto no tiene huecos en el medidor solar y el medidor solar no reportó tensión (90 V o más) en la última media hora antes del corte del reporte, no se dice «Respaldo total» (la casa pudo quedar a oscuras sin que su medidor haya enviado aún el evento): el corte queda sin % de respaldo, en gris, y no entra al % de respaldo del reporte, al histograma de «cuánto vio la casa» ni a las medianas por marca. Si el medidor solar sí reportó tensión, vale el veredicto normal.
- Corrección de una condición vieja de «en curso»: un corte abierto (con `po` y sin `pr`) cuenta aunque el medidor de red figure «offline» (la Casa 70 quedaba fuera).

**Hallazgo:** Metrum completa los eventos de los medidores con su hora original cuando el gateway se reconecta. El `po` de las 05:15 (medidor de red) y el de las 05:20 (medidor solar) de esas 13 casas no estaban a las 08:32 y sí a las 09:01. El reporte de las 6:50 solo ve lo que ya llegó, por eso la regla no depende del evento. La red volvió a las 08:33 (`pr` a las 08:32:56–08:32:58 en las casas que se revisaron: 10, 15, 70, 77 y 111).

**Cómo se aplicó:** `reporte-diario/reporte_diario.py` (`analizar`: `sin_reporte`, `sol_obs`, `sin_dato`, `VEREDICTO_SIN_DATO`) y `reporte-diario/reporte_html.py` (puntos, semáforo y línea de tiempo en gris, mapa de calor, mapa de sistemas, tablas y modo `--solo-interrupciones`). `resumen_diario.json` trae `en_curso_sin_reporte` y `cortes_sin_dato_respaldo`. Se comprobó que los reportes del 3-dic, el 2-dic y el lunes 30-nov salen idénticos (solo cambian el CSS del gris y las dos claves nuevas del JSON).

**Efecto (4-dic):**
- Con los datos de las 08:32 (lo que habría visto la rutina): antes, 11 de 53 con cortes, 13 cortes, 9 en curso y respaldo de 99,1 %; ahora, 24 con cortes, 26 cortes y 22 en curso (13 de ellos sin reporte), y el punto de respaldo dice «No se midió el respaldo de 13 cortes abiertos».
- Con los datos completos (desde las 09:01), republicado en el artifact fijo del reporte diario: 24 de 53 con cortes (29 sin cortes), 26 cortes en 3 eventos, 22 sin red al corte (la regla vieja solo contaba 8), respaldo de 44,3 % (11 de 26 cortes sin ningún hueco) y 17 sistemas con la batería en reserva durante un corte (el reporte de las 7:00 decía 4).

**Pendiente (decisión del usuario):** la «causa» de una caída con la batería en 20 % dice «revisar inversor», porque la batería agotada se define con SOC de 12 % o menos (`SOC_AGOTADA`), aunque 20 % es el piso de reserva. No se cambió.

**Dónde está:** `reporte-diario/` (rama `claude/loving-hawking-iwftvn`); README, «Corte en curso» y «Sin dato del respaldo».

## 2026-12-10 — El cambio de inversor de la Casa 205 del 9-dic sale del reporte (a pedido del usuario)

**Aplica a:** Generador de Reportes Operativos Periódicos, Analista de Disponibilidad y Reportes, Monitor de Salud de Flota.

**Instrucción del usuario (10-dic):** «Ese corte de la 205 fue porq estábamos cambiando el inversor, por favor sácalo del reporte», respuesta a mi pregunta de si el corte y los huecos de tensión de la Casa 205 del 9-dic eran pruebas del equipo.

**Qué la originó:** el reporte de las 7:00 del 10-dic traía en la Casa 205 (Terra by Kaia, Barranquilla) un corte de red de 22 min 10 s (9-dic de 15:25 a 15:47, respaldo 100 %) y, antes, cinco huecos de tensión del medidor solar sin corte de red asociado (de 14:06 a 15:07; el mayor, de 14:28:37 a 14:45:23, 16 min 46 s). Era el cambio del inversor de la casa: trabajo del equipo, no una falla de la red.

**Regla:** el corte y los huecos de tensión de la Casa 205 del 9-dic no cuentan. Se descartan por evento con `eventos_fuera` (no sale la casa del reporte), igual que las pruebas de la misma casa del 1-dic y la instalación del VTI de la Casa 48PC el 26-nov.

**Cómo se aplicó:** `reporte-diario/exclusiones.json`, `eventos_fuera`: Casa 205, del 9-dic 14:00 al 9-dic 16:00 (hora de Bogotá, `hasta` excluido). Los seis eventos (el corte y los cinco huecos) quedan en `eventos_descartados` del resumen JSON y no salen en el HTML.

**Efecto (ventana del 10-dic 07:00):** el reporte pasa de 1 corte de red (el de la Casa 205) a ninguno: «Ningún sistema registró cortes de red en la ventana», sin puntos de respaldo.

**Dónde está:** `reporte-diario/exclusiones.json` (`eventos_fuera`); README, `eventos_fuera`.

## 2026-12-10 — Las Casas 2 BAQ, 6, 37, 86 CR y 300 entran al reporte (a pedido del usuario)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario (10-dic):** «Por favor incluye en el reporte las casas que actualmente estaban quedando excluidas, ya pasaron la etapa de pruebas». Después pregunté si las dejaba fijas en el reporte de cada mañana (subiendo el cambio a la rama del generador y actualizando la rutina de las 6:50) y el usuario respondió «Si por favor».

**Qué la originó:** el reporte tenía 53 sistemas y su campo `excluidos` listaba, además de los dos pilotos (Promigas y HUAWEI), cinco casas como «casa nueva en pruebas y estabilización»: Casas 2 BAQ, 6, 37, 86 CR y 300. Terminaron su periodo de pruebas.

**Regla:** las cinco son sistemas con FV normales del reporte desde el 10-dic: generación, yield y % del patrón, exportación, baterías, comunicación, cortes y mapa. Los pilotos siguen excluidos. La regla del 20-oct sigue para las casas que aparezcan después: no entran hasta que el usuario lo pida.

**Cómo se aplicó:**
- `potencia_instalada.json`: las cinco con su kWp (ver la entrada siguiente), así que no pasan por `"incluir"`.
- `README.md`: las cinco casas, la meta de diciembre (de 928 a 1050 kWh/día) y los 58 sistemas.
- Rutina diaria (prompt): 58 sistemas, las cinco casas como sistemas incluidos y `excluidos` solo con los pilotos.

**Efecto (ventana del 10-dic 07:00):** `sistemas` 53 → 58 y `excluidos` solo con los dos pilotos; `solo_baterias` vacío. Meta de generación de diciembre 928 → 1050 kWh; generación 885 kWh (84 % de la meta); yield proyectado 1037 de 1193 (87 %) en 56 sistemas con datos; cobertura 66,5 %. La Casa 300 estaba sin comunicación al cierre de la ventana (sin cierre diario del medidor: no suma generación y aparece en «Comunicación»).

**Dónde está:** `reporte-diario/potencia_instalada.json`; README; rutina diaria (prompt).

## 2026-12-10 — kWp de las Casas 6, 300, 37, 86 CR y 2 BAQ (datos del usuario)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario (10-dic):** «Casa 37 (5,35kwp), casa 86( 8,33kwp), Casa 2 palmeras (6,54kwp)», en respuesta a mi aviso de que tres de las cinco casas incluidas no tenían kWp.

**Qué la originó:** al incluir las cinco casas, solo las Casas 6 y 300 tenían kWp (8,925 y 5,95, de `Casas_V4.xlsx` del 3-dic). La generación de las otras tres sumaba en el total, pero su kWp no entraba a la meta (que se calcula con los kWp), y el reporte marcó «✓ 90 %» de una meta de 980 kWh: un % inflado por ese desfase.

**Regla:** las cinco casas quedan con kWp: Casa 6 (Palmeras) 8,925, Casa 300 (Terra by Kaia) 5,95, Casa 37 5,35, Casa 86 CR 8,33 y Casa 2 BAQ (Las Palmeras) 6,54; suman 35,1 kWp. Tienen yield, % del patrón y cuentan en la meta del portafolio. Los tres últimos valores son los que dio el usuario. Una casa incluida sin kWp suma su generación pero no su meta, así que el % de la meta puede salir inflado mientras no se registre su kWp.

**Cómo se aplicó:** `reporte-diario/potencia_instalada.json`: `"casa 6": 8.925`, `"casa 300": 5.95`, `"casa 37": 5.35`, `"casa 86 cr": 8.33` y `"casa 2 (barranquilla)": 6.54` (con la ciudad en la clave solo la Casa 2, porque ese nombre también existe en Cali). La Casa 6 sale como 8,93 kWp en el reporte.

**Efecto (ventana del 10-dic 07:00):** la meta de generación de diciembre pasó de 928 a 980 kWh con las Casas 6 y 300 y a 1050 con las cinco; la generación (885 kWh) es el 84 % de la meta, no el 90 % de la versión anterior. Con las cinco casas el reporte cuenta 58 sistemas.

**Dónde está:** `reporte-diario/potencia_instalada.json`; README.

## 2026-12-22 — Mapa de calor del respaldo: nota con la causa de cada celda roja (a pedido del usuario)

**Aplica a:** Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Monitor de Salud de Flota.

**Instrucción del usuario (22-dic):** «En esta grafica coloca una nota indicando la causa de la falla del respaldo, ejemplo "Bateria Agotada, SOC x%"», con una captura del mapa «Respaldo de cada casa en los eventos de red» del reporte del 22-dic.

**Qué la originó:** el mapa del 22-dic mostraba tres casas con respaldo de 0 % (Casas 24, 101 y 124) sin decir por qué; las tres tenían la batería en 14–15 % al inicio del corte.

**Regla:** cada celda roja del mapa (respaldo de menos de 90 %) lleva su causa, tomada del corte de la casa con el menor respaldo en ese evento:
- «Batería agotada, SOC x %»: el SOC al inicio del corte era de 20 % o menos (`RESERVA`, la misma reserva de «Baterías en reserva»).
- «Batería agotada durante el corte, SOC x % → y %»: la batería tenía carga al inicio, pero la casa cayó a mitad del corte (hueco «durante») con la batería ya en la reserva.
- «Batería sobre la reserva, SOC x %: revisar inversor»: la batería no se agotó.
- «Sin dato de SOC: revisar inversor».

Si falta el SOC al inicio del corte se usa el último dato registrado antes del corte (se marca con *).

**Cómo se aplicó:** `reporte-diario/reporte_html.py`, bloque del mapa de calor: `_causa_falla` y `_txt_causa`. La causa va en el tooltip de cada celda roja y en la nota «Causa de la falla del respaldo (celdas rojas)» bajo el mapa (CSS `.causa-f`), agrupada por causa, con las casas y su SOC. El mapa, su título, la leyenda y el pie no cambian, ni tampoco ningún cálculo ni el resumen JSON.

**Efecto:** ventana del 22-dic 07:00: «Batería agotada: Casa 24 (SOC 15 %), Casa 101 (SOC 14 %), Casa 124 (SOC 15 %)». Ventana del 4-dic: 14 celdas rojas, todas por batería agotada (SOC de 11 a 20 %). Ventana del 1-dic: tres casas con la batería agotada (SOC de 15 a 19 %) y dos (Casas 18PR y 300) con la batería sobre la reserva (SOC de 34 a 40 %). Comprobado con las corridas del 1 al 21-dic (sin errores) y con el código anterior y el nuevo del 22-dic, uno tras otro: el HTML es idéntico fuera de la nota, los tooltips de las celdas rojas y el CSS agregado, y el resumen JSON es idéntico.

**Pendiente (decisión del usuario):** la nota llama «agotada» al SOC de 20 % o menos (la reserva), mientras la «causa» del veredicto de «Caída durante el respaldo» sigue usando 12 % o menos (`SOC_AGOTADA`; ya estaba anotado como pendiente en la entrada del 2026-12-04). Una caída con la batería entre 13 y 20 % sale «batería agotada» en el mapa y «revisar inversor» en «Por sistema». No se unificaron.

**Dónde está:** `reporte-diario/reporte_html.py` (mapa de calor); README, «Vista rápida».

## 2026-12-23 — Alerta cuando un sistema carga la batería desde la red (a pedido del usuario)

**Aplica a:** Monitor de Salud de Flota, Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos, Líder de Diagnóstico de Fallas.

**Instrucción del usuario (23-dic):** «En los reportes diarios si identificas que algún sistema ha cargado las baterías de la red por favor genérame la alerta».

**Qué la originó:** el reporte no avisaba cuando una batería se cargaba con energía de la red. Metrum no trae una variable de «energía cargada desde la red»: hay que deducirla del balance de potencias.

**Regla:**
- Cada minuto: Pc = potencia con que se carga la batería (`BattPower` con el signo de su marca, W) y Pg = lo que la casa importa de la red por encima de lo que consume = `powerAI` del medidor de red − `powerAI` del medidor solar (lado respaldado = consumo de la casa). El minuto cuenta si Pc y Pg son de 300 W o más; la energía tomada de la red es mín(Pc, Pg) (si parte de la carga viene del FV, Pg queda por debajo de Pc).
- Los minutos se unen en un episodio (huecos de hasta 5 min). Entra al reporte el episodio que dura 10 min o más, toma 0,3 kWh o más de la red, saca de ella al menos la mitad de lo que carga la batería y cumple la condición en el 60 % o más de sus minutos. Los tramos más cortos son carga mixta FV/red al pasar una nube o un escalón de consumo: la energía de red es casi nula (un barrido de jun–nov con 200 W y 3 min dio 44 episodios y 28 tomaron menos de 0,3 kWh de la red, de 3 a 18 min y 225 Wh como máximo).
- Solo con `BattPower` no basta: de noche algunos Deye (Casas 78T y 86 CR) marcan −270 a −340 W con el SOC quieto y la red entregando justo el consumo; la condición de la red lo descarta.
- **El signo de `BattPower` cuando se carga cambia con la marca:** Deye, negativo; Livoltek y Huawei, positivo. Se toma del dato de cada casa (en tramos de 30 min, el cambio del SOC contra la potencia media, con el 85 % de coincidencia como mínimo) y, si la batería no se movió lo bastante, de la marca del inversor y, a falta de esta, de su modelo. En las corridas de prueba el dato decide en 53 a 58 de los 58 sistemas.
- Es una alerta («warn»): bloque visible «Alerta» debajo del encabezado, punto «Carga de batería desde la red» en «Puntos más relevantes» (en verde, «Ningún sistema cargó la batería desde la red en la ventana», si no hay ninguno) y campos `carga_red` y `carga_red_sin_evaluar` en el resumen JSON.
- No se afirma la causa (programada, protección por SOC bajo u otra). Solo se anota lo que se ve: si el SOC cayó 10 puntos o más en los 15 min previos («el SOC cayó de 20 % a 1 % justo antes») o si el episodio empezó tras un corte de red o un hueco de tensión de la casa.
- Cuenta solo lo que cae dentro de la ventana del reporte; un episodio que sigue al corte se marca «sigue cargando al corte del reporte» y uno que venía de antes, «venía cargando desde antes de la ventana».

**Cómo se aplicó:** `reporte-diario/reporte_diario.py`: constantes `CARGA_RED_*`, funciones `signo_carga_bateria` y `carga_desde_red` (se llama al final de `analizar`) y `powerAI` en la consulta del medidor solar. `reporte-diario/reporte_html.py`: punto, bloque `sec_carga` (clase `.callout`), párrafo en «Límites del análisis» y campos del JSON. El reporte `--solo-interrupciones` no la muestra.

**Efecto:** del 15-oct al 23-dic hay 25 episodios en 10 casas, 159,7 kWh de la red:
- Casas 24 y 155 (Barranquilla, Livoltek): cada sábado desde las 00:01 (5, 12 y 19-dic). Casa 24, de 8 a 10 h (16,4, 24,0 y 18,1 kWh); Casa 155, de 3 a 3,5 h (13,3, 12,2 y 12,0 kWh). Parece una carga completa programada; el reporte del lunes la muestra.
- Tarde del 28-nov: Casas 205, 101, 24 y 155 (Barranquilla) cargaron entre las 17:12 y las 20:24 (11,2, 9,1, 4,2 y 0,5 kWh). La Casa 205 repitió el 10-dic de 14:48 a 18:00 (6,8 kWh).
- Casas 93p y 425p (Turbaco, Deye): carga de 10 a 13 min a 7–8 kW cada 5 a 12 días (425p el 5, 15 y 27-nov y el 2-dic; 93p el 14 y 25-nov y el 4-dic). Siempre igual: la batería queda en 20 %, el SOC cae a 0–4 % en 1 o 2 min y el inversor la sube a 10 % desde la red. La Casa 230 (Barranquilla, Deye) lo hizo el 19-nov, con el SOC de 63 a 4 % en 2 min.
- Casa 108 (Cali, Livoltek): 23, 25 y 26-oct a las 07:01, hasta 74 %. Casa 300: 4-dic (dos episodios, 9,9 kWh). Casa 446p: 11-dic de 11:39 a 11:48 (0,5 kWh), 2 min después de un hueco de tensión en la casa.
- Del 21 al 23-dic no hubo episodios.
Pruebas (código anterior y nuevo, uno tras otro, mismas ventanas): 23-dic (sin episodios) y 21-dic (Casas 24 y 155): el HTML es idéntico fuera del contador de puntos, el punto nuevo, el párrafo de límites y el bloque de alerta, y el resumen JSON es idéntico salvo `puntos` y las dos claves nuevas. Ventanas del 2, 4, 12, 14-dic y del 20 y 30-nov: sin errores; recuperan los episodios de arriba. La ventana del 21-dic es de lunes (72 h), así que también prueba la consulta del medidor solar por páginas.

**Pendiente (decisión del usuario):**
- El rótulo «alimenta» del detalle de cada corte (`veredicto_respaldo`, `fuente`) toma el signo de `BattPower` como Deye (positivo = descarga) para todas las casas. En Livoltek y Huawei la convención es la contraria, y el dato lo muestra: en los reportes del 2 y 4-dic, los 16 cortes de 10 min o más de casas con signo positivo (Livoltek y Huawei) salieron «solar», entre ellos 15 del 4-dic que empezaron a las 05:15, antes del amanecer, y en varios el SOC bajó durante el corte (Casa 15, 29 → 19 %; Casa 48, 47 → 36 %); en las casas Deye, 6 de 7 salieron «batería». No se tocó.

**Dónde está:** `reporte-diario/reporte_diario.py` (`carga_desde_red`), `reporte-diario/reporte_html.py` (alerta, punto y JSON); README, «Qué incluye» y «Reglas de cálculo».

## 2026-12-25 — La Casa 101 sale del reporte: el sistema está apagado y el cliente ya no lo usa (a pedido del usuario)

**Aplica a:** Monitor de Salud de Flota, Analista de Disponibilidad y Reportes, Generador de Reportes Operativos Periódicos.

**Instrucción del usuario (25-dic):** «La casa 101 tenemos apagado el sistema porq el cliente ya no lo va a usar» y «Omite esa interrupcion de reporte». El 28-dic aprobó subir el cambio a la rama del generador y actualizar el README, estas reglas y la rutina de las 6:50 a 57 sistemas («Si»).

**Qué la originó:** el inversor de la Casa 101 sigue reportando, pero sin red desde el 23-dic 14:35 (su última lectura con tensión de red de 90 V o más; después `voltGridA` ronda los 3 V) y con la batería en 0 %. El reporte la mostraba como un sistema sin red, con una interrupción abierta, y no es una falla: el sistema está apagado a propósito.

**Regla:** la Casa 101 (Terra by Kaia, Barranquilla, 3,57 kWp) queda fuera del reporte diario mientras el sistema siga apagado: no se analiza ni se cuenta (sistemas, generación, meta, rendimiento, exportación, cortes, baterías ni comunicación) y no se menciona en las viñetas. El reporte tiene 57 sistemas y la meta de diciembre baja de 1050 a 1038 kWh/día (3,57 kWp × 1323 × 0,96 ÷ 365 = 12,4 kWh/día). Si el cliente vuelve a usar el sistema, el usuario lo avisa y se quita de `"fuera"`: su kWp sigue en `potencia_instalada.json`.

**Cómo se aplicó:** `reporte-diario/exclusiones.json`: `"fuera": ["Casa 101 (Barranquilla)"]`. No cambia código. `excluidos` del resumen JSON la lista con el texto genérico de `"fuera"`, «fuera del reporte (no entregada a operaciones)»; el motivo real es que está apagada. Rutina diaria (prompt): 57 sistemas, la Casa 101 fuera y `excluidos` con los pilotos y la Casa 101.

**Efecto (reporte del 28-dic, ventana del 25-dic 07:00 al 28-dic 07:00):** `sistemas` 57, `solo_baterias` vacío y meta de generación de 3113 kWh (1038 kWh/día × 3 días).

**Dónde está:** `reporte-diario/exclusiones.json` (`"fuera"`); README, «Casas nuevas» y «Pilotos» (punto de `exclusiones.json`).
