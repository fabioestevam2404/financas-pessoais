"""Implementações concretas dos repositórios (SQLAlchemy).

Cada classe implementa a interface (Protocol) correspondente definida
em `src/domain/repositories/interfaces.py`, convertendo entre os
modelos ORM e as entidades de domínio.
"""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.domain.entities.entidades import (
    Categoria,
    Despesa,
    FormaPagamento,
    LogAuditoria,
    Meta,
    Orcamento,
    Receita,
    TipoCategoria,
    Usuario,
)
from src.domain.value_objects.money import Money
from src.domain.value_objects.periodo import Periodo
from src.infrastructure.db.models import (
    CategoriaModel,
    DespesaModel,
    LogAuditoriaModel,
    MetaModel,
    OrcamentoModel,
    ReceitaModel,
    UsuarioModel,
)

# ---------------------------------------------------------------------------
# Mappers: ORM <-> Domain
# ---------------------------------------------------------------------------


def _usuario_para_entidade(m: UsuarioModel) -> Usuario:
    return Usuario(
        id=m.id,
        nome=m.nome,
        email=m.email,
        senha_hash=m.senha_hash,
        criado_em=m.criado_em,
        ativo=m.ativo,
    )


def _categoria_para_entidade(m: CategoriaModel) -> Categoria:
    return Categoria(
        id=m.id,
        nome=m.nome,
        tipo=TipoCategoria(m.tipo.value),
        usuario_id=m.usuario_id,
        cor=m.cor,
        icone=m.icone,
    )


def _receita_para_entidade(m: ReceitaModel) -> Receita:
    return Receita(
        id=m.id,
        usuario_id=m.usuario_id,
        categoria_id=m.categoria_id,
        valor=Money(m.valor),
        data=m.data,
        descricao=m.descricao,
        recorrente=m.recorrente,
    )


def _despesa_para_entidade(m: DespesaModel) -> Despesa:
    return Despesa(
        id=m.id,
        usuario_id=m.usuario_id,
        categoria_id=m.categoria_id,
        valor=Money(m.valor),
        data=m.data,
        descricao=m.descricao,
        forma_pagamento=FormaPagamento(m.forma_pagamento.value),
        recorrente=m.recorrente,
    )


def _orcamento_para_entidade(m: OrcamentoModel) -> Orcamento:
    return Orcamento(
        id=m.id,
        usuario_id=m.usuario_id,
        categoria_id=m.categoria_id,
        valor_limite=Money(m.valor_limite),
        periodo=Periodo(m.mes, m.ano),
        version=m.version,
    )


def _meta_para_entidade(m: MetaModel) -> Meta:
    return Meta(
        id=m.id,
        usuario_id=m.usuario_id,
        nome=m.nome,
        valor_alvo=Money(m.valor_alvo),
        valor_atual=Money(m.valor_atual),
        prazo=m.prazo,
    )


# ---------------------------------------------------------------------------
# Repositórios
# ---------------------------------------------------------------------------


class RepositorioUsuarioSQL:
    def __init__(self, db: Session) -> None:
        self.db = db

    def obter_por_id(self, usuario_id: int) -> Usuario | None:
        m = self.db.get(UsuarioModel, usuario_id)
        return _usuario_para_entidade(m) if m else None

    def obter_por_email(self, email: str) -> Usuario | None:
        m = self.db.scalar(select(UsuarioModel).where(UsuarioModel.email == email))
        return _usuario_para_entidade(m) if m else None

    def criar(self, usuario: Usuario) -> Usuario:
        m = UsuarioModel(nome=usuario.nome, email=usuario.email, senha_hash=usuario.senha_hash)
        self.db.add(m)
        self.db.commit()
        self.db.refresh(m)
        return _usuario_para_entidade(m)


class RepositorioCategoriaSQL:
    def __init__(self, db: Session) -> None:
        self.db = db

    def listar(self, usuario_id: int) -> list[Categoria]:
        stmt = select(CategoriaModel).where(
            (CategoriaModel.usuario_id == usuario_id) | (CategoriaModel.usuario_id.is_(None))
        )
        return [_categoria_para_entidade(m) for m in self.db.scalars(stmt)]

    def obter_por_id(self, categoria_id: int, usuario_id: int) -> Categoria | None:
        m = self.db.get(CategoriaModel, categoria_id)
        if m and (m.usuario_id == usuario_id or m.usuario_id is None):
            return _categoria_para_entidade(m)
        return None

    def criar(self, categoria: Categoria) -> Categoria:
        m = CategoriaModel(
            nome=categoria.nome,
            tipo=categoria.tipo.value,
            usuario_id=categoria.usuario_id,
            cor=categoria.cor,
            icone=categoria.icone,
        )
        self.db.add(m)
        self.db.commit()
        self.db.refresh(m)
        return _categoria_para_entidade(m)

    def atualizar(self, categoria: Categoria) -> Categoria:
        m = self.db.get(CategoriaModel, categoria.id)
        m.nome, m.cor, m.icone = categoria.nome, categoria.cor, categoria.icone
        self.db.commit()
        self.db.refresh(m)
        return _categoria_para_entidade(m)

    def excluir(self, categoria_id: int, usuario_id: int) -> None:
        m = self.db.get(CategoriaModel, categoria_id)
        if m and m.usuario_id == usuario_id:
            self.db.delete(m)
            self.db.commit()


class RepositorioReceitaSQL:
    def __init__(self, db: Session) -> None:
        self.db = db

    def listar(self, usuario_id: int, periodo: Periodo | None = None) -> list[Receita]:
        stmt = select(ReceitaModel).where(ReceitaModel.usuario_id == usuario_id)
        if periodo:
            stmt = stmt.where(
                ReceitaModel.data.between(
                    f"{periodo.ano}-{periodo.mes:02d}-01", f"{periodo.ano}-{periodo.mes:02d}-31"
                )
            )
        return [_receita_para_entidade(m) for m in self.db.scalars(stmt)]

    def obter_por_id(self, receita_id: int, usuario_id: int) -> Receita | None:
        m = self.db.get(ReceitaModel, receita_id)
        return _receita_para_entidade(m) if m and m.usuario_id == usuario_id else None

    def criar(self, receita: Receita) -> Receita:
        m = ReceitaModel(
            usuario_id=receita.usuario_id,
            categoria_id=receita.categoria_id,
            valor=receita.valor.amount,
            data=receita.data,
            descricao=receita.descricao,
            recorrente=receita.recorrente,
        )
        self.db.add(m)
        self.db.commit()
        self.db.refresh(m)
        return _receita_para_entidade(m)

    def atualizar(self, receita: Receita) -> Receita:
        m = self.db.get(ReceitaModel, receita.id)
        m.valor, m.data = receita.valor.amount, receita.data
        m.descricao, m.categoria_id = receita.descricao, receita.categoria_id
        self.db.commit()
        self.db.refresh(m)
        return _receita_para_entidade(m)

    def excluir(self, receita_id: int, usuario_id: int) -> None:
        m = self.db.get(ReceitaModel, receita_id)
        if m and m.usuario_id == usuario_id:
            self.db.delete(m)
            self.db.commit()

    def total_por_periodo(self, usuario_id: int, periodo: Periodo) -> Money:
        receitas = self.listar(usuario_id, periodo)
        total = Money(0)
        for r in receitas:
            total = total + r.valor
        return total


class RepositorioDespesaSQL:
    def __init__(self, db: Session) -> None:
        self.db = db

    def listar(self, usuario_id: int, periodo: Periodo | None = None) -> list[Despesa]:
        stmt = select(DespesaModel).where(DespesaModel.usuario_id == usuario_id)
        if periodo:
            stmt = stmt.where(
                DespesaModel.data.between(
                    f"{periodo.ano}-{periodo.mes:02d}-01", f"{periodo.ano}-{periodo.mes:02d}-31"
                )
            )
        return [_despesa_para_entidade(m) for m in self.db.scalars(stmt)]

    def obter_por_id(self, despesa_id: int, usuario_id: int) -> Despesa | None:
        m = self.db.get(DespesaModel, despesa_id)
        return _despesa_para_entidade(m) if m and m.usuario_id == usuario_id else None

    def criar(self, despesa: Despesa) -> Despesa:
        m = DespesaModel(
            usuario_id=despesa.usuario_id,
            categoria_id=despesa.categoria_id,
            valor=despesa.valor.amount,
            data=despesa.data,
            descricao=despesa.descricao,
            forma_pagamento=despesa.forma_pagamento.value,
            recorrente=despesa.recorrente,
        )
        self.db.add(m)
        self.db.commit()
        self.db.refresh(m)
        return _despesa_para_entidade(m)

    def atualizar(self, despesa: Despesa) -> Despesa:
        m = self.db.get(DespesaModel, despesa.id)
        m.valor, m.data = despesa.valor.amount, despesa.data
        m.descricao, m.categoria_id = despesa.descricao, despesa.categoria_id
        m.forma_pagamento = despesa.forma_pagamento.value
        self.db.commit()
        self.db.refresh(m)
        return _despesa_para_entidade(m)

    def excluir(self, despesa_id: int, usuario_id: int) -> None:
        m = self.db.get(DespesaModel, despesa_id)
        if m and m.usuario_id == usuario_id:
            self.db.delete(m)
            self.db.commit()

    def total_por_categoria_periodo(
        self, usuario_id: int, categoria_id: int, periodo: Periodo
    ) -> Money:
        despesas = [d for d in self.listar(usuario_id, periodo) if d.categoria_id == categoria_id]
        total = Money(0)
        for d in despesas:
            total = total + d.valor
        return total


class RepositorioOrcamentoSQL:
    def __init__(self, db: Session) -> None:
        self.db = db

    def listar(self, usuario_id: int, periodo: Periodo) -> list[Orcamento]:
        stmt = select(OrcamentoModel).where(
            OrcamentoModel.usuario_id == usuario_id,
            OrcamentoModel.mes == periodo.mes,
            OrcamentoModel.ano == periodo.ano,
        )
        return [_orcamento_para_entidade(m) for m in self.db.scalars(stmt)]

    def obter_por_categoria_periodo(
        self, usuario_id: int, categoria_id: int, periodo: Periodo
    ) -> Orcamento | None:
        stmt = select(OrcamentoModel).where(
            OrcamentoModel.usuario_id == usuario_id,
            OrcamentoModel.categoria_id == categoria_id,
            OrcamentoModel.mes == periodo.mes,
            OrcamentoModel.ano == periodo.ano,
        )
        m = self.db.scalar(stmt)
        return _orcamento_para_entidade(m) if m else None

    def criar(self, orcamento: Orcamento) -> Orcamento:
        m = OrcamentoModel(
            usuario_id=orcamento.usuario_id,
            categoria_id=orcamento.categoria_id,
            valor_limite=orcamento.valor_limite.amount,
            mes=orcamento.periodo.mes,
            ano=orcamento.periodo.ano,
        )
        self.db.add(m)
        self.db.commit()
        self.db.refresh(m)
        return _orcamento_para_entidade(m)

    def atualizar(self, orcamento: Orcamento) -> Orcamento:
        m = self.db.get(OrcamentoModel, orcamento.id)
        m.valor_limite = orcamento.valor_limite.amount
        m.version += 1
        self.db.commit()
        self.db.refresh(m)
        return _orcamento_para_entidade(m)


class RepositorioMetaSQL:
    def __init__(self, db: Session) -> None:
        self.db = db

    def listar(self, usuario_id: int) -> list[Meta]:
        stmt = select(MetaModel).where(MetaModel.usuario_id == usuario_id)
        return [_meta_para_entidade(m) for m in self.db.scalars(stmt)]

    def obter_por_id(self, meta_id: int, usuario_id: int) -> Meta | None:
        m = self.db.get(MetaModel, meta_id)
        return _meta_para_entidade(m) if m and m.usuario_id == usuario_id else None

    def criar(self, meta: Meta) -> Meta:
        m = MetaModel(
            usuario_id=meta.usuario_id,
            nome=meta.nome,
            valor_alvo=meta.valor_alvo.amount,
            valor_atual=meta.valor_atual.amount,
            prazo=meta.prazo,
        )
        self.db.add(m)
        self.db.commit()
        self.db.refresh(m)
        return _meta_para_entidade(m)

    def atualizar(self, meta: Meta) -> Meta:
        m = self.db.get(MetaModel, meta.id)
        m.valor_atual = meta.valor_atual.amount
        m.nome, m.prazo = meta.nome, meta.prazo
        self.db.commit()
        self.db.refresh(m)
        return _meta_para_entidade(m)


class RepositorioAuditoriaSQL:
    def __init__(self, db: Session) -> None:
        self.db = db

    def registrar(self, log: LogAuditoria) -> None:
        m = LogAuditoriaModel(
            usuario_id=log.usuario_id,
            entidade=log.entidade,
            entidade_id=log.entidade_id,
            acao=log.acao,
            valores_antes=log.valores_antes,
            valores_depois=log.valores_depois,
            ip=log.ip,
            correlation_id=log.correlation_id,
        )
        self.db.add(m)
        self.db.commit()
