"""
Módulo de modelos SQLAlchemy.

Este módulo define os modelos de banco de dados utilizando SQLAlchemy ORM.
Cada classe representa uma tabela no banco de dados PostgreSQL.

Os modelos herdam de Base, que fornece funcionalidades comuns como
geração automática de nomes de tabelas no plural.

Example:
    >>> from app.models import Post
    >>> post = Post(title="Meu Post", body="Conteúdo do post")
"""

from uuid import UUID as PyUUID
from uuid import uuid4

from sqlalchemy import Column, String, Text
from sqlalchemy.dialects.postgresql import UUID

from .db.base import Base


class Post(Base):
    """
    Modelo SQLAlchemy para a tabela de posts.

    Esta classe representa um post no blog/aplicação. O nome da tabela
    é gerado automaticamente como 'posts' (plural de 'post') pela classe Base.

    Attributes:
        id (UUID): Identificador único do post, gerado automaticamente como UUID v4.
            É a chave primária da tabela e possui índice para buscas rápidas.
        title (str): Título do post. Campo de texto curto (VARCHAR).
        body (str): Corpo/conteúdo do post. Campo de texto longo (TEXT).

    Example:
        >>> from app.models import Post
        >>> from uuid import uuid4
        >>> post = Post(
        ...     id=uuid4(),
        ...     title="Introdução ao FastAPI",
        ...     body="FastAPI é um framework moderno para construção de APIs..."
        ... )

    Note:
        O campo 'id' é gerado automaticamente se não fornecido,
        utilizando uuid4() como valor padrão.
    """

    # Identificador único do post (UUID v4), chave primária com índice
    id: PyUUID = Column(UUID(as_uuid=True), primary_key=True, index=True, default=uuid4)

    # Título do post - campo de texto curto (VARCHAR)
    title: str = Column(String)

    # Corpo/conteúdo do post - campo de texto longo (TEXT)
    body: str = Column(Text)
