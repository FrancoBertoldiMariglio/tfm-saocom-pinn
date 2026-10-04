"""Constantes fisicas del modelo de fuerzas C-fair (J2 + drag exponencial).

Todas las constantes viven aca, en un solo lugar. Ninguna esta escrita "de
memoria": o sale de ``astropy.constants`` o tiene la fuente citada en el
comentario de al lado.

Unidades de trabajo del proyecto: kilometros, segundos, kilogramos.
"""

import numpy as np
from astropy import constants as const
from astropy import units as u

# --- Gravedad ----------------------------------------------------------------

#: Parametro gravitacional terrestre [km^3/s^2].
#: Fuente: ``astropy.constants.GM_earth`` (IAU 2015 Resolution B3, valor nominal).
MU_TIERRA: float = float(const.GM_earth.to_value(u.km**3 / u.s**2))

#: Radio ecuatorial terrestre [km].
#: Fuente: ``astropy.constants.R_earth`` (IAU 2015 Resolution B3, valor nominal).
R_TIERRA: float = float(const.R_earth.to_value(u.km))

#: Coeficiente armonico zonal normalizado de grado 2, orden 0, del modelo EGM96
#: (Lemoine et al., 1998, NASA/TP-1998-206861). Se deja explicito para que J2
#: quede derivado de una cifra publicada y no de un numero suelto.
_C20_NORMALIZADO_EGM96: float = -4.841653537e-4

#: Armonico zonal J2 (sin normalizar), derivado como J2 = -sqrt(5) * C20_norm.
#: Da 1.08262668e-3, el valor estandar de EGM96.
J2: float = float(-np.sqrt(5.0) * _C20_NORMALIZADO_EGM96)

# --- Rotacion terrestre ------------------------------------------------------

#: Velocidad angular media de rotacion de la Tierra [rad/s].
#: Fuente: IERS Conventions (2010), IERS Technical Note No. 36, Tabla 1.1
#: (valor nominal de WGS-84 / IAU: 7.292115e-5 rad/s).
#: Se usa para la velocidad relativa a la atmosfera en el termino de arrastre.
OMEGA_TIERRA: float = 7.292115e-5

# --- Atmosfera exponencial ---------------------------------------------------
# Modelo rho(h) = RHO0_REF * exp(-(h - ALTITUD_REF) / ESCALA_ALTURA_REF).
# Fuente: Vallado, "Fundamentals of Astrodynamics and Applications" (4a ed.,
# 2013), Tabla 8-4 "Exponential Atmospheric Model", fila 600-700 km.
# Se elige esa fila porque SAOCOM-1A vuela a ~622 km (CLAUDE.md §16.1), o sea
# adentro de la banda. El modelo NO es valido lejos de esa altitud.

#: Altitud de referencia de la banda [km].
ALTITUD_REF: float = 600.0

#: Densidad nominal a ``ALTITUD_REF`` [kg/m^3].
RHO0_REF: float = 1.454e-13

#: Altura de escala de la banda [km].
ESCALA_ALTURA_REF: float = 71.835
