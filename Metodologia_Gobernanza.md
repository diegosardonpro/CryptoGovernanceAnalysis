# Metodología para la Medición del Impacto de la Gobernanza en Criptoactivos

## Introducción
Este documento describe la metodología propuesta para medir el impacto de eventos de gobernanza (políticas públicas, decisiones de DAOs, regulaciones, etc.) en los mercados de criptoactivos. La infraestructura de software que estamos construyendo sirve como la base para la recolección y análisis de datos necesarios para esta investigación.

## Fase 1: Recolección de Datos de Mercado (Sprint 1)

### 1.1. Objetivo
Establecer un pipeline robusto para la recolección de datos de precios de mercado de criptoactivos desde exchanges centralizados.

### 1.2. Componentes Implementados
*   **Entorno Virtual de Python:** Aislamiento de dependencias.
*   **Librería `ccxt`:** Interacción con APIs de exchanges.
*   **Módulo `src/connectors/exchange_connector.py`:** Función `get_price(exchange_id, symbol)`.

### 1.3. Relevancia para la Medición de Gobernanza
Primer paso crítico para el análisis de eventos, permitiendo la observación de cambios en el valor y volumen de activos.

## Fase 2: Recolección de Datos Históricos y Persistencia (Sprint 2)

### 2.1. Objetivo
Expandir las capacidades de recolección de datos para incluir series históricas de precios (OHLCV) y establecer un mecanismo de persistencia local.

### 2.2. Componentes Implementados
*   **Librería `pandas`:** Manipulación y análisis de datos tabulares.
*   **Función `get_ohlcv` en `src/connectors/exchange_connector.py`:** Obtención de datos históricos de velas.
*   **Módulo `src/utils/data_exporter.py`:** Función `export_to_csv(dataframe, path, filename)`.
*   **`main.py` actualizado:** Demostración de `get_ohlcv` y `export_to_csv`.

### 2.3. Relevancia para la Medición de Gobernanza
Permite el análisis de eventos retrospectivos, backtesting de hipótesis y construcción de modelos predictivos.

## Fase 3: Conector de Datos On-Chain y Exploración Inicial (Sprint 3)

### 3.1. Objetivo
Establecer la capacidad de interactuar directamente con la blockchain para obtener datos on-chain y proporcionar un entorno interactivo para la exploración inicial.

### 3.2. Componentes Implementados
*   **Librerías `web3` y `jupyter`:** Interacción con blockchain y entorno de análisis interactivo.
*   **Módulo `src/connectors/blockchain_connector.py`:** Función `get_eth_balance(address, rpc_url)`.
*   **Jupyter Notebook `notebooks/01_onchain_data_exploration.ipynb`:** Punto de partida para EDA on-chain y de mercado.
*   **`main.py` actualizado:** Demostración de `get_eth_balance`.

### 3.3. Relevancia para la Medición de Gobernanza
Acceso directo a eventos de gobernanza en la blockchain, correlación de datos multi-fuente y análisis exploratorio.

## Fase 4: Extracción de Eventos On-Chain y Primer Análisis de Gobernanza (Sprint 4)

### 4.1. Objetivo
Expandir el conector de blockchain para extraer eventos de contratos inteligentes y desarrollar la lógica para identificar y categorizar eventos de gobernanza.

### 4.2. Componentes Implementados
*   **Función `get_contract_events` en `src/connectors/blockchain_connector.py`:** Reimplementada para usar `w3.eth.get_logs` con paginación y filtrado por `topics`.
*   **Módulo `src/analysis/governance_analyzer.py`:** Función `categorize_governance_event(event_data)`.
*   **`main.py` actualizado:** Demostraciones funcionales de extracción y categorización de eventos.
*   **Jupyter Notebook `notebooks/01_onchain_data_exploration.ipynb` actualizado:** Demostración de extracción y categorización de eventos.

### 4.3. Logros y Relevancia para la Medición de Gobernanza
Establecimiento de conectividad RPC robusta, extracción funcional de eventos y lógica de categorización, sentando las bases para identificar y correlacionar eventos de gobernanza con datos de mercado.

## Fase 5: Refinamiento del Análisis de Gobernanza y Persistencia de Eventos (Sprint 5)

### 5.1. Objetivo
Mejorar la categorización de eventos de gobernanza, implementar un mecanismo para almacenar estos eventos de forma estructurada, y comenzar el análisis de eventos en el Jupyter Notebook.

### 5.2. Componentes Implementados
*   **`src/analysis/governance_analyzer.py` expandido:** Lógica para categorizar eventos `VoteCast` y `ProposalExecuted`.
*   **`src/utils/data_exporter.py` modificado:** Función `export_events_to_json(events_list, path, filename)`.
*   **`main.py` actualizado:** Orquestación de extracción, categorización y exportación de eventos a `data/processed/compound_governance_events.json`.
*   **`notebooks/01_onchain_data_exploration.ipynb` actualizado:** Carga de eventos de gobernanza desde JSON y análisis exploratorio inicial.

### 5.3. Logros y Relevancia para la Medición de Gobernanza
Consolidación de la capacidad para manejar eventos de gobernanza de principio a fin, con categorización detallada y persistencia de datos, proporcionando una base sólida para el análisis de eventos formal.

## Fase 6: Timestamps de Bloques y Análisis de Eventos Formal (Sprint 6)

### 6.1. Objetivo
Implementar una función para obtener los timestamps exactos de los bloques de los eventos, y comenzar a desarrollar un análisis de eventos formal en el Jupyter Notebook.

### 6.2. Componentes Implementados
*   **Función `get_block_timestamp` en `src/connectors/blockchain_connector.py`:** Obtención de timestamp UNIX exacto de cualquier bloque.
*   **`main.py` actualizado:** Añade timestamps a los datos del evento antes de exportarlos a JSON.
*   **`notebooks/01_onchain_data_exploration.ipynb` actualizado:** Carga de eventos con timestamps reales y visualización precisa.
*   **`src/analysis/event_analyzer.py` creado:** Esqueleto de `calculate_abnormal_returns(prices_df, event_timestamp, window_size)`.

### 6.3. Logros y Relevancia para la Medición de Gobernanza
Provisión de herramientas esenciales para un análisis de eventos riguroso, con precisión temporal y base para análisis cuantitativo.

## Fase 7: Análisis de Retornos Anormales y Visualización Interactiva (Sprint 7)

### 7.1. Objetivo
Refinar la función de cálculo de retornos anormales, integrarla en el Jupyter Notebook para analizar el impacto de eventos de gobernanza, y crear visualizaciones interactivas.

### 7.2. Componentes Implementados
*   **`src/analysis/event_analyzer.py` refinado:** `calculate_abnormal_returns` mejorada para ser más robusta.
*   **Librería `plotly` instalada:** Para visualizaciones interactivas.
*   **`notebooks/01_onchain_data_exploration.ipynb` actualizado:** Integración de `calculate_abnormal_returns` y uso de Plotly para gráficos interactivos.

### 7.3. Primeros Hallazgos y Relevancia para la Medición de Gobernanza
Capacidad de cuantificar el impacto de eventos de gobernanza, análisis visual dinámico y base para formular hipótesis concretas.

---

## Sprint 8: Automatización de Análisis de Múltiples Eventos y Pruebas Estadísticas

### Objetivo del Sprint
"Automatizar el cálculo y análisis de retornos anormales para múltiples eventos de gobernanza, e integrar pruebas estadísticas para determinar la significación de los hallazgos."

### Componentes Implementados
*   **`src/analysis/event_analyzer.py`:**
    *   `analyze_all_governance_events` refactorizada para retornar una estructura de datos enriquecida (lista de diccionarios con `car_data` completo por evento).
    *   Nueva función `perform_statistical_tests` para calcular AAR y CAAR, y realizar pruebas t para la significación estadística.
*   **`main.py`:**
    *   Rango de bloques para la extracción de eventos de gobernanza ampliado de 5,000 a 100,000 bloques, con parámetros configurables.
*   **`notebooks/01_onchain_data_exploration.ipynb`:**
    *   Carga y procesamiento de datos CAR consolidados.
    *   Nueva sección para presentación tabular de resultados de `perform_statistical_tests`.
    *   Nueva sección con gráficos interactivos de Plotly para AAR y CAAR, destacando la significación estadística.
    *   Actualización de la sección de análisis de CAR individual.

### Logros y Relevancia para la Medición de Gobernanza
Transformación de la capacidad de análisis a un estudio estadístico robusto y automatizado de múltiples eventos. Permite identificar patrones significativos con mayor confianza y eficiencia, con una base de datos más rica.

---

## Sprint 9: Refinamiento del Modelo de Retorno Normal

### Objetivo del Sprint
"Mejorar la precisión del cálculo de retornos anormales mediante la exploración e implementación de modelos de retorno normal más sofisticados, como el Modelo de Mercado o el Modelo Fama-French."

### Componentes Implementados
*   **`src/analysis/event_analyzer.py`:**
    *   `calculate_abnormal_returns` ahora acepta `normal_return_model` ('mean', 'market_model') y `market_returns_df`.
    *   Implementación de `market_model_regression` para estimar alpha y beta.
    *   `analyze_all_governance_events` actualizada para aceptar y propagar `normal_return_model` y `market_returns_df`.
*   **`main.py`:**
    *   Adquisición de datos históricos OHLCV para un proxy de índice de mercado (ETH/USDT).
    *   Configuración de la llamada a `analyze_all_governance_events` para usar `normal_return_model='market_model'` y pasar `market_prices_df`.
*   **`notebooks/01_onchain_data_exploration.ipynb`:**
    *   Carga de datos del índice de mercado.
    *   Análisis estadístico comparativo para modelos de media simple y de mercado.
    *   Visualización comparativa de AAR y CAAR de ambos modelos.
    *   Análisis de CAR individual adaptado para usar el modelo de mercado.

### Logros y Relevancia para la Medición de Gobernanza
Mejora significativa en la precisión del análisis de eventos al introducir el modelo de mercado, permitiendo un análisis comparativo y sentando las bases para futuros modelos más complejos.

---

## Sprint 10: Integración de Datos de Sentimiento

### Objetivo del Sprint
"Incorporar datos de sentimiento de fuentes externas (ej. redes sociales) para enriquecer el análisis del impacto de los eventos de gobernanza en los mercados de criptoactivos."

### Componentes Implementados
*   **`requirements.txt`:** Añadidas `tweepy` y `nltk`.
*   **`src/connectors/sentiment_connector.py`:** Nuevo conector con `get_tweets_sentiment` para extraer tweets y calcular sentimiento con NLTK VADER.
*   **`main.py`:**
    *   Importación de `sentiment_connector`.
    *   Lógica para extraer datos de sentimiento para rangos de fechas relevantes y guardarlos en `data/processed/compound_governance_sentiment.csv`.
*   **`src/analysis/event_analyzer.py`:**
    *   `analyze_all_governance_events` ahora acepta `sentiment_df`.
    *   Lógica para filtrar sentimiento relevante por evento y calcular métricas (promedio, desviación estándar, número de tweets), incluyéndolas en `event_result`.
*   **`notebooks/01_onchain_data_exploration.ipynb`:**
    *   Carga de datos de sentimiento.
    *   Celda de análisis estadístico modificada para integrar sentimiento.
    *   Nueva sección "6. Análisis de Sentimiento" para explorar métricas.
    *   Nueva sección "7. Visualización de Sentimiento y su Correlación con CAR" con gráficos Plotly.
    *   Actualización de la sección de análisis de CAR individual y "Próximos Pasos".

### Logros y Relevancia para la Medición de Gobernanza
Introducción de una nueva dimensión al análisis, permitiendo la correlación de reacciones del mercado con el sentimiento público. Facilita el análisis multidimensional, la identificación de causas y la detección temprana de tendencias.

---

## Fase 8: Inferencia Causal de Caso Individual (Método de Control Sintético - SCM)

### 8.1. Objetivo
Implementar el Método de Control Sintético (SCM) para crear un contrafactual robusto en estudios de caso de eventos de gobernanza individuales, permitiendo una medición de impacto más precisa y granular.

### 8.2. Componentes Implementados
Durante el Sprint 12, el Agente `Quant Analyst` ha implementado los siguientes componentes:

*   **Librería `pysyncon` instalada:** Herramienta principal para la implementación del SCM.
*   **Módulo `src/analysis/scm_analyzer.py`:** Nuevo módulo que encapsula la lógica del SCM.
    *   **Función `create_synthetic_control`:** Toma retornos del activo objetivo y donantes, y un período de pre-intervención para ajustar un control sintético y obtener las ponderaciones de los donantes.
    *   **Función `plot_scm_results`:** Genera gráficos interactivos de Plotly para visualizar la trayectoria de retornos acumulados del activo real vs. el sintético, y el "gap" (diferencia) post-evento.
*   **Jupyter Notebook `notebooks/03_SCM_Case_Study.ipynb`:** Nuevo notebook dedicado a la aplicación del SCM en un estudio de caso individual.
    *   Carga de datos del activo objetivo y donantes.
    *   Selección de un evento de gobernanza individual.
    *   Preparación de datos de retornos diarios.
    *   Ejecución de `create_synthetic_control` y análisis de ponderaciones.
    *   Visualización del impacto causal con `plot_scm_results`.
    *   Sección para conclusiones sobre el impacto causal estimado.

### 8.3. Logros y Relevancia para la Medición de Gobernanza
Este sprint representa un salto metodológico significativo hacia la inferencia causal. Los principales logros incluyen:

*   **Medición de Impacto Causal Precisa:** El SCM permite aislar el impacto causal de un evento individual específico, creando un "doble sintético" del activo que sirve como contrafactual.
*   **Análisis Granular:** A diferencia de los estudios de eventos agregados (CAAR), el SCM proporciona una comprensión detallada del efecto de un evento único.
*   **Visualización Intuitiva:** Los gráficos generados facilitan la comparación visual entre el activo real y su contrafactual sintético, haciendo evidente el "gap" atribuible al evento.
*   **Fundamento para Estudios de Caso:** Proporciona una herramienta poderosa para analizar eventos de gobernanza de alto perfil o de interés particular.

Con la implementación del SCM, hemos enriquecido nuestra capacidad analítica para abordar preguntas de impacto causal con mayor rigor.

---

## Hallazgos Clave

A lo largo de estos sprints, hemos desarrollado una infraestructura robusta para el análisis de eventos de gobernanza en el espacio cripto. Los hallazgos clave incluyen:

*   **Capacidad de Extracción Integral:** Hemos establecido pipelines para extraer datos de precios de mercado (OHLCV), eventos on-chain de contratos inteligentes y datos de sentimiento de redes sociales, cubriendo múltiples facetas del impacto de la gobernanza.
*   **Análisis de Eventos Cuantitativo:** La implementación de la metodología de estudio de eventos, incluyendo el cálculo de retornos anormales (CAR), AAR y CAAR, nos permite cuantificar el impacto de eventos específicos en los precios de los activos.
*   **Refinamiento del Modelo:** La capacidad de utilizar modelos de retorno normal más sofisticados, como el modelo de mercado, mejora la precisión de la estimación de los retornos anormales al controlar por los movimientos generales del mercado.
*   **Integración de Sentimiento:** La incorporación de datos de sentimiento proporciona una capa adicional de contexto, permitiendo explorar la relación entre la percepción pública y las reacciones del mercado a los eventos de gobernanza.
*   **Visualización Interactiva:** Las herramientas de visualización con Plotly facilitan la exploración de datos complejos y la comunicación efectiva de los hallazgos, tanto a nivel de eventos individuales como agregados.

## Conclusiones y Próximos Pasos

El proyecto ha logrado construir una plataforma integral para la medición del impacto de la gobernanza en criptoactivos. Hemos pasado de la recolección básica de datos a un análisis estadístico avanzado y multidimensional.

**Conclusiones:**
La infraestructura actual permite a los analistas:
1.  Identificar y categorizar eventos de gobernanza on-chain.
2.  Cuantificar el impacto de estos eventos en los precios de los activos utilizando modelos de retorno normal refinados.
3.  Evaluar la significación estadística de estos impactos.
4.  Explorar la influencia del sentimiento público en la reacción del mercado.

**Próximos Pasos:**
Para seguir enriqueciendo este análisis, se podrían considerar las siguientes líneas de investigación y desarrollo:

*   **Modelos de Retorno Normal Avanzados (Fama-French):** Explorar la implementación de modelos multifactoriales como Fama-French para un control aún más riguroso de los retornos normales.
*   **Análisis de Causalidad:** Investigar técnicas para establecer relaciones de causalidad más robustas entre eventos de gobernanza, sentimiento y movimientos de precios.
*   **Expansión de Fuentes de Sentimiento:** Integrar datos de sentimiento de otras plataformas (ej. Reddit, foros especializados) o utilizar modelos de sentimiento más avanzados (ej. FinBERT).
*   **Detección Automática de Eventos:** Desarrollar algoritmos para la detección automática de eventos de gobernanza relevantes a partir de flujos de datos on-chain o de noticias.
*   **Interfaz de Usuario (UI):** Considerar la creación de una interfaz de usuario para facilitar la configuración de análisis, la visualización de resultados y la generación de informes.
*   **Backtesting de Estrategias:** Utilizar los hallazgos para desarrollar y backtestear estrategias de trading basadas en eventos de gobernanza y sentimiento.