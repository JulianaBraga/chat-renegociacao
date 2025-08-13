from __future__ import annotations

from typing import Any, Dict, Optional

from langchain_core.tools import tool

from src.data.mock_db import buscar_cliente_por_cpf, buscar_divida_por_id
from src.domain import calcular_propostas_basicas, escolher_melhor_proposta, simular_pix


from typing import Union

def validar_cpf(cpf: Union[str, int]) -> bool:
    # Converte para string e mantém apenas números
    cpf = ''.join(filter(str.isdigit, str(cpf)))
    
    # Verifica tamanho
    if len(cpf) != 11:
        return False

    # Rejeita CPFs com todos os dígitos iguais (ex: 11111111111)
    if cpf == cpf[0] * 11:
        return False

    # Calcula primeiro dígito verificador
    soma = sum(int(cpf[i]) * (10 - i) for i in range(9))
    digito1 = (soma * 10 % 11) % 10
    if digito1 != int(cpf[9]):
        return False

    # Calcula segundo dígito verificador
    soma = sum(int(cpf[i]) * (11 - i) for i in range(10))
    digito2 = (soma * 10 % 11) % 10
    if digito2 != int(cpf[10]):
        return False

    return True


@tool("buscar_dados_cliente", return_direct=False)
def tool_buscar_dados_cliente(cpf: str) -> Dict[str, Any]:
    """Busca dados do cliente e suas dívidas por CPF. Informe CPF com ou sem pontuação.

    Args:
        cpf: CPF do cliente.
    Returns:
        Dict com dados cadastrais e lista de dívidas. 
          - Se não existir, retorna {"found": False}.
          - Se for CPF inválido, retorna {""}
    """
    if not validar_cpf(cpf):
        return {"found": False, "valid": False}

    cliente = buscar_cliente_por_cpf(cpf)
    if not cliente:
        return {"found": False, "valid": True}
    return {"found": True, "cliente": cliente, "valid": True}


@tool("calcular_propostas", return_direct=False)
def tool_calcular_propostas(id_divida: str) -> Dict[str, Any]:
    """Calcula propostas de renegociação para um contrato específico.

    Args:
        id_divida: Identificador do contrato/divida (ex: ***123)
    Returns:
        Dict com lista de propostas e a melhor proposta.
        Se o contrato não for encontrado, retorna {"found": False}.
    """
    divida = buscar_divida_por_id(id_divida)
    if not divida:
        return {"found": False}
    valor_total = float(divida.get("valor_principal", 0.0))
    dias_em_atraso = int(divida.get("dias_em_atraso") or 40)
    propostas = calcular_propostas_basicas(valor_total, dias_em_atraso)
    melhor = escolher_melhor_proposta(propostas)
    return {
        "found": True,
        "id_divida": id_divida,
        "propostas": [p.__dict__ for p in propostas],
        "melhor_proposta": melhor.__dict__,
    }


@tool("registrar_acordo", return_direct=False)
def tool_registrar_acordo(cpf: str, id_divida: str, id_proposta: str) -> Dict[str, Any]:
    """Registra (mock) um acordo de renegociação para o cliente e retorna um identificador de acordo."""
    acordo_id = f"AC-{cpf[-4:]}-{id_divida}"
    return {"acordo_id": acordo_id, "status": "registrado", "id_proposta": id_proposta}


@tool("gerar_pix", return_direct=False)
def tool_gerar_pix(valor: float) -> Dict[str, Any]:
    """Gera (mock) um payload Pix copia e cola para pagamento do valor informado."""
    return simular_pix(valor)


TOOLS = [
    tool_buscar_dados_cliente,
    tool_calcular_propostas,
    tool_registrar_acordo,
    tool_gerar_pix,
]