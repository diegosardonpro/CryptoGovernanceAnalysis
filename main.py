from src.connectors.exchange_connector import get_price, get_ohlcv
from src.connectors.blockchain_connector import get_eth_balance, get_contract_events, get_block_timestamp
from src.utils.data_exporter import export_to_csv, export_events_to_json
from src.analysis.governance_analyzer import categorize_governance_event
from src.connectors.sentiment_connector import get_tweets_sentiment
import pandas as pd
import os
from web3 import Web3 # Necesario para Web3.to_checksum_address
from dotenv import load_dotenv
import datetime

if __name__ == '__main__':
    load_dotenv() # Cargar variables de entorno
    rpc_url = os.getenv("ETH_RPC_URL")

    if not rpc_url:
        print("\n[ERROR] La variable de entorno ETH_RPC_URL no está configurada.")
        print("Por favor, crea un archivo .env en la raíz del proyecto con: ETH_RPC_URL=\"TU_URL_RPC\"")
        print("No se pueden ejecutar las funciones de blockchain sin una URL RPC válida.")
        # Salir o continuar con funcionalidad limitada
        # Para esta demostración, continuaremos pero las llamadas a blockchain fallarán.
    else:
        print(f"[INFO] URL RPC cargada exitosamente desde .env: {rpc_url[:30]}...")

    print("\nIniciando prueba de conectores y exportación de datos...")

    # --- Prueba de get_price (del Sprint 1) ---
    exchange_id = 'binance'
    symbol = 'BTC/USDT'
    current_price = get_price(exchange_id, symbol)
    if current_price is not None:
        print(f"[ÉXITO] El último precio de {symbol} en {exchange_id} es: {current_price}")
    else:
        print(f"[FALLO] No se pudo obtener el precio actual de {symbol} en {exchange_id}.")

    # --- Obtención y exportación de datos históricos OHLCV (del Sprint 2) ---
    print("\nObteniendo datos históricos OHLCV...")
    timeframe = '1d'
    limit = 100
    ohlcv_data = get_ohlcv(exchange_id, symbol, timeframe, limit=limit)

    if ohlcv_data:
        df = pd.DataFrame(ohlcv_data, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        print(f"[ÉXITO] Se obtuvieron {len(df)} velas históricas de {symbol} en {exchange_id} ({timeframe}).")

        output_path = os.path.join('data', 'raw')
        os.makedirs(output_path, exist_ok=True)
        filename = f"{symbol.replace('/', '')}_ohlcv_{timeframe}.csv"
        export_to_csv(df, output_path, filename, index=False)

    else:
        print(f"[FALLO] No se pudieron obtener datos históricos OHLCV de {symbol} en {exchange_id}.")

    # --- Prueba de get_eth_balance (del Sprint 3) ---
    print("\nIniciando prueba del conector de Blockchain (balance de ETH)...")
    if rpc_url:
        # Usamos la dirección cero para una prueba de conectividad más fiable
        example_address = "0x0000000000000000000000000000000000000000" 
        checksum_address = Web3.to_checksum_address(example_address) # Convertir a checksum
        eth_balance = get_eth_balance(checksum_address, rpc_url)

        if eth_balance is not None:
            print(f"[ÉXITO] El balance de ETH de {checksum_address} es: {eth_balance} ETH")
        else:
            print(f"[FALLO] No se pudo obtener el balance de ETH para {checksum_address}. Revisa la dirección o el estado del nodo.")
    else:
        print("[OMITIDO] No se puede probar el balance de ETH sin URL RPC.")

    # --- Obtención de datos del índice de mercado (para T-35) ---
    print("\nObteniendo datos históricos OHLCV para el índice de mercado (ETH/USDT como proxy)...")
    market_symbol = 'ETH/USDT'
    market_ohlcv_data = get_ohlcv(exchange_id, market_symbol, timeframe, limit=500) # Más datos para estimación

    market_prices_df = pd.DataFrame()
    if market_ohlcv_data:
        market_prices_df = pd.DataFrame(market_ohlcv_data, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        market_prices_df['timestamp'] = pd.to_datetime(market_prices_df['timestamp'], unit='ms')
        print(f"[ÉXITO] Se obtuvieron {len(market_prices_df)} velas históricas de {market_symbol}.")
    else:
        print(f"[FALLO] No se pudieron obtener datos históricos OHLCV de {market_symbol}. El modelo de mercado no podrá ser utilizado.")

    # --- Prueba de extracción y categorización de eventos de gobernanza (del Sprint 4) ---
    print("\nIniciando extracción y categorización de eventos de gobernanza...")
    if rpc_url:
        governance_contract_address = "0xc0Da018011000000000000000000000000000000" # Compound Governor Alpha
        checksum_governance_contract_address = Web3.to_checksum_address(governance_contract_address)

        # Definir ABIs para los eventos de gobernanza de Compound Governor Alpha
        proposal_created_event_abi = {
            "anonymous": False,
            "inputs": [
                {"indexed": False, "internalType": "uint256", "name": "id", "type": "uint256"},
                {"indexed": False, "internalType": "address", "name": "proposer", "type": "address"},
                {"indexed": False, "internalType": "address[]", "name": "targets", "type": "address[]"},
                {"indexed": False, "internalType": "uint256[]", "name": "values", "type": "uint256[]"},
                {"indexed": False, "internalType": "string[]", "name": "signatures", "type": "string[]"},
                {"indexed": False, "internalType": "bytes[]", "name": "calldatas", "type": "bytes[]"},
                {"indexed": False, "internalType": "uint256", "name": "startBlock", "type": "uint256"},
                {"indexed": False, "internalType": "uint256", "name": "endBlock", "type": "uint256"},
                {"indexed": False, "internalType": "string", "name": "description", "type": "string"},
            ],
            "name": "ProposalCreated",
            "type": "event"
        }

        vote_cast_event_abi = {
            "anonymous": False,
            "inputs": [
                {"indexed": True, "internalType": "address", "name": "voter", "type": "address"},
                {"indexed": False, "internalType": "uint256", "name": "proposalId", "type": "uint256"},
                {"indexed": False, "internalType": "bool", "name": "support", "type": "bool"},
                {"indexed": False, "internalType": "uint256", "name": "votes", "type": "uint256"},
            ],
            "name": "VoteCast",
            "type": "event"
        }

        proposal_executed_event_abi = {
            "anonymous": False,
            "inputs": [
                {"indexed": False, "internalType": "uint256", "name": "id", "type": "uint256"}
            ],
            "name": "ProposalExecuted",
            "type": "event"
        }

        # Rango de bloques donde se sabe que ocurrieron eventos de gobernanza de Compound
        # Ampliado para T-31: Extraer una colección más amplia de eventos
        start_block_gov = 11500000  # Bloque de inicio original
        end_block_gov = start_block_gov + 100000 # Ampliar el rango a 100,000 bloques

        all_categorized_events = []

        print(f"Buscando eventos 'ProposalCreated' en {checksum_governance_contract_address} entre bloques {start_block_gov} y {end_block_gov}...")
        created_events = get_contract_events(
            governance_contract_address,
            proposal_created_event_abi,
            start_block_gov,
            end_block_gov,
            rpc_url,
            chunk_size=1000 # Chunk de 1000 bloques
        )
        for event in created_events:
            categorized = categorize_governance_event(event)
            if categorized: all_categorized_events.append(categorized)

        print(f"Buscando eventos 'VoteCast' en {checksum_governance_contract_address} entre bloques {start_block_gov} y {end_block_gov}...")
        vote_events = get_contract_events(
            governance_contract_address,
            vote_cast_event_abi,
            start_block_gov,
            end_block_gov,
            rpc_url,
            chunk_size=1000 # Chunk de 1000 bloques
        )
        for event in vote_events:
            categorized = categorize_governance_event(event)
            if categorized: all_categorized_events.append(categorized)

        print(f"Buscando eventos 'ProposalExecuted' en {checksum_governance_contract_address} entre bloques {start_block_gov} y {end_block_gov}...")
        executed_events = get_contract_events(
            governance_contract_address,
            proposal_executed_event_abi,
            start_block_gov,
            end_block_gov,
            rpc_url,
            chunk_size=1000 # Chunk de 1000 bloques
        )
        for event in executed_events:
            categorized = categorize_governance_event(event)
            if categorized: all_categorized_events.append(categorized)

        # --- Obtener timestamps para cada evento ---
        print("\nObteniendo timestamps para los eventos de gobernanza...")
        events_with_timestamps = []
        for event_data in all_categorized_events:
            block_number = event_data['blockNumber']
            timestamp = get_block_timestamp(block_number, rpc_url)
            if timestamp:
                event_data['timestamp_unix'] = timestamp
                event_data['timestamp_utc'] = datetime.datetime.fromtimestamp(timestamp, tz=datetime.timezone.utc).isoformat()
            else:
                event_data['timestamp_unix'] = None
                event_data['timestamp_utc'] = None
            events_with_timestamps.append(event_data)

        if events_with_timestamps:
            print(f"[ÉXITO] Se encontraron y categorizaron {len(events_with_timestamps)} eventos de gobernanza con timestamps.")
            # Calcular retornos anormales para todos los eventos
            all_car_results_list = analyze_all_governance_events(
                df,
                pd.DataFrame(events_with_timestamps),
                event_window_size=10,
                estimation_window_size=60,
                normal_return_model='market_model',
                market_returns_df=market_prices_df
            )

            if all_car_results_list:
                print(f"[ÉXITO] Se calcularon CARs para {len(all_car_results_list)} eventos usando el modelo de mercado.")
                # Exportar a JSON (opcional, si se quiere guardar los resultados CAR completos)
                # export_events_to_json(all_car_results_list, output_path_processed, 'compound_governance_events_with_cars.json')
            else:
                print("[FALLO] No se pudieron calcular los retornos anormales para múltiples eventos.")
        else:
            print(f"[FALLO] No se encontraron eventos de gobernanza o hubo un error en la extracción/categorización.")

        # --- Extracción de datos de sentimiento (para T-39) ---
        print("\nIniciando extracción de datos de sentimiento...")
        sentiment_query = "Compound Governance OR COMP token"
        
        # Estimar el rango de fechas de los eventos de gobernanza
        # Convertir los timestamps de los bloques a datetime para el rango de búsqueda de tweets
        first_event_timestamp = get_block_timestamp(start_block_gov, rpc_url)
        last_event_timestamp = get_block_timestamp(end_block_gov, rpc_url)

        if first_event_timestamp and last_event_timestamp:
            sentiment_start_date = datetime.datetime.fromtimestamp(first_event_timestamp, tz=datetime.timezone.utc) - datetime.timedelta(days=7) # Una semana antes
            sentiment_end_date = datetime.datetime.fromtimestamp(last_event_timestamp, tz=datetime.timezone.utc) + datetime.timedelta(days=7) # Una semana después
            
            sentiment_df = get_tweets_sentiment(sentiment_query, sentiment_start_date, sentiment_end_date, limit=500) # Limite de 500 tweets
            
            if not sentiment_df.empty:
                print(f"[ÉXITO] Se extrajeron {len(sentiment_df)} tweets con sentimiento.")
                output_path_processed = os.path.join('data', 'processed')
                os.makedirs(output_path_processed, exist_ok=True)
                export_to_csv(sentiment_df, output_path_processed, 'compound_governance_sentiment.csv', index=False)
            else:
                print("[FALLO] No se pudieron extraer tweets o hubo un error en la API de Twitter.")
        else:
            print("[ADVERTENCIA] No se pudo determinar el rango de fechas de los eventos de gobernanza para la extracción de sentimiento.")

    else:
        print("[OMITIDO] No se puede probar la extracción de eventos sin URL RPC.")