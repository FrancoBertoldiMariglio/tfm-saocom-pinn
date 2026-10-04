"""Propagador numerico con el modelo de fuerzas C-fair.

El modelo es **exactamente** el que usa el residuo de la PINN (decision C-fair,
`docs/plan-baseline-numerico.md` §2): dos cuerpos + J2 + arrastre exponencial.
Nada mas. Sin geopotencial de alto orden, sin tercer cuerpo, sin presion de
radiacion solar. Si se le agregara fisica, la comparacion PINN vs. numerico
dejaria de medir el metodo y pasaria a medir la riqueza del modelo.

Marco de trabajo: inercial geocentrico (GCRS), kilometros y segundos.
"""

from collections.abc import Sequence

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.integrate import solve_ivp

from tfm.physics.constantes import (
    ALTITUD_REF,
    ESCALA_ALTURA_REF,
    J2,
    MU_TIERRA,
    OMEGA_TIERRA,
    R_TIERRA,
    RHO0_REF,
)


def densidad_exponencial(altitud_km: ArrayLike) -> NDArray[np.float64]:
    """Densidad atmosferica segun el modelo exponencial de una sola banda.

    Parameters
    ----------
    altitud_km : array_like
        Altitud sobre el radio ecuatorial terrestre, en km.

    Returns
    -------
    numpy.ndarray
        Densidad en kg/m^3.

    Notes
    -----
    Los parametros salen de la banda 600-700 km de la Tabla 8-4 de Vallado
    (ver `tfm.physics.constantes`). Fuera de esa banda el modelo pierde
    validez, pero SAOCOM-1A vuela a ~622 km.
    """
    altitud = np.asarray(altitud_km, dtype=float)
    return RHO0_REF * np.exp(-(altitud - ALTITUD_REF) / ESCALA_ALTURA_REF)


def aceleracion(
    posicion: ArrayLike,
    velocidad: ArrayLike,
    *,
    j2: float = J2,
    coef_balistico: float = 0.0,
) -> NDArray[np.float64]:
    """Aceleracion total sobre el satelite: dos cuerpos + J2 + arrastre.

    Parameters
    ----------
    posicion : array_like, shape (3,)
        Posicion inercial en km.
    velocidad : array_like, shape (3,)
        Velocidad inercial en km/s.
    j2 : float, optional
        Armonico zonal J2. Pasar ``0.0`` apaga el achatamiento y deja el
        problema kepleriano puro.
    coef_balistico : float, optional
        Coeficiente balistico Cd * A / m en m^2/kg. Por defecto ``0.0``, o sea
        sin arrastre: el valor real depende del satelite y se estima en el
        ajuste por lotes, asi que no se inventa un default.

    Returns
    -------
    numpy.ndarray, shape (3,)
        Aceleracion en km/s^2.
    """
    r = np.asarray(posicion, dtype=float)
    v = np.asarray(velocidad, dtype=float)

    r_norm = float(np.linalg.norm(r))

    # Dos cuerpos.
    a = -MU_TIERRA * r / r_norm**3

    # J2: forma cartesiana estandar del gradiente del termino zonal de grado 2.
    if j2 != 0.0:
        z2_sobre_r2 = (r[2] / r_norm) ** 2
        factor = -1.5 * j2 * MU_TIERRA * R_TIERRA**2 / r_norm**5
        a = a + factor * np.array(
            [
                r[0] * (1.0 - 5.0 * z2_sobre_r2),
                r[1] * (1.0 - 5.0 * z2_sobre_r2),
                r[2] * (3.0 - 5.0 * z2_sobre_r2),
            ]
        )

    # Arrastre exponencial, contra la atmosfera que corrota con la Tierra.
    if coef_balistico != 0.0:
        omega = np.array([0.0, 0.0, OMEGA_TIERRA])
        v_rel = v - np.cross(omega, r)  # km/s
        rho = float(densidad_exponencial(r_norm - R_TIERRA))  # kg/m^3
        # a = -0.5 * (Cd A/m) * rho * |v_rel| * v_rel.
        # Con v_rel en km/s, el producto |v_rel| * v_rel esta en km^2/s^2 =
        # 1e6 m^2/s^2; el resultado en m/s^2 se pasa a km/s^2 dividiendo por
        # 1e3. Neto: factor 1e3.
        rapidez_rel = float(np.linalg.norm(v_rel))
        a = a - 0.5 * coef_balistico * rho * 1e3 * rapidez_rel * v_rel

    return a


def _derivada(
    _t: float,
    estado: NDArray[np.float64],
    j2: float,
    coef_balistico: float,
) -> NDArray[np.float64]:
    """Campo vectorial para ``solve_ivp``: d/dt [r, v] = [v, a(r, v)]."""
    aceleracion_total = aceleracion(
        estado[:3], estado[3:], j2=j2, coef_balistico=coef_balistico
    )
    return np.concatenate((estado[3:], aceleracion_total))


def propagar(
    estado_inicial: ArrayLike,
    tiempos: Sequence[float] | ArrayLike,
    *,
    j2: float = J2,
    coef_balistico: float = 0.0,
    metodo: str = "DOP853",
    rtol: float = 1e-10,
    atol: float = 1e-12,
) -> NDArray[np.float64]:
    """Propaga un estado inercial a los tiempos pedidos.

    Parameters
    ----------
    estado_inicial : array_like, shape (6,)
        ``[x, y, z, vx, vy, vz]`` en km y km/s, marco GCRS, en t = 0.
    tiempos : array_like, shape (n,)
        Segundos transcurridos desde la epoca de ``estado_inicial``. Para los
        horizontes del protocolo (1, 3 y 7 dias) se pasa
        ``np.array([1, 3, 7]) * 86400.0``. Deben ser monotonos y del mismo
        signo (se admite propagacion hacia atras con tiempos negativos).
    j2 : float, optional
        Armonico zonal. ``0.0`` da el caso kepleriano.
    coef_balistico : float, optional
        Cd * A / m en m^2/kg. ``0.0`` apaga el arrastre.
    metodo : str, optional
        Metodo de ``scipy.integrate.solve_ivp``. Por defecto ``"DOP853"``
        (Runge-Kutta explicito de orden 8): el problema no es rigido y el
        orden alto rinde mejor que RK45 a tolerancias apretadas.
    rtol, atol : float, optional
        Tolerancias del integrador. Los valores por defecto estan justificados
        en ``tests/test_propagador.py``: sobre 7 dias de propagacion
        kepleriana conservan energia y momento angular con error relativo por
        debajo de 1e-9, y la solucion coincide dentro de ~1 m con una
        integracion mucho mas fina (rtol=1e-13).

    Returns
    -------
    numpy.ndarray, shape (n, 6)
        Estados propagados, una fila por cada valor de ``tiempos``.

    Raises
    ------
    RuntimeError
        Si el integrador no llega al final del intervalo.
    """
    estado0 = np.asarray(estado_inicial, dtype=float)
    t_eval = np.asarray(tiempos, dtype=float)

    sol = solve_ivp(
        _derivada,
        t_span=(0.0, float(t_eval[-1])),
        y0=estado0,
        t_eval=t_eval,
        args=(j2, coef_balistico),
        method=metodo,
        rtol=rtol,
        atol=atol,
    )
    if not sol.success:
        raise RuntimeError(f"solve_ivp no convergio: {sol.message}")

    return sol.y.T
