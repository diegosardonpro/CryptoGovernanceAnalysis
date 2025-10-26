# Hito de Sprint Completado: Sprint 9 - Refinamiento del Modelo de Retorno Normal

**Fecha de Finalización:** 25 de octubre de 2025

**Objetivo del Sprint:**
"Mejorar la precisión del cálculo de retornos anormales mediante la exploración e implementación de modelos de retorno normal más sofisticados, como el Modelo de Mercado o el Modelo Fama-French."

**Entregables Clave:**

1.  **`src/analysis/event_analyzer.py`:**
    *   **Refactorización de `calculate_abnormal_returns`:** La función ahora acepta los parámetros `normal_return_model` (con opciones 'mean' y 'market_model') y `market_returns_df` para permitir la selección del modelo de retorno normal.
    *   **Implementación de `market_model_regression`:** Nueva función que realiza una regresión lineal simple para estimar el alpha y beta de un activo contra un índice de mercado, utilizada para determinar el retorno normal en el modelo de mercado.
    *   **Actualización de `analyze_all_governance_events`:** La firma de la función ha sido modificada para aceptar `normal_return_model` y `market_returns_df`, permitiendo la propagación de estos parámetros al cálculo de retornos anormales para múltiples eventos.

2.  **`main.py`:**
    *   **Adquisición de Datos del Índice de Mercado:** Se ha integrado la lógica para obtener datos históricos OHLCV de un proxy de índice de mercado (ETH/USDT) utilizando `exchange_connector.get_ohlcv`.
    *   **Configuración del Modelo de Mercado:** La llamada a `analyze_all_governance_events` ahora pasa los datos del índice de mercado (`market_prices_df`) y establece `normal_return_model='market_model'`, activando el cálculo de retornos anormales basado en el modelo de mercado.

3.  **`notebooks/01_onchain_data_exploration.ipynb`:**
    *   **Carga de Datos del Índice de Mercado:** Se ha añadido una celda de código para cargar los datos históricos del índice de mercado.
    *   **Análisis Estadístico Comparativo:** La celda de análisis estadístico ha sido modificada para calcular y mostrar los resultados de las pruebas estadísticas (AAR, CAAR, t-stat, p-value) para **ambos modelos**: la media simple y el modelo de mercado.
    *   **Visualización Comparativa:** La celda de visualización ha sido actualizada para comparar y visualizar los AAR y CAAR de ambos modelos, destacando las diferencias y la significación estadística.
    *   **Análisis Individual con Modelo de Mercado:** La sección de análisis de CAR para eventos individuales ha sido adaptada para utilizar el modelo de mercado en su cálculo y visualización.

**Valor Aportado al Proyecto:**

Este sprint ha elevado la calidad y la robustez del análisis de eventos al introducir un modelo de retorno normal más avanzado. Los beneficios clave incluyen:
*   **Mayor Precisión Analítica:** Los retornos anormales ahora reflejan de manera más precisa el impacto idiosincrásico de los eventos de gobernanza, al controlar por los movimientos generales del mercado.
*   **Análisis Más Confiable:** La comparación entre modelos proporciona una perspectiva más completa y ayuda a validar la solidez de los hallazgos.
*   **Fundamento para Futuras Mejoras:** Se ha sentado una base sólida para la exploración de modelos de retorno normal aún más complejos (ej. Fama-French), lo que permitirá un análisis financiero más profundo.
*   **Mejora en la Interpretación:** Las nuevas visualizaciones comparativas facilitan la comprensión de cómo diferentes supuestos sobre el retorno normal afectan los resultados del análisis de eventos.

**Estimación de Horas-Hombre Ahorradas (sin IA):**

Se estima que la realización de este sprint, incluyendo la investigación de modelos de retorno normal, la implementación de la regresión lineal, la integración en las funciones existentes, la actualización de los pipelines de datos y la creación de visualizaciones comparativas en el notebook, habría requerido aproximadamente **25-30 horas-hombre** si hubiera sido ejecutado por un equipo de desarrollo humano. La asistencia de la IA ha permitido una finalización mucho más rápida y eficiente.
