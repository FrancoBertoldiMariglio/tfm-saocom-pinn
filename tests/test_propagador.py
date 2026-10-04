"""Tests de `tfm.physics.propagador`.

El estado inicial de casi todos los tests es real: sale de la primera
pseudo-observacion GCRS de SAOCOM-1A. Asi se prueba el propagador en el regimen
en el que se lo va a usar (SSO a ~622 km) y no en una orbita de juguete.
"""

from pathlib import Path

import numpy as np
import pytest

from tfm.data.pseudo_obs import cargar_elsets, construir_pseudo_observaciones
from tfm.physics.constantes import J2, MU_TIERRA, R_TIERRA
from tfm.physics.propagador import propagar

RAIZ = Path(__file__).resolve().parents[1]
RUTA_TLES = RAIZ / "data" / "raw" / "tles" / "saocom1a_2024-11-23_2026-05-17.json"

DIA = 86400.0


@pytest.fixture(scope="module")
def estado_inicial() -> np.ndarray:
    """Estado GCRS del primer TLE de SAOCOM-1A: [r (km), v (km/s)]."""
    if not RUTA_TLES.exists():
        pytest.skip(f"no esta el archivo de TLEs: {RUTA_TLES}")
    obs = construir_pseudo_observaciones(cargar_elsets(RUTA_TLES)[:1])
    return np.concatenate((obs.posiciones[0], obs.velocidades[0]))


def _elementos(estado: np.ndarray) -> tuple[float, float, float]:
    """Devuelve (semieje mayor km, excentricidad, inclinacion rad) del estado."""
    r, v = estado[:3], estado[3:]
    r_norm = float(np.linalg.norm(r))
    v_norm = float(np.linalg.norm(v))
    a = 1.0 / (2.0 / r_norm - v_norm**2 / MU_TIERRA)
    h = np.cross(r, v)
    e_vec = np.cross(v, h) / MU_TIERRA - r / r_norm
    return a, float(np.linalg.norm(e_vec)), float(np.arccos(h[2] / np.linalg.norm(h)))


def _raan_desunwrapeada(estados: np.ndarray) -> np.ndarray:
    """Ascension recta del nodo ascendente (rad, continua) de cada estado."""
    h = np.cross(estados[:, :3], estados[:, 3:])
    nodo = np.cross(np.array([0.0, 0.0, 1.0]), h)
    return np.unwrap(np.arctan2(nodo[:, 1], nodo[:, 0]))


def test_kepleriano_conserva_energia_y_momento(estado_inicial: np.ndarray) -> None:
    """Con J2 = 0 y sin arrastre, el problema es kepleriano: E y h son constantes.

    Tolerancia: 1e-9 relativo sobre 7 dias. Se justifica asi: la deriva medida
    con las tolerancias por defecto (DOP853, rtol=1e-10, atol=1e-12) es de
    4.2e-10 en energia y 2.1e-10 en momento angular, o sea el umbral deja un
    factor ~2 de margen. Pedir mucho menos volveria el test insensible a un
    error real en el campo de fuerzas; pedir mucho mas lo volveria fragil ante
    cambios de version de SciPy.
    """
    tiempos = np.linspace(0.0, 7 * DIA, 200)
    estados = propagar(estado_inicial, tiempos, j2=0.0, coef_balistico=0.0)

    r, v = estados[:, :3], estados[:, 3:]
    energia = 0.5 * np.sum(v**2, axis=1) - MU_TIERRA / np.linalg.norm(r, axis=1)
    momento = np.cross(r, v)

    deriva_energia = np.max(np.abs(energia - energia[0]) / abs(energia[0]))
    deriva_momento = np.max(
        np.linalg.norm(momento - momento[0], axis=1) / np.linalg.norm(momento[0])
    )

    assert deriva_energia < 1e-9
    assert deriva_momento < 1e-9


def test_tolerancias_por_defecto_estan_convergidas(estado_inicial: np.ndarray) -> None:
    """Las tolerancias por defecto dan una solucion ya convergida a 7 dias.

    Dos chequeos:
      1. Contra una integracion mucho mas fina (rtol=1e-13, atol=1e-15) la
         posicion a 7 dias difiere ~1 m. Umbral: 10 m.
      2. Un ajuste flojo y de orden bajo (RK45 con rtol=1e-6) se desvia cientos
         de km, o sea que los defaults no son una precaucion gratuita: el error
         de integracion competiria con el error que el TFM quiere medir.
    """
    tiempos = [7 * DIA]

    por_defecto = propagar(estado_inicial, tiempos)
    muy_fina = propagar(estado_inicial, tiempos, rtol=1e-13, atol=1e-15)
    floja = propagar(estado_inicial, tiempos, metodo="RK45", rtol=1e-6, atol=1e-8)

    diferencia_fina_km = float(np.linalg.norm(por_defecto[0, :3] - muy_fina[0, :3]))
    diferencia_floja_km = float(np.linalg.norm(por_defecto[0, :3] - floja[0, :3]))

    assert diferencia_fina_km < 0.010
    assert diferencia_floja_km > 100.0


def test_j2_hace_precesar_el_nodo(estado_inicial: np.ndarray) -> None:
    """Con J2 activo, el nodo de la orbita SSO precesa hacia el este.

    Se verifica signo y orden de magnitud contra la tasa secular teorica de
    primer orden (Vallado, ec. 9-38):

        dOmega/dt = -3/2 * n * J2 * (Re/p)^2 * cos(i)

    Para una SSO, i > 90 grados, entonces cos(i) < 0 y la tasa es **positiva**.
    El objetivo de diseño de una SSO es 360/365.2422 = 0.9856 deg/dia, que es
    el valor con el que hay que quedarse mentalmente; solo con J2 no se lo
    reproduce exacto (faltan los zonales de orden superior y la variacion
    de los elementos osculadores), asi que el test exige el signo, la banda
    [0.5, 2.0] deg/dia y una coincidencia del 2% con la formula teorica.
    """
    tiempos = np.linspace(0.0, 5 * DIA, 400)
    estados = propagar(estado_inicial, tiempos, j2=J2, coef_balistico=0.0)

    raan = _raan_desunwrapeada(estados)
    tasa_num = np.degrees(np.polyfit(tiempos, raan, 1)[0]) * DIA

    a, e, i = _elementos(estado_inicial)
    p = a * (1.0 - e**2)
    n = np.sqrt(MU_TIERRA / a**3)
    tasa_teo = np.degrees(-1.5 * n * J2 * (R_TIERRA / p) ** 2 * np.cos(i)) * DIA

    assert np.degrees(i) > 90.0, "el caso de prueba tiene que ser retrogrado (SSO)"
    assert tasa_teo > 0.0
    assert tasa_num > 0.0, "el nodo de una SSO precesa hacia el este"
    assert 0.5 < tasa_num < 2.0, f"fuera del orden de magnitud esperado: {tasa_num}"
    assert tasa_num == pytest.approx(tasa_teo, rel=0.02)


def test_sin_j2_el_nodo_no_precesa(estado_inicial: np.ndarray) -> None:
    """Control del test anterior: sin J2 el nodo queda fijo."""
    tiempos = np.linspace(0.0, 5 * DIA, 400)
    estados = propagar(estado_inicial, tiempos, j2=0.0, coef_balistico=0.0)

    raan = _raan_desunwrapeada(estados)
    tasa = abs(np.degrees(np.polyfit(tiempos, raan, 1)[0]) * DIA)

    assert tasa < 1e-6


def test_el_arrastre_baja_el_semieje_mayor(estado_inicial: np.ndarray) -> None:
    """El arrastre tiene que ser disipativo: frena y baja la orbita.

    El coeficiente balistico usado (0.02 m^2/kg) es un valor de prueba del
    orden de magnitud de un satelite de ~3.000 kg con unas decenas de m^2 de
    seccion; NO es un parametro ajustado de SAOCOM-1A, que se estima en el
    ajuste por lotes.
    """
    tiempos = [7 * DIA]

    sin_arrastre = propagar(estado_inicial, tiempos, coef_balistico=0.0)
    con_arrastre = propagar(estado_inicial, tiempos, coef_balistico=0.02)

    a_sin, _, _ = _elementos(sin_arrastre[0])
    a_con, _, _ = _elementos(con_arrastre[0])

    assert a_con < a_sin


def test_horizontes_del_protocolo(estado_inicial: np.ndarray) -> None:
    """La firma soporta pedir 1, 3 y 7 dias en una sola llamada."""
    tiempos = np.array([1.0, 3.0, 7.0]) * DIA

    estados = propagar(estado_inicial, tiempos)

    assert estados.shape == (3, 6)
    assert np.all(np.isfinite(estados))
