import pandas as pd
import numpy as np
from pysyncon import SyntheticControl
import datetime
import plotly.graph_objects as go
from plotly.subplots import make_subplots

def create_synthetic_control(
    target_returns: pd.DataFrame,
    donor_returns: pd.DataFrame,
    event_timestamp: pd.Timestamp,
    pre_event_start: pd.Timestamp,
    pre_event_end: pd.Timestamp
) -> tuple[SyntheticControl, pd.Series]:
    """
    Crea un control sintético para un activo objetivo utilizando un grupo de donantes.

    Args:
        target_returns (pd.DataFrame): DataFrame con los retornos del activo objetivo.
                                       Debe tener una columna 'timestamp' y 'returns'.
        donor_returns (pd.DataFrame): DataFrame con los retornos de los activos donantes.
                                      Debe tener una columna 'timestamp' y columnas para cada donante.
        event_timestamp (pd.Timestamp): El timestamp del evento (punto de intervención).
        pre_event_start (pd.Timestamp): Fecha de inicio del período de pre-intervención.
        pre_event_end (pd.Timestamp): Fecha de fin del período de pre-intervención.

    Returns:
        tuple[SyntheticControl, pd.Series]: Una tupla que contiene el objeto SyntheticControl ajustado
                                            y una Serie de Pandas con las ponderaciones de los donantes.
    """
    # Asegurarse de que los DataFrames estén ordenados por tiempo y con timestamp como índice
    target_returns = target_returns.set_index('timestamp').sort_index()
    donor_returns = donor_returns.set_index('timestamp').sort_index()

    # Asegurarse de que los índices sean de tipo datetime
    target_returns.index = pd.to_datetime(target_returns.index)
    donor_returns.index = pd.to_datetime(donor_returns.index)

    # Filtrar datos para el período de pre-intervención
    target_pre_event = target_returns.loc[pre_event_start:pre_event_end]
    donor_pre_event = donor_returns.loc[pre_event_start:pre_event_end]

    # Asegurarse de que los donantes y el objetivo estén alineados
    common_index = target_pre_event.index.intersection(donor_pre_event.index)
    target_pre_event = target_pre_event.loc[common_index]
    donor_pre_event = donor_pre_event.loc[common_index]

    if target_pre_event.empty or donor_pre_event.empty:
        raise ValueError("No hay suficientes datos en el período de pre-intervención para el objetivo o los donantes.")

    # Inicializar y ajustar el modelo de control sintético
    # pysyncon espera que el target sea una Serie y los donantes un DataFrame
    # Asegurarse de que target_returns tenga una sola columna de retornos
    if isinstance(target_pre_event, pd.DataFrame) and target_pre_event.shape[1] > 1:
        raise ValueError("target_returns debe ser un DataFrame con una sola columna de retornos del activo objetivo.")
    
    # Convertir a Serie si es un DataFrame de una columna
    if isinstance(target_pre_event, pd.DataFrame):
        target_pre_event_series = target_pre_event.iloc[:, 0]
    else:
        target_pre_event_series = target_pre_event

    # Asegurarse de que los nombres de las columnas de los donantes sean strings
    donor_pre_event.columns = donor_pre_event.columns.astype(str)

    scm = SyntheticControl()
    scm.fit(
        X=donor_pre_event,
        y=target_pre_event_series
    )

    # Obtener las ponderaciones de los donantes
    weights = scm.weights_

    return scm, weights

def plot_scm_results(
    target_cumulative_returns: pd.Series,
    synthetic_cumulative_returns: pd.Series,
    event_timestamp: pd.Timestamp,
    title: str = "Análisis de Control Sintético"
):
    """
    Genera un gráfico de Plotly para visualizar los resultados del Control Sintético.

    Args:
        target_cumulative_returns (pd.Series): Serie de retornos acumulados del activo objetivo.
        synthetic_cumulative_returns (pd.Series): Serie de retornos acumulados del control sintético.
        event_timestamp (pd.Timestamp): El timestamp del evento (punto de intervención).
        title (str): Título del gráfico.
    """
    # Asegurarse de que los índices sean de tipo datetime
    target_cumulative_returns.index = pd.to_datetime(target_cumulative_returns.index)
    synthetic_cumulative_returns.index = pd.to_datetime(synthetic_cumulative_returns.index)

    # Alinear las series
    common_index = target_cumulative_returns.index.intersection(synthetic_cumulative_returns.index)
    target_cumulative_returns = target_cumulative_returns.loc[common_index]
    synthetic_cumulative_returns = synthetic_cumulative_returns.loc[common_index]

    # Calcular el gap
    gap = target_cumulative_returns - synthetic_cumulative_returns

    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.1,
                        subplot_titles=('Trayectoria de Retornos Acumulados', 'Gap (Real - Sintético)'))

    # Gráfico 1: Trayectoria de Retornos Acumulados
    fig.add_trace(go.Scatter(x=target_cumulative_returns.index, y=target_cumulative_returns,
                             mode='lines', name='Activo Real', line=dict(color='blue')), row=1, col=1)
    fig.add_trace(go.Scatter(x=synthetic_cumulative_returns.index, y=synthetic_cumulative_returns,
                             mode='lines', name='Activo Sintético', line=dict(color='red', dash='dash')), row=1, col=1)
    fig.add_vline(x=event_timestamp, line_width=1, line_dash="dash", line_color="gray",
                  annotation_text="Evento", annotation_position="top right", row=1, col=1)

    # Gráfico 2: Gap (Real - Sintético)
    fig.add_trace(go.Scatter(x=gap.index, y=gap,
                             mode='lines', name='Gap', line=dict(color='green')), row=2, col=1)
    fig.add_hline(y=0, line_width=1, line_dash="dot", line_color="gray", row=2, col=1)
    fig.add_vline(x=event_timestamp, line_width=1, line_dash="dash", line_color="gray", row=2, col=1)

    fig.update_layout(title_text=title, xaxis_rangeslider_visible=False, height=700)
    fig.update_xaxes(title_text='Fecha', row=2, col=1)
    fig.update_yaxes(title_text='Retornos Acumulados', row=1, col=1)
    fig.update_yaxes(title_text='Diferencia (Gap)', row=2, col=1)
    fig.show()

if __name__ == '__main__':
    print("Ejemplo conceptual de create_synthetic_control y plot_scm_results:")

    # Datos simulados
    dates = pd.to_datetime(pd.date_range(start='2022-01-01', periods=300, freq='D'))
    
    # Activo objetivo (ej. COMP)
    target_data = np.random.rand(300).cumsum() + 100
    target_returns_df = pd.DataFrame({'timestamp': dates, 'returns': pd.Series(target_data).pct_change().fillna(0)})