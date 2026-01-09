"""
Módulo de schemas Pydantic.

Este módulo define os schemas Pydantic utilizados para validação de dados
de entrada e saída da API. Os schemas seguem o padrão de herança para
reutilização de campos comuns.

A hierarquia de schemas para Post é:
    - PostBase: Campos compartilhados (base)
    - PostCreate: Campos para criação (herda de PostBase)
    - PostUpdate: Campos para atualização (herda de PostBase)
    - PostInDBBase: Campos base para dados do banco (herda de PostBase)
    - Post: Schema de resposta da API (herda de PostInDBBase)
    - PostInDB: Schema interno do banco de dados (herda de PostInDBBase)

Example:
    >>> from app.schemas import PostCreate, Post
    >>> post_data = PostCreate(title="Meu Post", body="Conteúdo")
    >>> post_data.dict()
    {'title': 'Meu Post', 'body': 'Conteúdo'}
"""

from typing import Optional

from pydantic import UUID4, BaseModel


class HTTPError(BaseModel):
    """
    Schema para respostas de erro HTTP.

    Utilizado para padronizar as respostas de erro da API,
    seguindo o formato esperado pelo FastAPI para documentação OpenAPI.

    Attributes:
        detail: Mensagem descritiva do erro ocorrido.

    Example:
        >>> error = HTTPError(detail="Post not found")
        >>> error.dict()
        {'detail': 'Post not found'}
    """

    detail: str


class PostBase(BaseModel):
    """
    Schema base com propriedades compartilhadas de Post.

    Esta classe serve como base para outros schemas de Post,
    definindo os campos comuns que podem ser opcionais em
    diferentes contextos (criação, atualização, etc.).

    Attributes:
        title: Título do post (opcional na base).
        body: Corpo/conteúdo do post (opcional na base).
    """

    title: Optional[str] = None
    body: Optional[str] = None


class PostCreate(PostBase):
    """
    Schema para criação de um novo Post.

    Herda de PostBase mas torna os campos obrigatórios,
    pois um post deve ter título e corpo ao ser criado.

    Attributes:
        title: Título do post (obrigatório).
        body: Corpo/conteúdo do post (obrigatório).

    Example:
        >>> post = PostCreate(title="Novo Post", body="Conteúdo do post")
        >>> post.title
        'Novo Post'
    """

    title: str
    body: str


class PostUpdate(PostBase):
    """
    Schema para atualização de um Post existente.

    Herda de PostBase mantendo os campos opcionais,
    permitindo atualização parcial (PATCH-like behavior).
    Apenas os campos fornecidos serão atualizados.

    Example:
        >>> update = PostUpdate(title="Título Atualizado")
        >>> update.dict(exclude_unset=True)
        {'title': 'Título Atualizado'}
    """

    pass


class PostInDBBase(PostBase):
    """
    Schema base para Post armazenado no banco de dados.

    Adiciona o campo 'id' que é gerado pelo banco de dados.
    Configura orm_mode para permitir conversão automática
    de objetos SQLAlchemy para Pydantic.

    Attributes:
        id: Identificador único UUID do post (gerado pelo banco).
        title: Título do post (herdado de PostBase).
        body: Corpo do post (herdado de PostBase).
    """

    id: Optional[UUID4] = None

    class Config:
        """
        Configuração do Pydantic para integração com ORM.

        Attributes:
            orm_mode: Habilita leitura de dados de objetos ORM,
                permitindo que Post.from_orm(db_post) funcione.
        """

        orm_mode = True


class Post(PostInDBBase):
    """
    Schema de resposta da API para Post.

    Utilizado como response_model nos endpoints da API.
    Herda todos os campos de PostInDBBase sem modificações.

    Este schema representa os dados que serão retornados
    ao cliente nas respostas da API.

    Example:
        >>> from uuid import uuid4
        >>> post = Post(id=uuid4(), title="Post", body="Conteúdo")
    """

    pass


class PostInDB(PostInDBBase):
    """
    Schema interno para Post no banco de dados.

    Utilizado internamente para representar dados completos
    do banco de dados. Pode incluir campos adicionais que
    não devem ser expostos na API (como senhas hash, etc.).

    Atualmente idêntico a Post, mas separado para permitir
    extensões futuras sem afetar a API pública.
    """

    pass
