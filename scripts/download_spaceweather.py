"""Descarga histórico de F10.7 y Ap desde CelesTrak (anónimo).

Endpoint: https://celestrak.org/SpaceData/SW-All.csv
Cubre desde 1957-10-01, o sea toda la vida de SAOCOM-1A (lanzado 2018-10-08).
Antes se usaba SW-Last5Years.csv, que recortaba la ventana a 2021 en adelante
y dejaba sin cubrir el minimo solar de 2019-2020 (ver docs/hallazgo-maniobras.md).
Columnas relevantes para el TFM:
- DATE          : fecha (YYYY-MM-DD)
- F10.7_OBS     : flujo solar 10.7 cm observado (sfu)
- F10.7_ADJ     : ajustado a 1 AU
- AP_AVG        : índice geomagnético Ap promedio diario

Output: data/raw/spaceweather/SW-All.csv
"""

from __future__ import annotations

import sys
from pathlib import Path

import requests

URL = "https://celestrak.org/SpaceData/SW-All.csv"
OUTPUT_DIR = Path(__file__).resolve().parent.parent / "data" / "raw" / "spaceweather"
OUTPUT_FILE = OUTPUT_DIR / "SW-All.csv"

TIMEOUT_SECONDS = 60


def download() -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print(f"Descargando {URL} ...")
    response = requests.get(URL, timeout=TIMEOUT_SECONDS)
    response.raise_for_status()

    OUTPUT_FILE.write_bytes(response.content)

    size_kb = OUTPUT_FILE.stat().st_size / 1024
    print(f"Guardado en {OUTPUT_FILE} ({size_kb:.1f} KB)")
    return OUTPUT_FILE


def quick_summary(path: Path) -> None:
    import pandas as pd

    df = pd.read_csv(path)
    print("\n--- Resumen del CSV descargado ---")
    print(f"Filas: {len(df):,}")
    print(f"Columnas: {list(df.columns)}")
    print(f"Rango temporal: {df['DATE'].min()} → {df['DATE'].max()}")

    if "F10.7_OBS" in df.columns:
        f107 = df["F10.7_OBS"].dropna()
        print(f"\nF10.7_OBS — estadísticas:")
        print(f"  min  = {f107.min():.1f} sfu")
        print(f"  mean = {f107.mean():.1f} sfu")
        print(f"  max  = {f107.max():.1f} sfu")

        bajo = (f107 < 120).sum()
        medio = ((f107 >= 120) & (f107 <= 150)).sum()
        alto = (f107 > 150).sum()
        total = len(f107)
        print(f"\nConteo por nivel de actividad (Hipótesis H1/H2/H3):")
        print(f"  Bajo  (F10.7 < 120 sfu): {bajo:,} días  ({100*bajo/total:.1f}%)")
        print(f"  Medio (120-150 sfu)    : {medio:,} días  ({100*medio/total:.1f}%)")
        print(f"  Alto  (> 150 sfu)      : {alto:,} días  ({100*alto/total:.1f}%)")


if __name__ == "__main__":
    try:
        path = download()
        quick_summary(path)
    except requests.RequestException as exc:
        print(f"ERROR de red: {exc}", file=sys.stderr)
        sys.exit(1)
