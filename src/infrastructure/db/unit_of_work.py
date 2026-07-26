"""Unit of Work.

Usado quando uma operação precisa alterar mais de uma tabela de forma
atômica (ex: criar despesa + atualizar contador de orçamento).
"""

from __future__ import annotations

from sqlalchemy.orm import Session

from src.infrastructure.db.session import SessionLocal


class UnitOfWork:
    def __init__(self) -> None:
        self.session: Session = SessionLocal()

    def __enter__(self) -> UnitOfWork:
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        if exc_type is not None:
            self.session.rollback()
        self.session.close()

    def commit(self) -> None:
        self.session.commit()

    def rollback(self) -> None:
        self.session.rollback()
