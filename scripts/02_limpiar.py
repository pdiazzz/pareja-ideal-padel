"""Etapa 2. Limpia los partidos y comprueba que son válidos.

Autor: Pablo Díaz Merchante
Entrada: data/raw/partidos.csv con las columnas
fecha, torneo, categoria, ronda, a1, a2, b1, b2, ganador (A o B), retirada (0 o 1)
"""
import logging
import unicodedata
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
JUGADORES = ["a1", "a2", "b1", "b2"]

logging.basicConfig(filename=RAIZ / "logs" / "etl.log", level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s")


def normalizar(nombre):
    """Quita tildes, mayúsculas y espacios sobrantes."""
    texto = unicodedata.normalize("NFKD", str(nombre))
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return " ".join(texto.lower().split())


def id_pareja(x, y):
    """La pareja A-B y la B-A reciben el mismo identificador."""
    return " | ".join(sorted([x, y]))


def limpiar(df):
    df = df.copy()
    df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")
    for col in JUGADORES:
        df[col] = df[col].map(normalizar)
    df["pareja_a"] = [id_pareja(x, y) for x, y in zip(df["a1"], df["a2"])]
    df["pareja_b"] = [id_pareja(x, y) for x, y in zip(df["b1"], df["b2"])]
    # El mismo partido puede llegar con las parejas intercambiadas
    df["cruce"] = [" vs ".join(sorted(p)) for p in zip(df["pareja_a"], df["pareja_b"])]
    df = df[df["retirada"] == 0]
    df = df.drop_duplicates(["fecha", "torneo", "ronda", "cruce"])
    return df.sort_values("fecha").reset_index(drop=True)


def comprobar(df):
    """Detiene el proceso si los datos no son válidos."""
    if df["fecha"].isna().any():
        raise ValueError("Hay fechas no válidas")
    if (df[JUGADORES].nunique(axis=1) != 4).any():
        raise ValueError("Hay partidos sin cuatro jugadores distintos")
    if not df["ganador"].isin(["A", "B"]).all():
        raise ValueError("Hay partidos sin ganador válido")


if __name__ == "__main__":
    try:
        crudo = pd.read_csv(RAIZ / "data" / "raw" / "partidos.csv")
    except FileNotFoundError:
        logging.error("No existe data/raw/partidos.csv")
        raise SystemExit("Falta data/raw/partidos.csv")
    limpio = limpiar(crudo)
    comprobar(limpio)
    limpio.to_csv(RAIZ / "data" / "processed" / "partidos.csv", index=False)
    logging.info("Limpieza: %s filas leídas, %s eliminadas",
                 len(crudo), len(crudo) - len(limpio))
    # Pendiente: comparar nombres parecidos con rapidfuzz y revisarlos a mano
