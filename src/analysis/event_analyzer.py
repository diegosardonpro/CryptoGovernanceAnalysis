import pandas as pd
import numpy as np
from scipy import stats

def calculate_abnormal_returns(prices_df: pd.DataFrame, event_timestamp: pd.Timestamp, event_window_size: int = 10, estimation_window_size: int = 60, normal_return_model: str = 'mean', market_returns_df: pd.DataFrame = None) -> pd.DataFrame:
    """
    Calcula retornos anormales alrededor de un evento dado.

    Args:
        prices_df (pd.DataFrame): DataFrame con precios históricos, debe contener columnas 'timestamp' y 'close'.
                                  Se espera que 'timestamp' sea el índice o una columna de datetime.
        event_timestamp (pd.Timestamp): El timestamp exacto del evento.
        event_window_size (int): El tamaño de la ventana del evento (ej. 10 días antes y 10 días después).
        estimation_window_size (int): El tamaño de la ventana de estimación para el retorno normal.
        normal_return_model (str): El modelo a usar para calcular el retorno normal ('mean' o 'market_model').
        market_returns_df (pd.DataFrame, opcional): DataFrame con retornos del índice de mercado, necesario para 'market_model'.

    Returns:
        pd.DataFrame: Un DataFrame con los retornos normales, anormales y acumulados para la ventana del evento.
                      Retorna un DataFrame vacío si no hay suficientes datos o si ocurre un error.
    """
    try:
        # Asegurarse de que el DataFrame esté ordenado por tiempo y con timestamp como índice
        prices_df = prices_df.set_index('timestamp').sort_index()
        
        # Asegurarse de que el índice sea de tipo datetime
        prices_df.index = pd.to_datetime(prices_df.index)

        # Calcular retornos diarios
        prices_df['returns'] = prices_df['close'].pct_change()

        # Definir la ventana del evento
        event_start = event_timestamp - pd.Timedelta(days=event_window_size)
        event_end = event_timestamp + pd.Timedelta(days=event_window_size)
        
        # Definir la ventana de estimación (antes de la ventana del evento)
        estimation_start = event_start - pd.Timedelta(days=estimation_window_size)
        estimation_end = event_start - pd.Timedelta(days=1) # Un día antes del inicio de la ventana del evento

        # Filtrar datos para la ventana de estimación
        estimation_window_data = prices_df.loc[estimation_start:estimation_end]
        if estimation_window_data.empty or len(estimation_window_data) < estimation_window_size / 2: # Mínimo de datos
            # print(f"[ADVERTENCIA] No hay suficientes datos para la ventana de estimación para el evento en {event_timestamp}.")
            return pd.DataFrame()

        # Estimar el retorno 'normal' según el modelo especificado
        if normal_return_model == 'mean':
            normal_return = estimation_window_data['returns'].mean()
        elif normal_return_model == 'market_model':
            if market_returns_df is None:
                raise ValueError("market_returns_df must be provided for 'market_model' normal return calculation.")
            
            # Asegurarse de que market_returns_df tenga el mismo índice que prices_df para alineación
            market_returns_df = market_returns_df.set_index('timestamp').sort_index()
            market_returns_df.index = pd.to_datetime(market_returns_df.index)
            market_returns_df['market_returns'] = market_returns_df['close'].pct_change()

            # Filtrar retornos del mercado para la ventana de estimación
            market_estimation_window_data = market_returns_df.loc[estimation_start:estimation_end]
            
            # Realizar la regresión del modelo de mercado
            alpha, beta = market_model_regression(estimation_window_data['returns'], market_estimation_window_data['market_returns'])

            if pd.isna(alpha) or pd.isna(beta):
                # Fallback if regression fails (e.g., not enough data)
                normal_return = estimation_window_data['returns'].mean()
                print(f"[ADVERTENCIA] Regresión del modelo de mercado falló para el evento en {event_timestamp}. Usando media simple como retorno normal.")
            else:
                # Calcular el retorno normal esperado para la ventana del evento usando alpha y beta
                # Necesitamos los retornos del mercado para la ventana del evento
                market_event_window_data = market_returns_df.loc[event_start:event_end]
                # Asegurarse de que los índices estén alineados para el cálculo
                aligned_market_returns = market_event_window_data['market_returns'].reindex(event_window_data.index)
                normal_return = alpha + beta * aligned_market_returns
                # Si hay NaNs en normal_return (ej. por falta de datos de mercado), rellenar con la media
                normal_return = normal_return.fillna(estimation_window_data['returns'].mean())
        else:
            raise ValueError(f"Modelo de retorno normal '{normal_return_model}' no soportado.")

        if pd.isna(normal_return):
            # print(f"[ADVERTENCIA] No se pudo estimar el retorno normal para el evento en {event_timestamp}.")
            return pd.DataFrame()

        # Filtrar datos para la ventana del evento
        event_window_data = prices_df.loc[event_start:event_end].copy()
        if event_window_data.empty:
            # print(f"[ADVERTENCIA] No hay datos en la ventana del evento para {event_timestamp}.")
            return pd.DataFrame()

        # Calcular retornos anormales
        event_window_data['normal_returns'] = normal_return
        event_window_data['abnormal_returns'] = event_window_data['returns'] - event_window_data['normal_returns']
        event_window_data['cumulative_abnormal_returns'] = (1 + event_window_data['abnormal_returns']).cumprod() - 1

        return event_window_data

    except Exception as e:
        print(f"[ERROR] Ocurrió un error al calcular retornos anormales para el evento en {event_timestamp}: {e}")
        return pd.DataFrame()

def market_model_regression(asset_returns: pd.Series, market_returns: pd.Series) -> tuple[float, float]:
    """
    Realiza una regresión lineal simple para el modelo de mercado:
    Asset_Return = Alpha + Beta * Market_Return + Epsilon

    Args:
        asset_returns (pd.Series): Serie de retornos del activo.
        market_returns (pd.Series): Serie de retornos del índice de mercado.

    Returns:
        tuple[float, float]: Una tupla que contiene (alpha, beta) de la regresión.
    """
    # Asegurarse de que las series estén alineadas por índice y no tengan NaNs
    aligned_returns = pd.DataFrame({'asset': asset_returns, 'market': market_returns}).dropna()

    if len(aligned_returns) < 2: # Necesitamos al menos 2 puntos para la regresión
        return np.nan, np.nan

    # Realizar la regresión lineal
    slope, intercept, r_value, p_value, std_err = stats.linregress(aligned_returns['market'], aligned_returns['asset'])

    alpha = intercept
    beta = slope
    return alpha, beta

def analyze_all_governance_events(prices_df: pd.DataFrame, gov_events_df: pd.DataFrame, event_window_size: int = 10, estimation_window_size: int = 60, normal_return_model: str = 'mean', market_returns_df: pd.DataFrame = None, sentiment_df: pd.DataFrame = None) -> list[dict]:
    """
    Calcula retornos anormales para una colección de eventos de gobernanza y retorna los DataFrames completos de CAR.

    Args:
        prices_df (pd.DataFrame): DataFrame con precios históricos, debe contener columnas 'timestamp' y 'close'.
        gov_events_df (pd.DataFrame): DataFrame con eventos de gobernanza, debe contener la columna 'timestamp_utc'.
        event_window_size (int): El tamaño de la ventana del evento (ej. 10 días antes y 10 días después).
        estimation_window_size (int): El tamaño de la ventana de estimación para el retorno normal.
        normal_return_model (str): El modelo a usar para calcular el retorno normal ('mean' o 'market_model').
        market_returns_df (pd.DataFrame, opcional): DataFrame con retornos del índice de mercado, necesario para 'market_model'.
        sentiment_df (pd.DataFrame, opcional): DataFrame con datos de sentimiento, debe contener 'timestamp' y 'compound_sentiment'.

    Returns:
        list[dict]: Una lista de diccionarios, donde cada diccionario contiene metadatos del evento,
                    el DataFrame completo de CAR para ese evento y métricas de sentimiento.
    """
    results = []
    for idx, event in gov_events_df.iterrows():
        event_timestamp = event['timestamp_utc']
        car_df = calculate_abnormal_returns(prices_df, event_timestamp, event_window_size, estimation_window_size, normal_return_model, market_returns_df)
        
        if not car_df.empty:
            # Añadir una columna 'days_from_event' para alinear los eventos
            event_day_index = car_df.index.get_loc(event_timestamp, method='nearest')
            car_df['days_from_event'] = car_df.index.to_series().apply(lambda x: (x - event_timestamp).days)

            # Integrar datos de sentimiento si se proporcionan
            sentiment_metrics = {}
            if sentiment_df is not None and not sentiment_df.empty:
                sentiment_window_start = event_timestamp - pd.Timedelta(days=event_window_size)
                sentiment_window_end = event_timestamp + pd.Timedelta(days=event_window_size)
                
                # Asegurarse de que el timestamp del sentimiento sea datetime
                sentiment_df['timestamp'] = pd.to_datetime(sentiment_df['timestamp'])
                
                relevant_sentiment = sentiment_df[(sentiment_df['timestamp'] >= sentiment_window_start) & 
                                                  (sentiment_df['timestamp'] <= sentiment_window_end)]
                
                if not relevant_sentiment.empty:
                    sentiment_metrics['avg_compound_sentiment'] = relevant_sentiment['compound_sentiment'].mean()
                    sentiment_metrics['std_compound_sentiment'] = relevant_sentiment['compound_sentiment'].std()
                    sentiment_metrics['num_tweets_in_window'] = len(relevant_sentiment)
                else:
                    sentiment_metrics['avg_compound_sentiment'] = np.nan
                    sentiment_metrics['std_compound_sentiment'] = np.nan
                    sentiment_metrics['num_tweets_in_window'] = 0

            event_result = {
                "event_category": event['category'],
                "event_timestamp": event_timestamp,
                "event_description": event['description'],
                "car_data": car_df.reset_index().to_dict(orient='records'), # Store the full CAR DataFrame as a list of dicts
                "sentiment_metrics": sentiment_metrics # Añadir métricas de sentimiento
            }
            results.append(event_result)
    return results

def perform_statistical_tests(all_events_car_data: list[dict], event_window_size: int = 10) -> pd.DataFrame:
    """
    Realiza pruebas estadísticas sobre los retornos anormales promedio (AAR) y acumulados (CAAR)
    para una colección de eventos.

    Args:
        all_events_car_data (list[dict]): Lista de diccionarios, donde cada diccionario contiene
                                          metadatos del evento y su 'car_data' (DataFrame de CAR).
        event_window_size (int): El tamaño de la ventana del evento (ej. 10 días antes y 10 días después).

    Returns:
        pd.DataFrame: Un DataFrame con AAR, CAAR, t-estadísticos y p-valores para cada día
                      relativo al evento.
    """
    if not all_events_car_data:
        return pd.DataFrame()

    # Crear un DataFrame para almacenar los retornos anormales de todos los eventos, alineados por días desde el evento
    aligned_abnormal_returns = pd.DataFrame()

    for event_data in all_events_car_data:
        car_df = pd.DataFrame(event_data['car_data'])
        car_df['timestamp'] = pd.to_datetime(car_df['timestamp'])
        car_df = car_df.set_index('timestamp')

        # Asegurarse de que 'days_from_event' esté presente y sea único para cada día
        if 'days_from_event' not in car_df.columns:
            event_timestamp = event_data['event_timestamp']
            car_df['days_from_event'] = car_df.index.to_series().apply(lambda x: (x - event_timestamp).days)
        
        # Filtrar para la ventana de interés (ej. -event_window_size a +event_window_size)
        # Asegurarse de que el día 0 esté incluido si es posible
        event_window_days = range(-event_window_size, event_window_size + 1)
        filtered_car_df = car_df[car_df['days_from_event'].isin(event_window_days)]

        # Pivotear para tener 'days_from_event' como índice y 'abnormal_returns' como columna
        event_abnormal_returns = filtered_car_df.set_index('days_from_event')['abnormal_returns']
        
        # Renombrar la serie para evitar colisiones al concatenar
        event_abnormal_returns.name = f"event_{event_data['event_timestamp']}"
        
        aligned_abnormal_returns = pd.concat([aligned_abnormal_returns, event_abnormal_returns], axis=1)

    # Calcular AAR (Average Abnormal Returns)
    aar = aligned_abnormal_returns.mean(axis=1).rename('AAR')

    # Calcular CAAR (Cumulative Average Abnormal Returns)
    caar = (1 + aar).cumprod() - 1
    caar.rename('CAAR', inplace=True)

    # Realizar pruebas t para cada día
    t_stats = []
    p_values = []
    for day in aar.index:
        daily_abnormal_returns = aligned_abnormal_returns.loc[day].dropna()
        if len(daily_abnormal_returns) > 1: # Necesitamos al menos 2 observaciones para t-test
            t_statistic, p_value = stats.ttest_1samp(daily_abnormal_returns, 0)
            t_stats.append(t_statistic)
            p_values.append(p_value)
        else:
            t_stats.append(np.nan)
            p_values.append(np.nan)

    results_df = pd.DataFrame({
        'AAR': aar,
        'CAAR': caar,
        't_statistic': t_stats,
        'p_value': p_values
    })
    results_df.index.name = 'days_from_event'
    results_df = results_df.sort_index() # Asegurarse de que los días estén ordenados

    return results_df

if __name__ == '__main__':
    print("Ejemplo conceptual de cálculo de retornos anormales (robusto):")

    # Datos de precios simulados
    dates = pd.to_datetime(pd.date_range(start='2023-01-01', periods=200, freq='D'))
    prices = np.random.rand(200) * 100 + 100 # Precios base alrededor de 100-200
    # Simular un evento que causa un pequeño salto en el precio
    prices[100:105] = prices[100:105] * 1.02 # 2% de salto

    simulated_prices_df = pd.DataFrame({'timestamp': dates, 'close': prices})

    # Simular un evento en una fecha específica
    event_date = pd.to_datetime('2023-04-11') # Aproximadamente el día 100

    # Calcular retornos anormales para un solo evento
    results_df_single = calculate_abnormal_returns(simulated_prices_df, event_date, event_window_size=10, estimation_window_size=60)

    if not results_df_single.empty:
        print("\nResultados del Análisis de Retornos Anormales (DataFrame - Evento Único):\n")
        print(results_df_single[['close', 'returns', 'normal_returns', 'abnormal_returns', 'cumulative_abnormal_returns']].head())
        print("...")
        print(results_df_single[['close', 'returns', 'normal_returns', 'abnormal_returns', 'cumulative_abnormal_returns']].tail())
        print(f"\nCAR al final de la ventana: {results_df_single['cumulative_abnormal_returns'].iloc[-1]:.4f}")

    else:
        print("No se pudieron calcular los retornos anormales para el evento único.")

    # Simular múltiples eventos de gobernanza
    gov_event_data = [
        {"category": "ProposalCreated", "timestamp_utc": pd.to_datetime('2023-03-15'), "description": "Propuesta A"},
        {"category": "VoteCast", "timestamp_utc": pd.to_datetime('2023-04-11'), "description": "Voto para Propuesta B"},
        {"category": "ProposalExecuted", "timestamp_utc": pd.to_datetime('2023-05-01'), "description": "Ejecución Propuesta C"},
        {"category": "ProposalCreated", "timestamp_utc": pd.to_datetime('2023-04-20'), "description": "Propuesta D"},
        {"category": "VoteCast", "timestamp_utc": pd.to_datetime('2023-05-10'), "description": "Voto para Propuesta E"},
    ]
    simulated_gov_events_df = pd.DataFrame(gov_event_data)

    # Calcular retornos anormales para todos los eventos (ahora retorna la lista de dicts con car_data)
    all_car_results_list = analyze_all_governance_events(simulated_prices_df, simulated_gov_events_df, event_window_size=10, estimation_window_size=60)

    if all_car_results_list:
        print("\nResultados de CAR para Múltiples Eventos (Lista de Diccionarios - Primer Evento):\n")
        # print(all_car_results_list[0]) # Descomentar para ver la estructura completa
        print(f"Número de eventos con CAR calculados: {len(all_car_results_list)}")

        # Realizar pruebas estadísticas
        statistical_results_df = perform_statistical_tests(all_car_results_list, event_window_size=10)

        if not statistical_results_df.empty:
            print("\nResultados de las Pruebas Estadísticas (AAR, CAAR, t-stat, p-value):\n")
            print(statistical_results_df)
        else:
            print("No se pudieron realizar pruebas estadísticas.")
    else:
        print("No se pudieron calcular los retornos anormales para múltiples eventos.")
