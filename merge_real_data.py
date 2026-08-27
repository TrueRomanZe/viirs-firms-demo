"""
merge_real_data.py

Fusiona, deduplica y ordena cronológicamente los CSV descargados por tramos con
fetch_firms_data.py (necesario porque la API limita cada petición a 5 días).

Uso:
    python merge_real_data.py --inputs data/raw_firms_p1.csv data/raw_firms_p2.csv data/raw_firms_p3.csv \
        --out data/burgohondo_2026_viirs_real.csv
"""

import argparse
import csv


def merge(input_paths, out_path):
    all_rows = []
    fieldnames = None
    for path in input_paths:
        with open(path, newline="") as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames
            all_rows.extend(list(reader))

    seen = set()
    clean_rows = []
    for r in all_rows:
        key = (r["latitude"], r["longitude"], r["acq_date"], r["acq_time"])
        if key in seen:
            continue
        seen.add(key)
        clean_rows.append(r)

    clean_rows.sort(key=lambda r: (r["acq_date"], r["acq_time"]))

    with open(out_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(clean_rows)

    print(f"Filas originales: {len(all_rows)}")
    print(f"Filas tras deduplicar: {len(clean_rows)}")
    print(f"Guardado en {out_path}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--inputs", nargs="+", required=True)
    parser.add_argument("--out", default="data/burgohondo_2026_viirs_real.csv")
    args = parser.parse_args()
    merge(args.inputs, args.out)


if __name__ == "__main__":
    main()
