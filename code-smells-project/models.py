from dataclasses import dataclass
from typing import Optional


@dataclass
class Produto:
    id: int
    nome: str
    descricao: str
    preco: float
    estoque: int
    categoria: str
    ativo: int
    criado_em: str


@dataclass
class Usuario:
    id: int
    nome: str
    email: str
    tipo: str
    criado_em: str


@dataclass
class Pedido:
    id: int
    usuario_id: int
    status: str
    total: float
    criado_em: str
