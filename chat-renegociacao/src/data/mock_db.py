from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import date
from typing import Dict, List, Optional
import hashlib
import random


@dataclass
class Divida:
    id_divida: str
    credor: str
    valor_principal: float
    dias_em_atraso: int | None = None
    # data_vencimento: date | None = None


@dataclass
class Cliente:
    cpf: str
    nome: str
    dividas: List[Divida]


# Base mock de clientes
_CLIENTES: Dict[str, Cliente] = {}


def _seed() -> None:
    global _CLIENTES
    if _CLIENTES:
        return
    _CLIENTES = {
        "12345678900": Cliente(
            cpf="12345678900",
            nome="Maria da Silva",
            dividas=[
                Divida(
                    id_divida="***123",
                    credor="JuCred",
                    valor_principal=2500.0,
                    dias_em_atraso=85
                ),
                Divida(
                    id_divida="***456",
                    credor="JuCred",
                    valor_principal=480.0,
                    dias_em_atraso=40
                ),
            ],
        ),
        "98765432100": Cliente(
            cpf="98765432100",
            nome="João Pereira",
            dividas=[
                Divida(
                    id_divida="***321",
                    credor="JuCred",
                    valor_principal=1200.0,
                    dias_em_atraso=40,
                    # data_vencimento=date(2024, 6, 20),
                )
            ],
        ),
    }


def normalizar_cpf(cpf: str) -> str:
    return "".join(c for c in cpf if c.isdigit())


def buscar_cliente_por_cpf(cpf: str) -> Optional[dict]:
    _seed()
    cpf_norm = normalizar_cpf(cpf)
    _ensure_cliente_with_dividas(cpf_norm)
    cli = _CLIENTES.get(cpf_norm)
    if not cli:
        return None
    return {
        **{k: v for k, v in asdict(cli).items() if k != "dividas"},
        "dividas": [asdict(d) for d in cli.dividas],
    }


def buscar_divida_por_id(id_divida: str) -> Optional[dict]:
    _seed()
    # Garante que todos os clientes gerados on-demand estejam disponíveis
    # (não sabemos o CPF aqui; então pesquisamos nas entradas já existentes)
    for cli in _CLIENTES.values():
        for d in cli.dividas:
            if d.id_divida == id_divida:
                data = asdict(d)
                data["cpf"] = cli.cpf
                return data
    return None


def atualizar_contato(
    cpf: str,
    telefone: Optional[str] = None,
    email: Optional[str] = None,
) -> Optional[dict]:
    _seed()
    cpf_norm = normalizar_cpf(cpf)
    cli = _CLIENTES.get(cpf_norm)
    if not cli:
        return None
    if telefone:
        cli.telefone = telefone
    if email:
        cli.email = email
    return {
        "cpf": cli.cpf,
        "telefone": cli.telefone,
        "email": cli.email,
    }


def _ensure_cliente_with_dividas(cpf_norm: str) -> None:
    """Garante que exista um cliente com pelo menos duas dívidas para o CPF.

    A geração é determinística por CPF (usa SHA-256 do CPF como semente).
    """
    global _CLIENTES
    if cpf_norm not in _CLIENTES:
        _CLIENTES[cpf_norm] = _generate_cliente_deterministico(cpf_norm)
    # Garante ao menos duas dívidas
    if len(_CLIENTES[cpf_norm].dividas) < 2:
        faltantes = 2 - len(_CLIENTES[cpf_norm].dividas)
        novas = _generate_dividas_deterministicas(cpf_norm, offset=len(_CLIENTES[cpf_norm].dividas), quantidade=faltantes)
        _CLIENTES[cpf_norm].dividas.extend(novas)


def _generate_cliente_deterministico(cpf_norm: str) -> Cliente:
    rng = _rng_for_cpf(cpf_norm)
    sufixo = cpf_norm[-4:]
    nome = f"Cliente {sufixo}"
    dividas = _generate_dividas_deterministicas(cpf_norm, quantidade=2)
    return Cliente(
        cpf=cpf_norm,
        nome=nome,
        dividas=dividas,
    )


def _generate_dividas_deterministicas(cpf_norm: str, offset: int = 0, quantidade: int = 2) -> List[Divida]:
    rng = _rng_for_cpf(cpf_norm)
    creditors = ["JuCred", "Itaú", "Bradesco", "Santander"]
    novas: List[Divida] = []
    for i in range(offset, offset + quantidade):
        base = int(cpf_norm[-3:])
        masked = (base + (i * 7)) % 1000
        id_divida = f"***{str(masked).zfill(3)}"
        credor = rng.choice(creditors)  # nosec - pseudo
        valor = round(rng.uniform(400.0, 4000.0), 2)
        atraso = rng.randint(10, 120)
        novas.append(Divida(
            id_divida=id_divida,
            credor=credor,
            valor_principal=valor,
            dias_em_atraso=atraso,
        ))
    return novas


def _rng_for_cpf(cpf_norm: str) -> random.Random:
    seed_int = int(hashlib.sha256(cpf_norm.encode("utf-8")).hexdigest()[:16], 16)
    return random.Random(seed_int)
