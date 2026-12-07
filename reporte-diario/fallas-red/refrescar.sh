#!/bin/bash
# Recalcula el informe «Fallas de red y respaldo» a la fecha, de punta a punta (solo lee de Metrum):
#   eventos -> series de tensión y SOC -> cortes y respaldo por casa -> cifras -> HTML.
# Requiere METRUM_API_URL, METRUM_USERNAME y METRUM_PASSWORD en el entorno. Tarda unos 4 min (la descarga, ~100 MB, es lo más lento).
# Todo queda en trabajo/ (o en la carpeta de FALLAS_TRABAJO); el resultado es trabajo/fallas_red_y_respaldo.html.
set -e
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export FALLAS_TRABAJO="$(realpath -m "${FALLAS_TRABAJO:-$AQUI/trabajo}")"
mkdir -p "$FALLAS_TRABAJO"
cd "$AQUI"
python3 -I fr_eventos.py  > "$FALLAS_TRABAJO/eventos.log"  2>&1
python3 -I fr_descarga.py > "$FALLAS_TRABAJO/descarga.log" 2>&1
python3 -I fr_run_now.py  > "$FALLAS_TRABAJO/run_now.log"  2>&1
python3 -I fr_datos.py    > "$FALLAS_TRABAJO/datos.log"    2>&1
python3 -I fr_html.py     > "$FALLAS_TRABAJO/html.log"     2>&1
cat "$FALLAS_TRABAJO/run_now.log"
echo "Listo: $FALLAS_TRABAJO/fallas_red_y_respaldo.html"
