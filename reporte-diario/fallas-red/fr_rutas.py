"""Rutas del informe «Fallas de red y respaldo».

El código está en esta carpeta; el generador del reporte diario (`reporte_diario.py`), en la carpeta de arriba;
lo que se descarga de Metrum y los resultados, en `trabajo/` (fuera de git; se puede cambiar con la variable FALLAS_TRABAJO).

Cada script importa este módulo primero: con `python3 -I` Python no mira la carpeta del script, y aquí se agregan las dos al path.
"""
import os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
GENERADOR = os.path.dirname(AQUI)
TRABAJO = os.path.abspath(os.environ.get('FALLAS_TRABAJO') or os.path.join(AQUI, 'trabajo'))
CACHE = os.path.join(TRABAJO, 'cache')

for _d in (GENERADOR, AQUI):
    if _d not in sys.path:
        sys.path.insert(0, _d)

def trabajo(nombre):
    """Archivo de trabajo (descargas y resultados)."""
    return os.path.join(TRABAJO, nombre)

def aqui(nombre):
    """Archivo del repositorio, junto a los scripts."""
    return os.path.join(AQUI, nombre)
