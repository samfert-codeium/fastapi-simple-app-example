"""
Módulo base para modelos SQLAlchemy.

Este módulo define a classe Base declarativa que serve como classe pai
para todos os modelos SQLAlchemy da aplicação. A classe Base fornece
funcionalidades comuns como geração automática de nomes de tabelas.

A geração automática de nomes de tabelas converte o nome da classe
para minúsculas e pluraliza usando a biblioteca inflect.

Example:
    >>> from app.db.base import Base
    >>> class Post(Base):
    ...     # A tabela será automaticamente nomeada 'posts'
    ...     pass
"""

from typing import Any

import inflect
from sqlalchemy.ext.declarative import as_declarative, declared_attr

# Engine do inflect para pluralização de palavras em inglês
# Usado para gerar nomes de tabelas automaticamente no plural
p: inflect.engine = inflect.engine()


@as_declarative()
class Base:
    """
    Classe base declarativa para todos os modelos SQLAlchemy.

    Esta classe utiliza o decorator @as_declarative() do SQLAlchemy
    para criar uma classe base que pode ser herdada por todos os modelos.
    Fornece geração automática de nomes de tabelas no plural.

    Attributes:
        id: Campo de identificação (deve ser definido nas subclasses)
        __name__: Nome da classe (usado para gerar o nome da tabela)

    Example:
        >>> class User(Base):
        ...     id = Column(Integer, primary_key=True)
        ...     name = Column(String)
        >>> # A tabela será automaticamente nomeada 'users'

    Note:
        O nome da tabela é gerado automaticamente como o plural do
        nome da classe em minúsculas. Por exemplo:
        - Post -> posts
        - User -> users
        - Category -> categories
    """

    # Campo de identificação - deve ser sobrescrito nas subclasses
    id: Any

    # Nome da classe - usado internamente pelo SQLAlchemy
    __name__: str

    @declared_attr
    def __tablename__(cls) -> str:
        """
        Gera automaticamente o nome da tabela no banco de dados.

        O nome é derivado do nome da classe, convertido para minúsculas
        e pluralizado usando a biblioteca inflect.

        Returns:
            str: Nome da tabela no plural (ex: 'Post' -> 'posts')

        Example:
            >>> class Post(Base):
            ...     pass
            >>> Post.__tablename__
            'posts'
        """
        # Converte o nome da classe para minúsculas e pluraliza
        return p.plural(cls.__name__.lower())
