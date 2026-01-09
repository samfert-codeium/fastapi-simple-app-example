"""
Pacote de configuração do banco de dados.

Este pacote contém os módulos necessários para configuração e conexão
com o banco de dados PostgreSQL usando SQLAlchemy.

Modules:
    base: Define a classe Base declarativa do SQLAlchemy
    session: Configura o engine e SessionLocal para conexões

A importação de Base e models neste __init__.py é necessária para que
o Alembic possa detectar todos os modelos ao gerar migrações automáticas.

Example:
    >>> from app.db import Base
    >>> from app.db.session import SessionLocal
"""

# Exporta Base para uso em outros módulos
from .base import Base  # noqa: F401

# Importa todos os modelos para que Base tenha conhecimento deles
# antes de ser importado pelo Alembic para geração de migrações.
# Isso garante que todas as tabelas sejam detectadas automaticamente.
from .. import models  # noqa: F401
