"""Etapa 1. Descarga los partidos de Padel API y los guarda sin modificar.

Autor: Pablo Díaz Merchante
Antes de usarlo hay que confirmar la ruta y los campos en la documentación:
https://padelapi.org/docs
"""
import json
import logging
import os
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parents[1]
URL = "https://padelapi.org/api/matches"

logging.basicConfig(filename=RAIZ / "logs" / "etl.log", level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s")


def descargar_pagina(pagina, token, intentos=3):
    """Pide una página y reintenta si la API falla o se supera el límite (429)."""
    for intento in range(1, intentos + 1):
        try:
            r = requests.get(URL, params={"page": pagina, "per_page": 50},
                             headers={"Authorization": f"Bearer {token}"}, timeout=30)
            r.raise_for_status()
            return r.json()
        except requests.RequestException as error:
            logging.warning("Página %s, intento %s: %s", pagina, intento, error)
            time.sleep(10 * intento)
    raise RuntimeError(f"No se pudo descargar la página {pagina}")


if __name__ == "__main__":
    load_dotenv(RAIZ / ".env")
    token = os.getenv("PADEL_API_TOKEN")
    if not token:
        raise SystemExit("Falta PADEL_API_TOKEN en el archivo .env")
    datos = descargar_pagina(1, token)
    destino = RAIZ / "data" / "raw" / "partidos_p1.json"
    destino.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
    logging.info("Página 1 guardada en %s", destino.name)
    # Pendiente: recorrer todas las páginas y pasar el JSON a partidos.csv
