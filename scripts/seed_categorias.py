"""Popula categorias padrão do sistema (usuario_id=None => visível a todos).

Uso:
    python -m scripts.seed_categorias
"""
from __future__ import annotations

from src.infrastructure.db.models import CategoriaModel, TipoCategoriaDB
from src.infrastructure.db.session import SessionLocal

CATEGORIAS_PADRAO = [
    ("Salário", TipoCategoriaDB.RECEITA, "#22C55E", "wallet"),
    ("Freelance", TipoCategoriaDB.RECEITA, "#22C55E", "briefcase"),
    ("Investimentos", TipoCategoriaDB.RECEITA, "#22C55E", "trending-up"),
    ("Outras Receitas", TipoCategoriaDB.RECEITA, "#22C55E", "plus-circle"),
    ("Moradia", TipoCategoriaDB.DESPESA, "#EF4444", "home"),
    ("Alimentação", TipoCategoriaDB.DESPESA, "#EF4444", "utensils"),
    ("Transporte", TipoCategoriaDB.DESPESA, "#EF4444", "car"),
    ("Saúde", TipoCategoriaDB.DESPESA, "#EF4444", "heart-pulse"),
    ("Educação", TipoCategoriaDB.DESPESA, "#EF4444", "graduation-cap"),
    ("Lazer", TipoCategoriaDB.DESPESA, "#EF4444", "party-popper"),
    ("Outras Despesas", TipoCategoriaDB.DESPESA, "#EF4444", "minus-circle"),
]


def seed() -> None:
    db = SessionLocal()
    try:
        existentes = {
            c.nome for c in db.query(CategoriaModel).filter(CategoriaModel.usuario_id.is_(None))
        }
        criadas = 0
        for nome, tipo, cor, icone in CATEGORIAS_PADRAO:
            if nome in existentes:
                continue
            db.add(CategoriaModel(nome=nome, tipo=tipo, usuario_id=None, cor=cor, icone=icone))
            criadas += 1
        db.commit()
        print(f"Seed concluído: {criadas} categoria(s) padrão criada(s).")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
