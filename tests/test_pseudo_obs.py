"""Tests de `tfm.data.pseudo_obs`.

El test de regresion de marcos es el mas importante del modulo: un error en la
conversion TEME -> GCRS es grande (decenas de km) y **silencioso**, porque la
rotacion conserva la norma del vector y por lo tanto la altitud.
"""

from pathlib import Path

import numpy as np
import pytest

from tfm.data.pseudo_obs import cargar_elsets, construir_pseudo_observaciones

RAIZ = Path(__file__).resolve().parents[1]
RUTA_TLES = RAIZ / "data" / "raw" / "tles" / "saocom1a_2024-11-23_2026-05-17.json"


@pytest.fixture(scope="module")
def elsets() -> list[dict]:
    if not RUTA_TLES.exists():
        pytest.skip(f"no esta el archivo de TLEs: {RUTA_TLES}")
    return cargar_elsets(RUTA_TLES)


def test_regresion_marcos_primer_tle(elsets: list[dict]) -> None:
    """Reproduce los numeros medidos el 2026-09-15 sobre el primer TLE real.

    Valores de referencia (plan-baseline-numerico.md §3.1):
      - error de SGP4 = 0
      - |r| = 7003.633294 km, igual en TEME y en GCRS (rotacion ortogonal)
      - |r_TEME - r_GCRS| = 41.706 km

    Las tolerancias son las de las cifras publicadas en el plan: 1e-6 km para
    las normas (6 decimales) y 1e-3 km para la diferencia (3 decimales).
    """
    obs = construir_pseudo_observaciones(elsets[:1])

    assert len(obs) == 1
    assert obs.errores_sgp4[0] == 0

    norma_gcrs = float(np.linalg.norm(obs.posiciones[0]))
    assert norma_gcrs == pytest.approx(7003.633294, abs=1e-6)

    # Mismo estado sin convertir de marco, para medir la diferencia.
    from sgp4.api import Satrec

    sat = Satrec.twoline2rv(elsets[0]["TLE_LINE1"], elsets[0]["TLE_LINE2"])
    error, r_teme, _ = sat.sgp4(sat.jdsatepoch, sat.jdsatepochF)
    assert error == 0

    norma_teme = float(np.linalg.norm(r_teme))
    assert norma_teme == pytest.approx(7003.633294, abs=1e-6)

    diferencia = float(np.linalg.norm(obs.posiciones[0] - np.array(r_teme)))
    assert diferencia == pytest.approx(41.706, abs=1e-3)


def test_velocidad_tambien_se_rota(elsets: list[dict]) -> None:
    """La velocidad tiene que rotar con la posicion, no quedarse en TEME.

    Si se olvidara el ``CartesianDifferential``, la velocidad saldria identica
    a la de entrada. El umbral de 1e-4 km/s es holgado: la rotacion TEME->GCRS
    en 2024 es de ~0.34 grados, que sobre 7.5 km/s da del orden de 0.04 km/s.
    """
    from sgp4.api import Satrec

    sat = Satrec.twoline2rv(elsets[0]["TLE_LINE1"], elsets[0]["TLE_LINE2"])
    _, _, v_teme = sat.sgp4(sat.jdsatepoch, sat.jdsatepochF)

    obs = construir_pseudo_observaciones(elsets[:1])

    assert np.linalg.norm(obs.velocidades[0] - np.array(v_teme)) > 1e-4
    # La norma se conserva, porque TEME -> GCRS es una rotacion. La tolerancia
    # es 1e-8 y no la precision de maquina: medido, la diferencia de norma es
    # de 1.7e-8 km/s (17 micrometros por segundo), residuo numerico de como
    # astropy compone la cadena de transformaciones. Es ruido, no fisica.
    assert float(np.linalg.norm(obs.velocidades[0])) == pytest.approx(
        float(np.linalg.norm(v_teme)), rel=1e-8
    )


def test_salida_ordenada_por_epoca(elsets: list[dict]) -> None:
    """Las pseudo-observaciones salen ordenadas por epoca creciente."""
    obs = construir_pseudo_observaciones(elsets[:50])

    assert np.all(np.diff(obs.epocas.jd) >= 0)
    assert obs.posiciones.shape == (len(obs), 3)
    assert obs.velocidades.shape == (len(obs), 3)


def _elset_que_falla(elset_valido: dict) -> dict:
    """Devuelve una copia del elset con excentricidad invalida (e = 0.9999999).

    SGP4 devuelve codigo de error 4 ("semi-latus rectum < 0") y estado ``nan``.
    """
    linea2 = elset_valido["TLE_LINE2"]
    return {
        "TLE_LINE1": elset_valido["TLE_LINE1"],
        "TLE_LINE2": linea2[:26] + "9999999" + linea2[33:],
    }


def test_elsets_con_error_se_descartan_por_defecto(elsets: list[dict]) -> None:
    """Un elset que hace fallar a SGP4 no debe entrar en las observaciones."""
    entrada = [elsets[0], _elset_que_falla(elsets[0]), elsets[1]]

    obs = construir_pseudo_observaciones(entrada)

    assert len(obs) == 2
    assert np.all(obs.errores_sgp4 == 0)
    assert np.all(np.isfinite(obs.posiciones))
    assert np.all(np.isfinite(obs.velocidades))


def test_elsets_con_error_se_pueden_marcar_en_vez_de_descartar(
    elsets: list[dict],
) -> None:
    """Con ``descartar_con_error=False`` se conservan, marcados con su codigo."""
    entrada = [elsets[0], _elset_que_falla(elsets[0])]

    obs = construir_pseudo_observaciones(entrada, descartar_con_error=False)

    assert len(obs) == 2
    assert (obs.errores_sgp4 != 0).sum() == 1
    fallado = obs.errores_sgp4 != 0
    assert obs.errores_sgp4[fallado][0] == 4
    # El estado del que fallo no es utilizable.
    assert not np.all(np.isfinite(obs.posiciones[fallado]))
