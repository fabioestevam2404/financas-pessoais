"""Exceções de domínio.

Regra do playbook: nunca usar `except: pass`. Cada situação de negócio
excepcional tem uma classe própria, permitindo tratamento específico
nas camadas superiores (application/api).
"""

from __future__ import annotations


class DomainError(Exception):
    """Classe base para todas as exceções de domínio."""


class OrcamentoExcedidoError(DomainError):
    def __init__(self, categoria: str, percentual: float) -> None:
        self.categoria = categoria
        self.percentual = percentual
        super().__init__(f"Orçamento de '{categoria}' excedido em {percentual:.1f}%")


class OrcamentoDuplicadoError(DomainError):
    def __init__(self, categoria: str, periodo: str) -> None:
        super().__init__(
            f"Já existe orçamento para a categoria '{categoria}' no período {periodo}."
        )


class CategoriaInvalidaError(DomainError):
    def __init__(self, motivo: str) -> None:
        super().__init__(motivo)


class RecursoNaoEncontradoError(DomainError):
    def __init__(self, entidade: str, entidade_id: int) -> None:
        self.entidade = entidade
        self.entidade_id = entidade_id
        super().__init__(f"{entidade} com id={entidade_id} não encontrado(a).")


class CredenciaisInvalidasError(DomainError):
    def __init__(self) -> None:
        super().__init__("E-mail ou senha inválidos.")


class TokenInvalidoError(DomainError):
    def __init__(self, motivo: str = "Token inválido ou expirado.") -> None:
        super().__init__(motivo)


class EmailJaCadastradoError(DomainError):
    def __init__(self, email: str) -> None:
        super().__init__(f"O e-mail '{email}' já está cadastrado.")
