# La pareja ideal: predecir la compatibilidad en el pádel profesional

**Autor:** Pablo Díaz Merchante

Caso práctico de diseño de un proyecto de análisis de datos deportivos.

## Objetivo

Estudiar si se puede predecir el rendimiento de una pareja de pádel que todavía no ha jugado junta a partir del perfil individual de cada jugador.

## Estado del proyecto

Es una **propuesta de diseño**: no contiene datos ni resultados reales. Los scripts son un esqueleto que muestra cómo se organizaría cada etapa. Los gráficos del informe usan **datos simulados**.

Debido a ello, en algunos códigos salen comentarios con conceptos "pendientes", que se deberían realizar en caso de hacer la implementación completa.

## Estructura

| Carpeta o archivo | Contenido |
| --- | --- |
| `data/raw/` | Datos originales, nunca se modifican |
| `data/processed/` | Datos limpios |
| `scripts/` | Una etapa por archivo, numeradas en orden de ejecución |
| `reports/informe.qmd` | Informe reproducible en Quarto |
| `logs/` | Registro de cada ejecución |

## Cómo generar el informe

Hacen falta [Python](https://www.python.org/downloads/) y [Quarto](https://quarto.org/docs/get-started/).

```bash
pip install -r requirements.txt
quarto render reports/informe.qmd --to html
```

El resultado es `reports/informe.html`. Para obtener el PDF, cambia `html` por `typst`.

## Flujo de trabajo

1. `01_importar.py`: descarga los partidos de Padel API.
2. `02_limpiar.py`: normaliza nombres, elimina duplicados y comprueba los datos.
3. `03_variables.py`: calcula Elo, rodaje y complementariedad.
4. `04_modelo.py`: compara el modelo base con el de compatibilidad.
5. `05_informe_llm.py`: prepara el prompt para el LLM.

La clave de la API se guarda en un archivo `.env` (`PADEL_API_TOKEN=...`) que no se sube al repositorio.

