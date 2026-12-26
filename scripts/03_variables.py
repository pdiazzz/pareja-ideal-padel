"""Etapa 3. Calcula las variables con información anterior a cada partido.

Autor: Pablo Díaz Merchante
Entradas: data/processed/partidos.csv y data/raw/perfiles.csv
(perfiles: jugador, lado, mano; el nombre, normalizado como en la etapa 2)
"""
from collections import defaultdict
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
K = 24  # cuánto cambia el Elo tras cada partido


def prob_elo(elo_a, elo_b):
    """Probabilidad de que gane A según la diferencia de Elo."""
    return 1 / (1 + 10 ** ((elo_b - elo_a) / 400))


def calcular(partidos, perfiles):
    elo = defaultdict(lambda: 1500.0)
    rodaje = defaultdict(int)
    lado = perfiles.set_index("jugador")["lado"].to_dict()
    mano = perfiles.set_index("jugador")["mano"].to_dict()

    def distintos(dato, x, y):
        """1 si los dos valores se conocen y son distintos."""
        return int(None not in (dato.get(x), dato.get(y)) and dato[x] != dato[y])

    filas = []
    for p in partidos.sort_values("fecha").itertuples():
        nivel_a = (elo[p.a1] + elo[p.a2]) / 2
        nivel_b = (elo[p.b1] + elo[p.b2]) / 2
        esperado = prob_elo(nivel_a, nivel_b)
        gana_a = int(p.ganador == "A")
        # Primero se guardan los valores previos al partido...
        filas.append({
            "fecha": p.fecha, "pareja_a": p.pareja_a, "pareja_b": p.pareja_b,
            "dif_elo": nivel_a - nivel_b, "esperado": esperado,
            "dif_lados": distintos(lado, p.a1, p.a2) - distintos(lado, p.b1, p.b2),
            "dif_manos": distintos(mano, p.a1, p.a2) - distintos(mano, p.b1, p.b2),
            "rodaje_a": rodaje[p.pareja_a], "rodaje_b": rodaje[p.pareja_b],
            "gana_a": gana_a,
        })
        # ...y después se actualizan con el resultado
        cambio = K * (gana_a - esperado)
        for j in (p.a1, p.a2):
            elo[j] += cambio
        for j in (p.b1, p.b2):
            elo[j] -= cambio
        rodaje[p.pareja_a] += 1
        rodaje[p.pareja_b] += 1
    return pd.DataFrame(filas)


if __name__ == "__main__":
    partidos = pd.read_csv(RAIZ / "data" / "processed" / "partidos.csv", parse_dates=["fecha"])
    perfiles = pd.read_csv(RAIZ / "data" / "raw" / "perfiles.csv")
    calcular(partidos, perfiles).to_csv(
        RAIZ / "data" / "processed" / "variables.csv", index=False)
    # Pendiente: añadir las diferencias de edad y de altura
