"""Pseudo-observaciones a partir de TLEs (metodo de Levit y Marshall, 2011).

Cada TLE se evalua con SGP4 **en su propia epoca** (t = 0 respecto de ese
elset). Eso da un estado en marco TEME, que se convierte a GCRS porque el
propagador numerico trabaja en un marco inercial estandar.

La conversion TEME -> GCRS **no es opcional**: medido sobre el primer TLE real
de SAOCOM-1A, saltearla mete 41,7 km de error de posicion. La norma del vector
se conserva (la rotacion es ortogonal), asi que el error es puramente de
orientacion y no se ve mirando la altitud. Ver
`docs/plan-baseline-numerico.md` §2.
"""

import json
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from astropy import units as u
from astropy.coordinates import (
    GCRS,
    TEME,
    CartesianDifferential,
    CartesianRepresentation,
)
from astropy.time import Time
from numpy.typing import NDArray
from sgp4.api import Satrec


@dataclass(frozen=True)
class PseudoObservaciones:
    """Conjunto de pseudo-observaciones ordenado por epoca.

    Attributes
    ----------
    epocas : astropy.time.Time
        Epocas UTC de los elsets, shape ``(n,)``, en orden creciente.
    posiciones : numpy.ndarray
        Posiciones en GCRS, shape ``(n, 3)``, en km.
    velocidades : numpy.ndarray
        Velocidades en GCRS, shape ``(n, 3)``, en km/s.
    errores_sgp4 : numpy.ndarray
        Codigo de error devuelto por SGP4 para cada elset, shape ``(n,)``.
        Vale 0 cuando la evaluacion fue correcta.
    """

    epocas: Time
    posiciones: NDArray[np.float64]
    velocidades: NDArray[np.float64]
    errores_sgp4: NDArray[np.int_]

    def __len__(self) -> int:
        return len(self.errores_sgp4)


def cargar_elsets(ruta: str | Path) -> list[dict]:
    """Lee el JSON de elsets descargado de Space-Track.

    Parameters
    ----------
    ruta : str or pathlib.Path
        Ruta al archivo JSON (lista de objetos OMM con ``TLE_LINE1`` y
        ``TLE_LINE2``).

    Returns
    -------
    list of dict
        Los elsets tal como vienen en el archivo.
    """
    with open(ruta, encoding="utf-8") as archivo:
        return json.load(archivo)


def construir_pseudo_observaciones(
    elsets: Sequence[dict],
    *,
    descartar_con_error: bool = True,
) -> PseudoObservaciones:
    """Convierte elsets en pseudo-observaciones GCRS ordenadas por epoca.

    Parameters
    ----------
    elsets : sequence of dict
        Elsets con las claves ``TLE_LINE1`` y ``TLE_LINE2``.
    descartar_con_error : bool, optional
        Si es ``True`` (por defecto) se sacan los elsets cuyo ``sgp4()``
        devolvio un codigo distinto de 0. Si es ``False`` se conservan, con su
        codigo en ``errores_sgp4`` y su estado sin convertir de marco (SGP4
        devuelve ``nan`` en ese caso), para poder auditar cuantos y cuales
        fallaron.

    Returns
    -------
    PseudoObservaciones
        Estructura ordenada por epoca creciente.
    """
    jd_enteros: list[float] = []
    jd_fracciones: list[float] = []
    posiciones: list[Sequence[float]] = []
    velocidades: list[Sequence[float]] = []
    errores: list[int] = []

    for elset in elsets:
        sat = Satrec.twoline2rv(elset["TLE_LINE1"], elset["TLE_LINE2"])
        # Evaluacion en la epoca propia del elset: t = 0.
        error, r_teme, v_teme = sat.sgp4(sat.jdsatepoch, sat.jdsatepochF)
        if error != 0 and descartar_con_error:
            continue
        jd_enteros.append(sat.jdsatepoch)
        jd_fracciones.append(sat.jdsatepochF)
        posiciones.append(r_teme)
        velocidades.append(v_teme)
        errores.append(error)

    epocas = Time(jd_enteros, jd_fracciones, format="jd", scale="utc")
    r_teme = np.array(posiciones, dtype=float)
    v_teme = np.array(velocidades, dtype=float)
    errores_arr = np.array(errores, dtype=int)

    orden = np.argsort(epocas.jd)
    epocas = epocas[orden]
    r_teme = r_teme[orden]
    v_teme = v_teme[orden]
    errores_arr = errores_arr[orden]

    r_gcrs, v_gcrs = teme_a_gcrs(r_teme, v_teme, epocas)

    return PseudoObservaciones(
        epocas=epocas,
        posiciones=r_gcrs,
        velocidades=v_gcrs,
        errores_sgp4=errores_arr,
    )


def teme_a_gcrs(
    posiciones_teme: NDArray[np.float64],
    velocidades_teme: NDArray[np.float64],
    epocas: Time,
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Rota estados de TEME a GCRS, arrastrando tambien la velocidad.

    Parameters
    ----------
    posiciones_teme : numpy.ndarray, shape (n, 3)
        Posiciones en km.
    velocidades_teme : numpy.ndarray, shape (n, 3)
        Velocidades en km/s.
    epocas : astropy.time.Time, shape (n,)
        Epocas de cada estado.

    Returns
    -------
    tuple of numpy.ndarray
        ``(posiciones, velocidades)`` en GCRS, mismas unidades y shapes.

    Notes
    -----
    La velocidad va como ``CartesianDifferential`` adjunta a la representacion
    cartesiana; si no se adjunta, ``astropy`` rota la posicion pero la
    velocidad queda en el marco viejo, que es un error silencioso.
    """
    representacion = CartesianRepresentation(
        posiciones_teme.T * u.km,
        differentials=CartesianDifferential(velocidades_teme.T * u.km / u.s),
    )
    en_teme = TEME(representacion, obstime=epocas)
    en_gcrs = en_teme.transform_to(GCRS(obstime=epocas))

    posiciones = np.atleast_2d(en_gcrs.cartesian.xyz.to_value(u.km).T)
    velocidades = np.atleast_2d(
        en_gcrs.cartesian.differentials["s"].d_xyz.to_value(u.km / u.s).T
    )
    return posiciones, velocidades
