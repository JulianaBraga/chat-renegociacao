from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List
import uuid


@dataclass
class Proposta:
    id_proposta: str
    tipo: str  # "avista" ou "parcelado"
    valor_total: float
    desconto_percentual: float
    entrada: float
    parcelas: int
    valor_parcela: float
    observacao: str


def calcular_propostas_basicas(valor_total: float, dias_em_atraso: int) -> List[Proposta]:
    # Descontos de acordo com a quantidade de dias em atraso e com o método de pagamento 
    if dias_em_atraso >= 60:
        desconto_avista = 0.4
        desconto_parcelado = 0.25
    elif dias_em_atraso >= 30:
        desconto_avista = 0.25
        desconto_parcelado = 0.15
    else:
        desconto_avista = 0.12
        desconto_parcelado = 0.08

    # À vista
    valor_avista = round(valor_total * (1 - desconto_avista), 2)
    proposta_avista = Proposta(
        id_proposta=str(uuid.uuid4()),
        tipo="avista",
        valor_total=valor_avista,
        desconto_percentual=desconto_avista * 100,
        entrada=valor_avista,
        parcelas=1,
        valor_parcela=valor_avista,
        observacao="Desconto especial para pagamento à vista.",
    )

    # Parcelado 6x
    # valor_parcelado_total = round(valor_total * (1 - desconto_parcelado), 2)
    # parcelas = 6
    # valor_parcela = round(valor_parcelado_total / parcelas, 2)
    # proposta_parcelada = Proposta(
    #     tipo="parcelado",
    #     valor_total=valor_parcelado_total,
    #     desconto_percentual=desconto_parcelado * 100,
    #     entrada=0.0,
    #     parcelas=parcelas,
    #     valor_parcela=valor_parcela,
    #     observacao="Plano parcelado em 6x.",
    # )

    return [proposta_avista]


# Pega sempre a proposta de menor valor e, em caso de empate de valora, pega sempre a proposta que possui menos parcelas
def escolher_melhor_proposta(propostas: List[Proposta]) -> Proposta:
    return sorted(propostas, key=lambda p: (p.valor_total, p.parcelas))[0]


def simular_boleto(valor: float) -> Dict[str, str]:
    return {
        "linha_digitavel": "34191.79001 01043.510047 91020.150008 1 00000000012345",
        "nosso_numero": "000123456789",
        "valor": f"{valor:.2f}",
        "url_pdf": "https://exemplo.local/boletos/000123456789.pdf",
    }


def simular_pix(valor: float) -> Dict[str, str]:
    return {
        "pix_copia_cola": "00020126360014BR.GOV.BCB.PIX0114+55119123456780214PagamentoTeste5204000053039865406{:.2f}5802BR5920Empresa Exemplo6009Sao Paulo62070503***6304ABCD".format(
            valor
        ),
        "valor": f"{valor:.2f}",
    }
