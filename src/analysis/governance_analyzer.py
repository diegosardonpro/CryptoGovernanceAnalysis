from web3.types import LogReceipt

def categorize_governance_event(event_data: LogReceipt) -> dict:
    """
    Categoriza un evento de contrato inteligente como un evento de gobernanza.
    Esta es una implementación básica y debe expandirse para casos de uso reales.

    Args:
        event_data (LogReceipt): El objeto de evento (log) de web3.py.

    Returns:
        dict: Un diccionario con la categoría del evento y sus datos relevantes.
              Retorna None si no se puede categorizar.
    """
    category = "Desconocido"
    description = ""
    relevant_data = {}

    event_name = event_data.event
    event_args = event_data.args

    if event_name == "ProposalCreated":
        category = "Propuesta de Votación Creada"
        description = f"Nueva propuesta de gobernanza creada con ID {getattr(event_args, 'id', 'N/A')}."
        relevant_data = {
            "proposalId": getattr(event_args, 'id', None),
            "proposer": getattr(event_args, 'proposer', None),
            "targets": getattr(event_args, 'targets', None),
            "values": getattr(event_args, 'values', None),
            "signatures": getattr(event_args, 'signatures', None),
            "calldatas": getattr(event_args, 'calldatas', None),
            "startBlock": getattr(event_args, 'startBlock', None),
            "endBlock": getattr(event_args, 'endBlock', None),
            "description": getattr(event_args, 'description', None),
        }
    elif event_name == "VoteCast":
        category = "Voto Emitido"
        description = f"Voto emitido por {getattr(event_args, 'voter', 'N/A')} para la propuesta {getattr(event_args, 'proposalId', 'N/A')}."
        relevant_data = {
            "proposalId": getattr(event_args, 'proposalId', None),
            "voter": getattr(event_args, 'voter', None),
            "support": getattr(event_args, 'support', None), # 0=Against, 1=For, 2=Abstain
            "votes": getattr(event_args, 'votes', None),
        }
    elif event_name == "ProposalExecuted":
        category = "Propuesta Ejecutada"
        description = f"Propuesta de gobernanza {getattr(event_args, 'id', 'N/A')} ejecutada."
        relevant_data = {
            "proposalId": getattr(event_args, 'id', None),
        }
    # Puedes añadir más categorías según los eventos de los contratos de gobernanza que te interesen

    if category == "Desconocido":
        return None
    
    return {
        "category": category,
        "description": description,
        "blockNumber": event_data.blockNumber,
        "transactionHash": event_data.transactionHash.hex(),
        "logIndex": event_data.logIndex,
        "event_name": event_name,
        "relevant_data": relevant_data
    }

if __name__ == '__main__':
    # Ejemplo de uso (simulado, ya que necesitamos un objeto LogReceipt real)
    print("Ejemplo de categorización de evento simulado:")

    # Simulación de un evento ProposalCreated
    class MockLogReceipt:
        def __init__(self, data):
            self.__dict__ = data
            self.event = data['event']
            self.args = type('Args', (object,), data['args'])() # Convertir args a un objeto para getattr

    simulated_proposal_event = {
        'event': 'ProposalCreated',
        'args': {
            'id': 123,
            'proposer': '0xabc...',
            'targets': ['0xdef...'],
            'values': [0],
            'signatures': ['signature()'],
            'calldatas': [b'\x00'],
            'startBlock': 1000,
            'endBlock': 2000,
            'description': 'Aumentar la tarifa de protocolo',
        },
        'blockNumber': 999,
        'transactionHash': bytes.fromhex('a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2'),
        'logIndex': 0
    }
    mock_event_created = MockLogReceipt(simulated_proposal_event)
    categorized_created = categorize_governance_event(mock_event_created)
    if categorized_created:
        print("Evento ProposalCreated categorizado:", categorized_created)
    else:
        print("No se pudo categorizar el evento simulado ProposalCreated.")

    # Simulación de un evento VoteCast
    simulated_vote_event = {
        'event': 'VoteCast',
        'args': {
            'proposalId': 123,
            'voter': '0xxyz...',
            'support': 1,
            'votes': 1000000000000000000,
        },
        'blockNumber': 1005,
        'transactionHash': bytes.fromhex('b1c2d3e4f5a6b7c8d9e0f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b1c2'),
        'logIndex': 1
    }
    mock_event_vote = MockLogReceipt(simulated_vote_event)
    categorized_vote = categorize_governance_event(mock_event_vote)
    if categorized_vote:
        print("Evento VoteCast categorizado:", categorized_vote)
    else:
        print("No se pudo categorizar el evento simulado VoteCast.")

    # Simulación de un evento ProposalExecuted
    simulated_executed_event = {
        'event': 'ProposalExecuted',
        'args': {
            'id': 123,
        },
        'blockNumber': 2000,
        'transactionHash': bytes.fromhex('c1d2e3f4a5b6c7d8e9f0a1b2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b1c2'),
        'logIndex': 2
    }
    mock_event_executed = MockLogReceipt(simulated_executed_event)
    categorized_executed = categorize_governance_event(mock_event_executed)
    if categorized_executed:
        print("Evento ProposalExecuted categorizado:", categorized_executed)
    else:
        print("No se pudo categorizar el evento simulado ProposalExecuted.")

    # Simulación de un evento desconocido
    simulated_unknown_event = {
        'event': 'UnknownEvent',
        'args': {},
        'blockNumber': 100,
        'transactionHash': bytes.fromhex('d1e2f3a4b5c6d7e8f9a0b1c2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b1c2'),
        'logIndex': 3
    }
    mock_unknown_event = MockLogReceipt(simulated_unknown_event)
    categorized_unknown = categorize_governance_event(mock_unknown_event)
    if not categorized_unknown:
        print("Evento desconocido no categorizado (como se esperaba).", categorized_unknown)