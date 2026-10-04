"""Detección de maniobras de SAOCOM-1A por saltos en el semieje mayor.

Las maniobras rompen la continuidad dinámica: un tramo que las contiene viola las
ecuaciones de movimiento que la PINN impone como residuo y que el ajuste por lotes
promedia. Por eso hay que localizarlas antes de definir las ventanas de evaluación.

Criterio: el drag produce una deriva negativa y suave del semieje mayor; una maniobra
de mantenimiento produce un salto positivo abrupto. Se detectan los saltos positivos
que superan el umbral y se agrupan los que caen dentro de la misma jornada operativa.

Salidas:
    data/processed/maniobras_saocom1a.csv   una fila por maniobra detectada
    data/processed/ventanas_limpias.csv     conteo de ventanas sin maniobra por horizonte

Uso:
    python3 scripts/detectar_maniobras.py
"""

from __future__ import annotations

import csv
import glob
import json
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

# Umbral de detección en metros. El ruido robusto TLE-a-TLE del semieje mayor es
# sigma ~1.5 m (estimado por MAD), y la deriva por drag es del orden de -1 m por
# elset, asi que +5 m separa con holgura una maniobra del ruido y de la deriva.
UMBRAL_SALTO_M = 5.0

# Dos detecciones separadas por menos de esto se consideran la misma maniobra,
# repartida entre elsets consecutivos por el re-ajuste del catálogo.
AGRUPAR_DIAS = 2.0

RAIZ = Path(__file__).resolve().parent.parent


def cargar_elsets() -> tuple[list[datetime], np.ndarray]:
    """Carga épocas y semieje mayor, deduplicando épocas repetidas.

    Returns
    -------
    epocas : list of datetime
        Épocas ordenadas, sin repetidos.
    semieje : ndarray
        Semieje mayor en km, alineado con `epocas`.
    """
    # Puede haber varias descargas; se toma la que cubre mas tiempo (la mas grande).
    candidatos = glob.glob(str(RAIZ / "data/raw/tles/*.json"))
    if not candidatos:
        raise FileNotFoundError("No hay TLEs en data/raw/tles/. Corre scripts/download_tles_spacetrack.py")
    ruta = max(candidatos, key=lambda f: Path(f).stat().st_size)
    print(f"TLEs: {Path(ruta).name}")
    with open(ruta, encoding="utf-8") as fh:
        elsets = json.load(fh)

    por_epoca: dict[datetime, float] = {}
    for e in elsets:
        epoca = datetime.fromisoformat(e["EPOCH"])
        # Ante épocas repetidas se conserva la primera aparición.
        por_epoca.setdefault(epoca, float(e["SEMIMAJOR_AXIS"]))

    epocas = sorted(por_epoca)
    return epocas, np.array([por_epoca[t] for t in epocas])


def detectar(epocas: list[datetime], semieje: np.ndarray) -> list[dict]:
    """Agrupa los saltos positivos del semieje mayor en eventos de maniobra."""
    delta_m = np.diff(semieje) * 1000.0

    eventos: list[dict] = []
    for i in np.where(delta_m >= UMBRAL_SALTO_M)[0]:
        # El salto se atribuye al final del intervalo: la maniobra ocurrió entre
        # el elset i y el i+1.
        instante = epocas[i + 1]
        if eventos and (instante - eventos[-1]["fin"]).total_seconds() / 86400 < AGRUPAR_DIAS:
            eventos[-1]["fin"] = instante
            eventos[-1]["delta_a_m"] += float(delta_m[i])
            eventos[-1]["pasos"] += 1
        else:
            eventos.append(
                {"inicio": instante, "fin": instante, "delta_a_m": float(delta_m[i]), "pasos": 1}
            )
    return eventos


def deriva_natural(epocas: list[datetime], semieje: np.ndarray) -> float:
    """Deriva del semieje mayor en m/día, excluyendo los pasos con salto positivo."""
    delta_m = np.diff(semieje) * 1000.0
    dias = np.array([(epocas[i + 1] - epocas[i]).total_seconds() / 86400 for i in range(len(epocas) - 1)])
    natural = delta_m < UMBRAL_SALTO_M
    return float(delta_m[natural].sum() / dias[natural].sum())


def bins_solares() -> dict[str, str]:
    """Nivel de actividad solar por fecha, solo con F10.7 observado."""
    # SW-All.csv cubre desde 1957; SW-Last5Years solo desde hace 5 anios.
    ruta = RAIZ / "data/raw/spaceweather/SW-All.csv"
    if not ruta.exists():
        ruta = RAIZ / "data/raw/spaceweather/SW-Last5Years.csv"
    niveles: dict[str, str] = {}
    with open(ruta, encoding="utf-8") as fh:
        for fila in csv.DictReader(fh):
            if fila.get("F10.7_DATA_TYPE") != "OBS" or not fila.get("F10.7_OBS"):
                continue
            f107 = float(fila["F10.7_OBS"])
            niveles[fila["DATE"]] = "bajo" if f107 < 120 else ("medio" if f107 <= 150 else "alto")
    return niveles


def contar_ventanas(
    maniobras: list[datetime], t0: datetime, t1: datetime, horizonte: int, paso: int
) -> dict:
    """Cuenta ventanas de `horizonte` días sin maniobra, avanzando de a `paso` días."""
    niveles = bins_solares()
    total = 0
    limpias = {"bajo": 0, "medio": 0, "alto": 0}
    limpias_total = 0

    t = t0
    while t + timedelta(days=horizonte) <= t1:
        total += 1
        if not any(t <= m <= t + timedelta(days=horizonte) for m in maniobras):
            limpias_total += 1
            nivel = niveles.get(t.strftime("%Y-%m-%d"))
            if nivel:
                limpias[nivel] += 1
        t += timedelta(days=paso)

    return {"horizonte": horizonte, "paso": paso, "total": total, "limpias": limpias_total, **limpias}


def main() -> None:
    epocas, semieje = cargar_elsets()
    eventos = detectar(epocas, semieje)
    inicios = [e["inicio"] for e in eventos]
    dias = (epocas[-1] - epocas[0]).days

    print(f"elsets únicos: {len(epocas)}   ventana: {epocas[0].date()} -> {epocas[-1].date()} ({dias} d)")
    print(f"rango del semieje mayor: {1000 * (semieje.max() - semieje.min()):.0f} m")
    print(f"deriva natural: {deriva_natural(epocas, semieje):+.2f} m/día")
    print(f"\nmaniobras detectadas: {len(eventos)}  (1 cada {dias / len(eventos):.1f} días)")

    subidas = sum(e["delta_a_m"] for e in eventos)
    delta_m = np.diff(semieje) * 1000.0
    bajadas = delta_m[delta_m < UMBRAL_SALTO_M].sum()
    print(f"Δa por maniobras {subidas:+.0f} m | por deriva {bajadas:+.0f} m | neto {subidas + bajadas:+.0f} m")
    print(f"balance de control: el neto debe aproximar el cambio observado {1000 * (semieje[-1] - semieje[0]):+.0f} m")

    salida = RAIZ / "data/processed"
    salida.mkdir(parents=True, exist_ok=True)

    with open(salida / "maniobras_saocom1a.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["n", "inicio_utc", "fin_utc", "delta_a_m", "pasos"])
        for n, e in enumerate(eventos, 1):
            w.writerow([n, e["inicio"].isoformat(), e["fin"].isoformat(), round(e["delta_a_m"], 1), e["pasos"]])

    filas = []
    for horizonte in (1, 3, 7):
        filas.append(contar_ventanas(inicios, epocas[0], epocas[-1], horizonte, paso=1))
        filas.append(contar_ventanas(inicios, epocas[0], epocas[-1], horizonte, paso=horizonte))

    with open(salida / "ventanas_limpias.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["horizonte", "paso", "total", "limpias", "bajo", "medio", "alto"])
        w.writeheader()
        w.writerows(filas)

    print(f"\n{'horiz':>6}{'paso':>6}{'total':>8}{'limpias':>9}{'bajo':>7}{'medio':>7}{'alto':>7}")
    for f in filas:
        print(f"{f['horizonte']:>6}{f['paso']:>6}{f['total']:>8}{f['limpias']:>9}{f['bajo']:>7}{f['medio']:>7}{f['alto']:>7}")
    print(f"\nescrito en {salida}/")


if __name__ == "__main__":
    main()
