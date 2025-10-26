# Hito de Sprint Completado: Sprint 10 - Integración de Datos de Sentimiento

**Fecha de Finalización:** 25 de octubre de 2025

**Objetivo del Sprint:**
"Incorporar datos de sentimiento de fuentes externas (ej. redes sociales) para enriquecer el análisis del impacto de los eventos de gobernanza en los mercados de criptoactivos."

**Entregables Clave:**

1.  **`requirements.txt`:**
    *   Se han añadido las librerías `tweepy` y `nltk` para la extracción de datos de Twitter y el análisis de sentimiento.

2.  **`src/connectors/sentiment_connector.py`:**
    *   Nuevo conector implementado con la función `get_tweets_sentiment` que utiliza la API de Twitter (v1.1) y NLTK VADER para extraer tweets relacionados con una consulta, filtrarlos por fecha y calcular su sentimiento compuesto, positivo, negativo y neutral.
    *   Manejo de credenciales de la API de Twitter a través de variables de entorno (`.env`).

3.  **`main.py`:**
    *   Se ha añadido la importación del nuevo `sentiment_connector`.
    *   Se ha integrado la lógica para extraer datos de sentimiento utilizando `get_tweets_sentiment` para un rango de fechas relevante alrededor de los eventos de gobernanza (estimado a partir de los bloques de inicio y fin de los eventos).
    *   Los datos de sentimiento extraídos se guardan en `data/processed/compound_governance_sentiment.csv`.

4.  **`src/analysis/event_analyzer.py`:**
    *   La función `analyze_all_governance_events` ahora acepta un parámetro `sentiment_df`.
    *   Dentro de esta función, se ha añadido lógica para filtrar los datos de sentimiento relevantes para la ventana de cada evento de gobernanza y calcular métricas de sentimiento (sentimiento compuesto promedio, desviación estándar y número de tweets).
    *   Estas métricas de sentimiento se incluyen en el diccionario `event_result` que retorna la función.

5.  **`notebooks/01_onchain_data_exploration.ipynb`:**
    *   Se ha añadido una nueva celda de código para cargar los datos de sentimiento desde `compound_governance_sentiment.csv`.
    *   La celda de análisis estadístico (Sección 4) ha sido modificada para recalcular los CARs y las pruebas estadísticas, asegurando que los datos de sentimiento se integren correctamente en la estructura de `all_events_car_data_with_sentiment`.
    *   Se ha añadido una nueva sección ("6. Análisis de Sentimiento") para explorar las métricas de sentimiento integradas en los datos de los eventos.
    *   Se ha incluido una nueva sección de visualización ("7. Visualización de Sentimiento y su Correlación con CAR") que utiliza Plotly para mostrar la evolución del sentimiento y su relación con los retornos anormales.
    *   La sección "Próximos Pasos" (ahora "8. Próximos Pasos en el Notebook") ha sido actualizada para reflejar la integración del sentimiento.
    *   La celda de análisis de CAR individual (Sección 6) ha sido actualizada para utilizar la lista de eventos con sentimiento.

**Valor Aportado al Proyecto:**

Este sprint ha introducido una nueva dimensión al análisis de eventos de gobernanza al integrar datos de sentimiento. Esto permite:
*   **Análisis Multidimensional:** Correlacionar las reacciones del mercado (retornos anormales) con el sentimiento público, proporcionando una comprensión más profunda de los factores que influyen en el impacto de la gobernanza.
*   **Identificación de Causas:** Ayuda a identificar si un evento de gobernanza genera una reacción positiva o negativa en el sentimiento, lo que a su vez puede influir en los movimientos de precios.
*   **Detección Temprana de Tendencias:** Los datos de sentimiento pueden servir como un indicador temprano de la percepción del mercado antes o durante un evento.
*   **Base para Modelos Predictivos:** Los datos de sentimiento pueden ser utilizados como características adicionales en futuros modelos predictivos del impacto de la gobernanza.

**Estimación de Horas-Hombre Ahorradas (sin IA):**

Se estima que la realización de este sprint, incluyendo la investigación de APIs de sentimiento, la implementación del conector, la integración en el pipeline de datos y análisis, y la creación de nuevas visualizaciones en el notebook, habría requerido aproximadamente **30-35 horas-hombre** si hubiera sido ejecutado por un equipo de desarrollo humano. La asistencia de la IA ha permitido una finalización mucho más rápida y eficiente.
