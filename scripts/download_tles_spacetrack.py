"""Descarga TLEs históricos de SAOCOM-1A desde Space-Track.

Requiere cuenta gratuita en https://www.space-track.org/
Credenciales en .env: SPACETRACK_USERNAME y SPACETRACK_PASSWORD

Endpoint: GP_History (formato 3le devuelve nombre + linea1 + linea2).
Documentación: https://www.space-track.org/documentation#/api

Output: data/raw/tles/saocom1a_<inicio>_<fin>.3le
        data/raw/tles/saocom1a_<inicio>_<fin>.json  (mismo histórico, JSON)
"""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests
from dotenv import load_dotenv

# Configuración SAOCOM-1A (ver CLAUDE.md §3)
NORAD_ID = 43641

# Fecha de lanzamiento de SAOCOM-1A (CLAUDE.md §3). Por defecto se descarga la
# vida completa del satelite: el recorte previo a 18 meses era una decision de
# alcance, no un limite de la fuente, y dejaba el bin de actividad solar baja con
# muy pocos episodios independientes (ver docs/hallazgo-maniobras.md §6).
FECHA_LANZAMIENTO = datetime(2018, 10, 8, tzinfo=timezone.utc)

# Meses hacia atras desde hoy. None = desde el lanzamiento.
# Se puede acotar desde la linea de comandos: python3 script.py --meses 18
WINDOW_MONTHS: int | None = None

BASE_URL = "https://www.space-track.org"
LOGIN_URL = f"{BASE_URL}/ajaxauth/login"
LOGOUT_URL = f"{BASE_URL}/ajaxauth/logout"

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "data" / "raw" / "tles"

TIMEOUT_SECONDS = 120


def load_credentials() -> tuple[str, str]:
    load_dotenv()
    user = os.getenv("SPACETRACK_USERNAME")
    pwd = os.getenv("SPACETRACK_PASSWORD")
    if not user or not pwd:
        raise RuntimeError(
            "Credenciales no encontradas. Copiá .env.example a .env y completá "
            "SPACETRACK_USERNAME y SPACETRACK_PASSWORD."
        )
    return user, pwd


def fetch_tles(session: requests.Session, norad_id: int, start: datetime, end: datetime) -> tuple[str, list[dict]]:
    """Devuelve (texto en formato 3LE, lista de dicts JSON)."""
    start_iso = start.strftime("%Y-%m-%d")
    end_iso = end.strftime("%Y-%m-%d")

    base_query = (
        f"/basicspacedata/query/class/gp_history"
        f"/NORAD_CAT_ID/{norad_id}"
        f"/EPOCH/{start_iso}--{end_iso}"
        f"/orderby/EPOCH%20asc"
    )

    url_3le = f"{BASE_URL}{base_query}/format/3le"
    url_json = f"{BASE_URL}{base_query}/format/json"

    print(f"Solicitando 3LE: {url_3le}")
    r = session.get(url_3le, timeout=TIMEOUT_SECONDS)
    r.raise_for_status()
    text_3le = r.text

    print(f"Solicitando JSON: {url_json}")
    r = session.get(url_json, timeout=TIMEOUT_SECONDS)
    r.raise_for_status()
    data_json = r.json()

    return text_3le, data_json


def main() -> None:
    user, pwd = load_credentials()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    meses = WINDOW_MONTHS
    if "--meses" in sys.argv:
        meses = int(sys.argv[sys.argv.index("--meses") + 1])

    end = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    start = end - timedelta(days=meses * 30) if meses else FECHA_LANZAMIENTO
    print(f"Ventana: {start.date()} -> {end.date()} ({(end - start).days} dias)")

    print(f"Ventana solicitada: {start.date()}  →  {end.date()}")
    print(f"NORAD: {NORAD_ID} (SAOCOM-1A)")

    with requests.Session() as session:
        print("\nLogin en Space-Track ...")
        login = session.post(
            LOGIN_URL,
            data={"identity": user, "password": pwd},
            timeout=TIMEOUT_SECONDS,
        )
        login.raise_for_status()
        if "Failed" in login.text or "invalid" in login.text.lower():
            raise RuntimeError(f"Login fallido: {login.text[:200]}")
        print("OK")

        try:
            text_3le, data_json = fetch_tles(session, NORAD_ID, start, end)
        finally:
            session.get(LOGOUT_URL, timeout=TIMEOUT_SECONDS)

    tag = f"{start.date()}_{end.date()}"
    path_3le = OUTPUT_DIR / f"saocom1a_{tag}.3le"
    path_json = OUTPUT_DIR / f"saocom1a_{tag}.json"

    path_3le.write_text(text_3le, encoding="utf-8")
    path_json.write_text(json.dumps(data_json, indent=2), encoding="utf-8")

    n_lines = sum(1 for _ in text_3le.splitlines() if _.strip())
    n_elsets = n_lines // 3
    print(f"\nGuardado:")
    print(f"  {path_3le}  ({path_3le.stat().st_size/1024:.1f} KB)")
    print(f"  {path_json}  ({path_json.stat().st_size/1024:.1f} KB)")
    print(f"\nElsets descargados: ~{n_elsets}")
    print(f"Registros JSON: {len(data_json)}")

    if data_json:
        first = data_json[0]["EPOCH"]
        last = data_json[-1]["EPOCH"]
        print(f"Rango real de epochs: {first}  →  {last}")


if __name__ == "__main__":
    try:
        main()
    except (requests.RequestException, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
