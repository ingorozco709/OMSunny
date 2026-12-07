# Fallas de red y respaldo (informe independiente)

Responde, para las casas del reporte diario y desde el 31 de mayo de 2026: **cuántas veces falló la red, cómo cayó (de golpe, por fases o bajando la tensión, con otras señales) y en cuántos cortes el respaldo de la batería no funcionó.**

No es parte del reporte diario ni de su rutina: se recalcula cuando el usuario lo pide y se publica como Artifact actualizando siempre el mismo «Fallas de red y respaldo» (nunca uno nuevo). Solo lee de Metrum.

## Cómo se calcula
- **Sistemas**: los del reporte diario (`construir_sistemas` y `exclusiones.json` de `reporte_diario.py`): casas en operación, sin pilotos y sin casas nuevas hasta que el usuario lo pida. La Casa 230 (Terra) entra desde el 2-dic, con todo su historial (su primer corte fue el 25-nov). Las maniobras del equipo (`eventos_fuera`: instalación del VTI de la 48PC, pruebas de la Casa 205) se descartan igual que en el reporte diario.
- **Cortes**: `analizar` del generador con `MIN_INTERRUPCION_S = 0` (todas las interrupciones, de cualquier duración, regla del 2-dic) sobre la telemetría cruda: eventos `po`/`pr` del medidor de red, tensión del medidor solar (huecos) y tensión y SOC del inversor. Se quitan los cortes estimados (sin `po`) que no están en curso.
- **Respaldo por corte**: el veredicto del reporte diario (`veredicto_respaldo`). **El respaldo no funcionó** = *Sin respaldo*, *Retardo de transferencia* o *Caída durante el respaldo*. *Respaldo total* y *Respaldo total con transferencia* cuentan como respaldo que funcionó.
- **Evento de red**: los cortes de casas de una misma ciudad que empiezan con menos de 3 min de diferencia (`eventos_de_red`): un corte que deja sin red a 24 casas de Cali es 1 evento y 24 cortes.
- **Cómo cayó la red**: «de golpe» (sin señales), «por fases o bajando la tensión» y «otras señales» (regreso con tensión baja, neutro faltante o secuencia de fases anómala). La clasificación de los eventos hasta el 25-nov 11:54 es la del informe de ese día y está **congelada**: la tabla en `old_eventos42.json` (42 eventos con red degradada: 32 con corte y 10 sin corte total) y los totales del bloque `deg` de `fr_datos.py`. Los eventos posteriores se revisan con `senales_nuevas` (ver «Cuidados»).

## Cómo correrlo
Requiere `METRUM_API_URL`, `METRUM_USERNAME` y `METRUM_PASSWORD` en el entorno (nunca en archivos), `python3` con `numpy` y, para el generador, lo que ya pide el reporte diario.

```
reporte-diario/fallas-red/refrescar.sh        # de punta a punta, unos 4 min
```

Deja todo en `reporte-diario/fallas-red/trabajo/` (fuera de git; otra carpeta con `FALLAS_TRABAJO=/ruta`): el resultado es `trabajo/fallas_red_y_respaldo.html` (fragmento listo para publicar como Artifact, como el del reporte diario) y las cifras en `trabajo/datos.json`. Los scripts se corren con `python3 -I`; cada uno agrega su carpeta y la del generador al path (`fr_rutas.py`).

| Paso | Script | Qué hace | Deja en `trabajo/` |
|---|---|---|---|
| 1 | `fr_eventos.py` | Eventos de los medidores de red y solares, del 31-may a ahora | `eventos.pkl` |
| 2 | `fr_descarga.py` | Tensión de los medidores y tensión y SOC de los inversores (~100 MB, lo más lento) | `cache/*.npz` y `cache/meta.json` (hora de corte de todo el cálculo) |
| 3 | `fr_run_now.py` | Cortes y respaldo de cada casa hasta esa hora (`correr` de `fr_pipeline.py`) | `RS_now.pkl` |
| 4 | `fr_datos.py` | Eventos, cortes, fallos, validación del tramo del 25-nov y cifras de apoyo | `datos.json` |
| 5 | `fr_html.py` | Reemplaza en `plantilla.html` las secciones con cifras | `fallas_red_y_respaldo.html` |

`fr_base.py`, `fr_util.py`, `fr_feat.py` y `fr_stats.py` son apoyo (sistemas, lectura de eventos y tensiones, estadísticas). `plantilla.html` es el informe publicado el 25-nov (mismo diseño); `old_eventos42.json`, su tabla de eventos con red degradada.

## Comprobaciones
- `datos.json` trae el tramo hasta el 25-nov 11:54 recalculado (`old`) y debe dar **430 eventos, 2307 cortes y 655 respaldos que no funcionaron** (con la Casa 230, que suma 2 cortes a los 2305 de las 52 casas de ese informe), y `faltan_old` vacío: los 32 eventos con corte de la tabla del 25-nov aparecen en el recálculo. Si no, cambiaron las reglas o los datos, y hay que revisar antes de publicar.
- `python3 -I fr_pipeline.py` corta los datos a esa fecha sin la Casa 230 y debe dar 52 casas, 430 eventos, 2305 cortes y 655 respaldos que no funcionaron.
- Con los datos del 7-dic 11:45: 53 casas, 510 eventos con corte, 2926 cortes y 887 respaldos que no funcionaron (30,3 %).

## Cuidados al actualizar
- **`senales_nuevas`** (en `datos.json`) cuenta, en los eventos posteriores al 25-nov, señales de red degradada en los medidores: tensión baja o alta de una fase (`uv?`, `mv?`, `nv?`, `ov?`) o neutro faltante o secuencia de fases (`mn`, `rps`) fuera de los 8 a 13,5 s siguientes a un `pr`. Debe ser 0: el texto del informe dice que no hay ninguna. Si no, `fr_html.py` se detiene y esos eventos hay que clasificarlos a mano (y ajustar `deg` y los textos).
- **Textos congelados** de `fr_html.py`: los casos de Cali del 9 de julio y del 3 de octubre, el de Turbaco del 19 de noviembre, «19 de las 31 casas» de los eventos sin corte total, y la frase de método con los totales del 25-nov y del reporte diario del 7-dic. Son del informe del 25-nov y no cambian con datos nuevos.
- **«Qué cambió desde el 25 de noviembre»** cuenta los eventos y cortes nuevos, la ráfaga de Barranquilla del 27 y 28 de noviembre y el primer evento grande de Cali posterior (8 casas o más y más de 10 min). Si aparece otro evento grande, revisar esa frase a mano.
- Una casa nueva que el usuario pida incluir entra sola en el siguiente cálculo (por `potencia_instalada.json` y `exclusiones.json`), pero hay que ajustar a mano la frase de método sobre la Casa 230 y las cifras del 25-nov (52 casas).
- Antes del 21-oct la tensión por fase se guardaba cada 15 min: una caída lenta y corta pudo no quedar registrada, por eso «de golpe» quiere decir «sin señales».
- El resultado dice si la casa perdió la tensión, no por qué: no separa un problema de configuración del inversor de uno de cableado o de la red.
- No se incluyen los scripts de exploración con los que se calibró y validó la clasificación del 25-nov: no hacen falta para recalcular.
