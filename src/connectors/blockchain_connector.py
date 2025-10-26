from web3 import Web3
from web3._utils.events import get_event_data
from eth_utils import event_abi_to_log_topic
from dotenv import load_dotenv
import os

def _get_rpc_url(rpc_url: str = None) -> str:
    if rpc_url is None:
        load_dotenv() # Cargar variables de entorno
        rpc_url = os.getenv("ETH_RPC_URL")
    if not rpc_url:
        raise ValueError("No se proporcionó URL RPC y la variable de entorno ETH_RPC_URL no está configurada.")
    return rpc_url

def get_eth_balance(address: str, rpc_url: str = None) -> float:
    """
    Obtiene el balance de ETH de una dirección dada.

    Args:
        address (str): La dirección de la billetera Ethereum.
        rpc_url (str): La URL del nodo RPC de Ethereum (ej. Infura, Alchemy, Geth local). Si es None, se intenta cargar de ETH_RPC_URL en .env.

    Returns:
        float: El balance de ETH de la dirección, o 0.0 si ocurre un error.
    """
    try:
        rpc_url = _get_rpc_url(rpc_url)
        w3 = Web3(Web3.HTTPProvider(rpc_url))

        if not w3.is_connected():
            print(f"[ERROR] No se pudo conectar al nodo RPC en: {rpc_url}")
            return 0.0

        balance_wei = w3.eth.get_balance(address)
        balance_eth = w3.from_wei(balance_wei, 'ether')
        return balance_eth
    except ValueError as ve:
        print(f"[ERROR] Error de configuración RPC: {ve}")
        return 0.0
    except Exception as e:
        print(f"[ERROR] Ocurrió un error al obtener el balance de {address}: {e}")
        return 0.0

def get_contract_events(contract_address: str, event_abi: dict, from_block: int, to_block: int, rpc_url: str = None, chunk_size: int = 1000) -> list:
    """
    Obtiene eventos específicos de un contrato inteligente, implementando paginación
    y usando w3.eth.get_logs directamente para mayor robustez.

    Args:
        contract_address (str): La dirección del contrato inteligente.
        event_abi (dict): El ABI del evento específico que se desea escuchar.
                          Ej: {'name': 'Transfer', 'inputs': [...], 'type': 'event'}
        from_block (int): El número de bloque desde el cual empezar a buscar eventos.
        to_block (int): El número de bloque hasta el cual buscar eventos.
        rpc_url (str): La URL del nodo RPC de Ethereum. Si es None, se intenta cargar de ETH_RPC_URL en .env.
        chunk_size (int): El tamaño de los bloques a procesar en cada solicitud (para paginación).

    Returns:
        list: Una lista de objetos de eventos decodificados, o una lista vacía si ocurre un error o no se encuentran eventos.
    """
    all_events = []
    try:
        rpc_url = _get_rpc_url(rpc_url)
        w3 = Web3(Web3.HTTPProvider(rpc_url))

        if not w3.is_connected():
            print(f"[ERROR] No se pudo conectar al nodo RPC en: {rpc_url}")
            return []

        # Obtener el topic del evento (hash de la firma del evento)
        event_topic = event_abi_to_log_topic(event_abi)

        # Implementar paginación
        current_block = from_block
        while current_block <= to_block:
            end_chunk_block = min(current_block + chunk_size - 1, to_block)
            print(f"  Buscando eventos en bloques {current_block} a {end_chunk_block}...")
            try:
                logs = w3.eth.get_logs({
                    'address': Web3.to_checksum_address(contract_address),
                    'topics': [event_topic],
                    'fromBlock': current_block,
                    'toBlock': end_chunk_block
                })
                
                # Decodificar los logs
                for log in logs:
                    processed_log = get_event_data(w3.codec, event_abi, log)
                    all_events.append(processed_log)

            except Exception as e_chunk:
                print(f"  [ADVERTENCIA] Error al obtener eventos en chunk {current_block}-{end_chunk_block}: {e_chunk}")
                # Continuar con el siguiente chunk o manejar el error según la política
            current_block = end_chunk_block + 1

        return all_events
    except ValueError as ve:
        print(f"[ERROR] Error de configuración RPC: {ve}")
        return []
    except Exception as e:
        print(f"[ERROR] Ocurrió un error al obtener eventos del contrato {contract_address}: {e}")
        return []

if __name__ == '__main__':
    load_dotenv() # Cargar variables de entorno para el ejemplo
    rpc_url_example = os.getenv("ETH_RPC_URL")

    if not rpc_url_example:
        print("[ADVERTENCIA] ETH_RPC_URL no configurada en .env. No se pueden ejecutar ejemplos de blockchain.")
    else:
        # EJEMPLO DE USO: REEMPLAZA CON TU PROPIA DIRECCIÓN Y URL RPC
        # ADVERTENCIA: ESTA ES UNA DIRECCIÓN DE EJEMPLO. NO USAR EN PRODUCCIÓN.
        example_address = "0x0000000000000000000000000000000000000000" # Dirección cero
        
        print(f"Intentando obtener balance de {example_address} usando {rpc_url_example}...")
        balance = get_eth_balance(example_address, rpc_url_example)

        if balance is not None:
            print(f"El balance de ETH de {Web3.to_checksum_address(example_address)} es: {balance} ETH")
        else:
            print(f"No se pudo obtener el balance de ETH para {Web3.to_checksum_address(example_address)}. Revisa la URL RPC y la dirección.")

        # Ejemplo de eventos (requiere ABI y dirección de contrato real)
        # Usamos la dirección del Compound Governor Alpha en Ethereum Mainnet
        governance_contract_address = "0xc0Da018011000000000000000000000000000000" 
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

        # Rango de bloques para buscar eventos (ajustar según sea necesario, estos son bloques antiguos)
        from_block = 10200000  
        to_block = 10201000    

        print(f"Buscando eventos 'ProposalCreated' en {Web3.to_checksum_address(governance_contract_address)} entre bloques {from_block} y {to_block}...")
        governance_events = get_contract_events(
            governance_contract_address,
            proposal_created_event_abi,
            from_block,
            to_block,
            rpc_url_example,
            chunk_size=1000 # Chunk de 1000 bloques
        )

        if governance_events:
            print(f"[ÉXITO] Se encontraron {len(governance_events)} eventos. Categorizando...")
            for event in governance_events:
                categorized = categorize_governance_event(event)
                if categorized:
                    print(f"  - Evento: {categorized['category']} en bloque {categorized['blockNumber']} (Tx: {categorized['transactionHash'][:10]}...)")
                else:
                    print(f"  - Evento desconocido en bloque {event.blockNumber}")
        else:
            print(f"[FALLO] No se encontraron eventos de gobernanza o hubo un error. Revisa la dirección del contrato y ABI.")