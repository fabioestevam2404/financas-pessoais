"""Hashing de senha.

Regra do playbook: nunca armazenar senha em texto puro. Usamos Argon2,
recomendado atualmente sobre bcrypt para novas aplicações.
"""

from passlib.context import CryptContext

_pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")


def gerar_hash_senha(senha: str) -> str:
    return _pwd_context.hash(senha)


def verificar_senha(senha: str, senha_hash: str) -> bool:
    return _pwd_context.verify(senha, senha_hash)
