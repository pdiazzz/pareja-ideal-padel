"""Etapa 5. Prepara el prompt con los resultados del modelo.

Autor: Pablo Díaz Merchante
El LLM solo redacta: no calcula ni predice. Una persona revisa cada informe.
"""
import json
import re

PROMPT = """Actúa como analista de datos de un equipo profesional de pádel.
Escribe para un entrenador sin conocimientos de estadística.

Te doy en JSON los resultados de un modelo para una posible pareja:
{datos_pareja}

Redacta un informe de 200 palabras como máximo con estos apartados:
1. Valoración general: probabilidad de victoria estimada y su margen de error.
2. Dos puntos fuertes de la pareja.
3. Dos riesgos o dudas.
4. Una recomendación práctica para los primeros partidos.

Reglas:
- Usa solo los datos del JSON. No añadas información externa sobre los jugadores.
- Cita la cifra en la que se apoya cada afirmación.
- Si falta un dato, escribe "dato no disponible".
- Si la pareja tiene pocos datos, avisa de que la conclusión es provisional.
- No presentes las asociaciones como causas."""


def crear_prompt(datos_pareja):
    return PROMPT.replace("{datos_pareja}",
                          json.dumps(datos_pareja, ensure_ascii=False, indent=2))


def cifras_no_respaldadas(informe, datos_pareja):
    """Devuelve las cifras del informe que no aparecen en los datos."""
    def cifras(texto):
        return set(re.findall(r"\d+(?:\.\d+)?", re.sub(r"(\d),(\d)", r"\1.\2", texto)))
    return cifras(informe) - cifras(json.dumps(datos_pareja))


if __name__ == "__main__":
    # Valores inventados para enseñar el formato
    ejemplo = {"pareja": "Jugador A y Jugador B", "prob_victoria_pct": 58,
               "margen_error_pct": 7, "lados_compatibles": True, "partidos_juntos": 0}
    print(crear_prompt(ejemplo))
