"""Configuracion de pytest: pone ``src/`` en el path.

El repo todavia no tiene ``pyproject.toml``, asi que no hay instalacion
editable. Con esto los tests corren con ``python -m pytest`` desde la raiz.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
