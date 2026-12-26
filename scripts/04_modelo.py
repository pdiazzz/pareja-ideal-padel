"""Etapa 4. Compara el modelo base (solo nivel) con el de compatibilidad.

Autor: Pablo Díaz Merchante
Entrena con los partidos antiguos y evalúa en los recientes de parejas nuevas.
"""
from pathlib import Path

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

RAIZ = Path(__file__).resolve().parents[1]
BASE = ["dif_elo"]
COMPLETO = BASE + ["dif_lados", "dif_manos", "rodaje_a", "rodaje_b"]
PAREJA_NUEVA = 15  # partidos juntos


def comparar(df, proporcion_prueba=0.2):
    df = df.sort_values("fecha")
    corte = int(len(df) * (1 - proporcion_prueba))
    entreno, prueba = df.iloc[:corte], df.iloc[corte:]
    prueba = prueba[prueba[["rodaje_a", "rodaje_b"]].min(axis=1) < PAREJA_NUEVA]
    if prueba["gana_a"].nunique() < 2:
        raise ValueError("No hay suficientes partidos de parejas nuevas para evaluar")
    modelos = {
        "Base (solo Elo)": (make_pipeline(StandardScaler(), LogisticRegression()), BASE),
        "Compatibilidad (logística)":
            (make_pipeline(StandardScaler(), LogisticRegression()), COMPLETO),
        "Compatibilidad (Random Forest)":
            (RandomForestClassifier(300, min_samples_leaf=20, random_state=1), COMPLETO),
    }
    filas = []
    for nombre, (modelo, columnas) in modelos.items():
        modelo.fit(entreno[columnas], entreno["gana_a"])
        prob = modelo.predict_proba(prueba[columnas])[:, 1]
        filas.append({"modelo": nombre, "log_loss": log_loss(prueba["gana_a"], prob),
                      "brier": brier_score_loss(prueba["gana_a"], prob),
                      "auc": roc_auc_score(prueba["gana_a"], prob)})
    return pd.DataFrame(filas)


if __name__ == "__main__":
    datos = pd.read_csv(RAIZ / "data" / "processed" / "variables.csv", parse_dates=["fecha"])
    print(comparar(datos).round(3).to_string(index=False))
