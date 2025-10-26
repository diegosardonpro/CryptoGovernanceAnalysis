import ccxt

def get_price(exchange_id: str, symbol: str):
    """
    Obtiene el último precio de un símbolo de trading de un exchange específico.

    Args:
        exchange_id (str): El ID del exchange (ej. 'binance', 'kraken').
        symbol (str): El símbolo del par de trading (ej. 'BTC/USDT').

    Returns:
        float: El último precio del símbolo, o None si ocurre un error.
    """
    try:
        exchange_class = getattr(ccxt, exchange_id)
        exchange = exchange_class({'enableRateLimit': True})
        ticker = exchange.fetch_ticker(symbol)
        return ticker['last']
    except ccxt.NetworkError as e:
        print(f"[ERROR] Error de red al conectar con {exchange_id}: {e}")
        return None
    except ccxt.ExchangeError as e:
        print(f"[ERROR] Error del exchange {exchange_id}: {e}")
        return None
    except Exception as e:
        print(f"[ERROR] Ocurrió un error inesperado: {e}")
        return None

if __name__ == '__main__':
    # Ejemplo de uso:
    exchange = 'binance'
    symbol = 'BTC/USDT'
    price = get_price(exchange, symbol)

    if price is not None:
        print(f"El último precio de {symbol} en {exchange} es: {price}")
    else:
        print(f"No se pudo obtener el precio de {symbol} en {exchange}.")


def get_ohlcv(exchange_id: str, symbol: str, timeframe: str, since: int = None, limit: int = None):
    """
    Obtiene datos históricos OHLCV (Open, High, Low, Close, Volume) de un símbolo de trading.

    Args:
        exchange_id (str): El ID del exchange (ej. 'binance', 'kraken').
        symbol (str): El símbolo del par de trading (ej. 'BTC/USDT').
        timeframe (str): El marco de tiempo de las velas (ej. '1m', '5m', '1h', '1d').
        since (int, optional): Marca de tiempo UNIX en milisegundos para empezar a buscar.
        limit (int, optional): Número máximo de velas a obtener.

    Returns:
        list: Una lista de listas con los datos OHLCV, o None si ocurre un error.
              Cada sublista contiene [timestamp, open, high, low, close, volume].
    """
    try:
        exchange_class = getattr(ccxt, exchange_id)
        exchange = exchange_class({'enableRateLimit': True})
        ohlcv = exchange.fetch_ohlcv(symbol, timeframe, since, limit)
        return ohlcv
    except ccxt.NetworkError as e:
        print(f"[ERROR] Error de red al obtener OHLCV de {exchange_id}: {e}")
        return None
    except ccxt.ExchangeError as e:
        print(f"[ERROR] Error del exchange {exchange_id} al obtener OHLCV: {e}")
        return None
    except Exception as e:
        print(f"[ERROR] Ocurrió un error inesperado al obtener OHLCV: {e}")
        return None
