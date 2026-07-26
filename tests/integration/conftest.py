import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from src.infrastructure.db.models import Base
from src.infrastructure.db.session import get_db


@pytest.fixture()
def db_session():
    """Banco SQLite em memória, isolado por teste."""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def client(db_session):
    from src.api.v1.main import app

    def _override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = _override_get_db
    app.state.limiter.reset()  # evita 429 acumulado entre testes (app é singleton)
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def usuario_autenticado(client):
    """Registra e loga um usuário, retornando os headers de autorização."""
    client.post(
        "/api/v1/auth/registrar",
        json={"nome": "Maria Silva", "email": "maria@example.com", "senha": "senha12345"},
    )
    resp = client.post(
        "/api/v1/auth/login", json={"email": "maria@example.com", "senha": "senha12345"}
    )
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
