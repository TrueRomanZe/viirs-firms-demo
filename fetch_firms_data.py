"""
fetch_firms_data.py

Descarga observaciones de fuego activo VIIRS desde la API oficial de NASA FIRMS.

Requiere una MAP_KEY gratuita (2 minutos, sin coste):
https://firms.modaps.eosdis.nasa.gov/api/map_key/

Uso:
    python fetch_firms_data.py --key TU_MAP_KEY --bbox -6,36,-4,37 \
        --source VIIRS_SNPP_NRT --days 5 --out data/raw_firms.csv

Documentación de la API:
https://firms.modaps.eosdis.nasa.gov/api/area/

Autor: Sergio Romera Martínez (github.com/TrueRomanZe)
"""

import argparse
import sys
import urllib.error
import urllib.request

FIRMS_AREA_API = "https://firms.modaps.eosdis.nasa.gov/api/area/csv/{key}/{source}/{bbox}/{days}"
FIRMS_AREA_API_DATED = "https://firms.modaps.eosdis.nasa.gov/api/area/csv/{key}/{source}/{bbox}/{days}/{date}"

VALID_SOURCES = [
    "VIIRS_SNPP_NRT",
    "VIIRS_NOAA20_NRT",
    "VIIRS_NOAA21_NRT",
    "MODIS_NRT",
]


def fetch(map_key: str, bbox: str, source: str = "VIIRS_SNPP_NRT", days: int = 1,
          date: str = None) -> str:
    """
    Descarga un CSV de detecciones de fuego activo para un área y ventana temporal.

    bbox: "west,south,east,north" en grados decimales (WGS84)
    days: número de días a devolver (1-5, límite real confirmado por el
          servidor de FIRMS; la documentación pública en algunos sitios
          menciona 10, pero el servidor rechaza cualquier valor por encima
          de 5)
    date: fecha de INICIO en formato YYYY-MM-DD (opcional). Si se omite, la API
          devuelve los `days` días más recientes (hoy hacia atrás). Si se indica,
          devuelve el rango [date, date + days - 1].

    Devuelve el contenido CSV como texto. Las columnas incluyen, entre otras:
    latitude, longitude, brightness (Kelvin, banda I4/M13), scan, track,
    acq_date, acq_time, satellite, confidence, version, bright_t31,
    frp (Fire Radiative Power, MW), daynight.
    """
    if source not in VALID_SOURCES:
        raise ValueError(f"Fuente no válida. Usa una de: {VALID_SOURCES}")
    if not (1 <= days <= 5):
        raise ValueError("days debe estar entre 1 y 5 (límite real confirmado por el servidor de FIRMS).")

    if date:
        url = FIRMS_AREA_API_DATED.format(key=map_key, source=source, bbox=bbox,
                                           days=days, date=date)
    else:
        url = FIRMS_AREA_API.format(key=map_key, source=source, bbox=bbox, days=days)

    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (firms-demo-script)"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        print(f"\n--- La API de FIRMS devolvió HTTP {e.code} ---", file=sys.stderr)
        print(f"URL solicitada: {url}", file=sys.stderr)
        print(f"Respuesta del servidor:\n{body}\n", file=sys.stderr)
        print("--- Fin del mensaje del servidor ---\n", file=sys.stderr)
        raise


def main():
    parser = argparse.ArgumentParser(description="Descarga datos activos VIIRS/FIRMS")
    parser.add_argument("--key", required=True, help="Tu MAP_KEY de FIRMS")
    parser.add_argument("--bbox", required=True, help="west,south,east,north")
    parser.add_argument("--source", default="VIIRS_SNPP_NRT", choices=VALID_SOURCES)
    parser.add_argument("--days", type=int, default=1)
    parser.add_argument("--date", default=None,
                         help="Fecha de inicio YYYY-MM-DD (opcional). Sin esto, "
                              "la API devuelve los días más recientes, NO el "
                              "rango histórico que quieras.")
    parser.add_argument("--out", default="data/raw_firms.csv")
    args = parser.parse_args()

    csv_text = fetch(args.key, args.bbox, args.source, args.days, args.date)

    import os
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w") as f:
        f.write(csv_text)

    n_rows = max(csv_text.count("\n") - 1, 0)
    print(f"Guardadas {n_rows} detecciones en {args.out}")


if __name__ == "__main__":
    sys.exit(main())
