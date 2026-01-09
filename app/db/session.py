"""
Módulo de configuração de sessão do banco de dados.

Este módulo configura o engine SQLAlchemy e a factory de sessões
para conexão com o banco de dados PostgreSQL.

O engine é configurado com pool_pre_ping=True para verificar a
conexão antes de usá-la, evitando erros de conexões obsoletas.

Example:
    >>> from app.db.session import SessionLocal
    >>> db = SessionLocal()
    >>> try:
    ...     # usar db para queries
    ...     pass
    ... finally:
    ...     db.close()
"""

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from ..config import settings

# Engine SQLAlchemy para conexão com o banco de dados PostgreSQL
# pool_pre_ping=True: Verifica se a conexão está ativa antes de usar,
# evitando erros com conexões que foram fechadas pelo servidor
engine: Engine = create_engine(
    settings.SQLALCHEMY_DATABASE_URI,
    pool_pre_ping=True
)

# Factory de sessões do SQLAlchemy
# autocommit=False: Transações devem ser commitadas explicitamente
# autoflush=False: Mudanças não são enviadas ao banco automaticamente
# bind=engine: Associa as sessões ao engine configurado
SessionLocal: sessionmaker[Session] = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)
