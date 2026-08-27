"""
visualize_real_event.py

Visualiza las detecciones VIIRS REALES del incendio de Burgohondo (Ávila),
descargadas directamente de la API de NASA FIRMS con fetch_firms_data.py y una
MAP_KEY personal. Sin datos simulados, sin aproximaciones: cada punto del mapa
es un píxel VIIRS de 375 m con una anomalía radiométrica compatible con fuego,
detectado entre el 22 de julio y el 1 de agosto de 2026.

Entrada esperada: data/burgohondo_2026_viirs_real.csv, con las columnas reales
que devuelve la API VIIRS (no MODIS):
    latitude, longitude, bright_ti4, scan, track, acq_date, acq_time,
    satellite, instrument, confidence, version, bright_ti5, frp, daynight

Para regenerar el CSV combinado a partir de tus propias descargas por tramos:
    python merge_real_data.py

Trazabilidad de los datos de contexto (municipios, causa, cifras oficiales):
ver README.md y data/burgohondo_2026_municipios.csv.
"""

import argparse
import csv
import json

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import Polygon as MplPolygon

BG = "#0d1117"
FG = "#e6edf3"
MUTED = "#8b949e"
CONF_COLORS = {"l": "#4a5a6a", "n": "#ffb454", "h": "#ff4136"}
CONF_LABELS = {"l": "Baja confianza", "n": "Confianza nominal", "h": "Alta confianza"}


def load_detections(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def load_municipios(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def load_boundary(path):
    with open(path) as f:
        gj = json.load(f)
    geom = gj["features"][0]["geometry"]
    if geom["type"] == "Polygon":
        return [geom["coordinates"][0]]
    elif geom["type"] == "MultiPolygon":
        return [poly[0] for poly in geom["coordinates"]]
    raise ValueError("Geometría no soportada")


def make_plot(detections, municipios, boundary_rings, out_path):
    fig, (ax_map, ax_stats) = plt.subplots(
        1, 2, figsize=(12, 6.28), width_ratios=[2.1, 1], facecolor=BG
    )
    fig.subplots_adjust(left=0.04, right=0.97, top=0.86, bottom=0.08, wspace=0.15)

    ax_map.set_facecolor(BG)
    if boundary_rings:
        for ring in boundary_rings:
            poly = MplPolygon(ring, closed=True, facecolor="#161b22",
                               edgecolor="#30363d", linewidth=1.0, zorder=0)
            ax_map.add_patch(poly)

    lats = [float(r["latitude"]) for r in detections]
    lons = [float(r["longitude"]) for r in detections]
    frps = [max(float(r["frp"]), 0.1) for r in detections]
    confs = [r["confidence"] for r in detections]

    frp_max = max(frps)
    sizes = [8 + (f / frp_max) ** 0.5 * 90 for f in frps]
    colors = [CONF_COLORS.get(c, "#888") for c in confs]

    # Detecciones reales VIIRS
    ax_map.scatter(lons, lats, s=sizes, c=colors, alpha=0.55,
                    edgecolors="none", zorder=2)

    # Municipios de referencia (contexto, no son parte del dato satelital)
    for m in municipios:
        mlat, mlon = float(m["lat"]), float(m["lon"])
        ax_map.scatter(mlon, mlat, s=40, facecolors="none",
                        edgecolors=FG, linewidths=1.0, zorder=4)
        ax_map.annotate(m["municipio"], (mlon, mlat), textcoords="offset points",
                         xytext=(6, 5), fontsize=7.5, color=FG, zorder=5)

    pad = 0.08
    ax_map.set_xlim(min(lons) - pad, max(lons) + pad)
    ax_map.set_ylim(min(lats) - pad * 0.75, max(lats) + pad * 0.75)
    ax_map.set_xticks([])
    ax_map.set_yticks([])
    for spine in ax_map.spines.values():
        spine.set_visible(False)

    ax_map.annotate(
        "Cada punto = 1 detección VIIRS real (375 m).\nTamaño = FRP · Color = confianza",
        xy=(0.02, 0.02), xycoords="axes fraction",
        fontsize=8, color=MUTED, ha="left", va="bottom"
    )

    handles = [mpatches.Patch(color=c, label=CONF_LABELS[k]) for k, c in CONF_COLORS.items()]
    ax_map.legend(handles=handles, loc="upper right", frameon=False,
                  labelcolor=FG, fontsize=8.5)

    # Inset: ubicación dentro de España
    if boundary_rings:
        ax_inset = fig.add_axes([0.055, 0.62, 0.16, 0.20], facecolor=BG)
        for ring in boundary_rings:
            poly = MplPolygon(ring, closed=True, facecolor="#161b22",
                               edgecolor="#30363d", linewidth=0.6)
            ax_inset.add_patch(poly)
        rect = mpatches.Rectangle(
            (min(lons) - pad, min(lats) - pad * 0.75),
            (max(lons) - min(lons)) + 2 * pad,
            (max(lats) - min(lats)) + 2 * pad * 0.75,
            facecolor="none", edgecolor=CONF_COLORS["h"], linewidth=1.3
        )
        ax_inset.add_patch(rect)
        ax_inset.set_xlim(-9.5, 4.5)
        ax_inset.set_ylim(35.8, 44)
        ax_inset.set_xticks([])
        ax_inset.set_yticks([])
        for spine in ax_inset.spines.values():
            spine.set_visible(False)

    # --- Panel de estadísticas (100% calculadas del CSV real) ---
    ax_stats.set_facecolor(BG)
    ax_stats.set_xticks([])
    ax_stats.set_yticks([])
    for spine in ax_stats.spines.values():
        spine.set_visible(False)

    n = len(detections)
    frp_vals = [float(r["frp"]) for r in detections]
    frp_mean = sum(frp_vals) / n
    n_high = sum(1 for c in confs if c == "h")
    n_nom = sum(1 for c in confs if c == "n")
    n_low = sum(1 for c in confs if c == "l")
    n_day = sum(1 for r in detections if r["daynight"] == "D")
    n_night = n - n_day
    dates = sorted(set(r["acq_date"] for r in detections))

    stats_text = (
        "INCENDIO DE BURGOHONDO 2026\n"
        "Datos VIIRS reales · NASA FIRMS\n\n"
        f"Detecciones totales:  {n}\n"
        f"Periodo:  {dates[0]} a {dates[-1]}\n"
        f"Días con detección:  {len(dates)}\n\n"
        f"FRP medio:  {frp_mean:.1f} MW\n"
        f"FRP máximo:  {max(frp_vals):.1f} MW\n\n"
        f"Alta confianza:  {n_high} ({n_high/n*100:.0f}%)\n"
        f"Confianza nominal:  {n_nom} ({n_nom/n*100:.0f}%)\n"
        f"Baja confianza:  {n_low} ({n_low/n*100:.0f}%)\n\n"
        f"Detección diurna:  {n_day}\n"
        f"Detección nocturna:  {n_night}\n\n"
        "Fuente: NASA FIRMS\n"
        "Sensor: VIIRS Suomi-NPP\n"
        "Producto: VNP14IMG (375 m)"
    )
    ax_stats.text(0.05, 0.97, stats_text, transform=ax_stats.transAxes,
                  fontsize=9.3, color=FG, va="top", ha="left",
                  linespacing=1.65, family="monospace")

    fig.suptitle(
        "El mayor incendio forestal registrado en España, píxel a píxel",
        fontsize=14.5, color=FG, fontweight="bold", x=0.04, ha="left", y=0.96
    )
    fig.text(0.04, 0.905,
              "Ávila · Madrid · Toledo — detecciones reales VIIRS, 22 jul - 1 ago 2026",
              fontsize=10, color=MUTED, ha="left")

    fig.savefig(out_path, dpi=150, facecolor=BG)
    print(f"Imagen guardada en {out_path}")
    return {
        "n_detections": n, "frp_mean": frp_mean, "frp_max": max(frp_vals),
        "n_high": n_high, "n_nom": n_nom, "n_low": n_low,
        "n_day": n_day, "n_night": n_night,
        "date_start": dates[0], "date_end": dates[-1], "n_dates": len(dates),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", default="data/burgohondo_2026_viirs_real.csv")
    parser.add_argument("--municipios", default="data/burgohondo_2026_municipios.csv")
    parser.add_argument("--boundary", default="spain.geojson")
    parser.add_argument("--out", default="output/burgohondo_2026_map.png")
    args = parser.parse_args()

    import os
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)

    detections = load_detections(args.csv)
    municipios = load_municipios(args.municipios)
    boundary = load_boundary(args.boundary) if os.path.exists(args.boundary) else None
    stats = make_plot(detections, municipios, boundary, args.out)

    print("\n--- Resumen para el post / README ---")
    for k, v in stats.items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()
