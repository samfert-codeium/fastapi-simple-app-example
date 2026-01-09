"""
Módulo principal da aplicação FastAPI.

Este módulo define a aplicação FastAPI e todos os endpoints da API REST.
A aplicação fornece uma API CRUD completa para gerenciamento de posts.

Endpoints disponíveis:
    - GET /: Endpoint de health check / boas-vindas
    - GET /posts: Lista todos os posts com paginação
    - POST /posts: Cria um novo post
    - GET /posts/{id}: Recupera um post específico por ID
    - PUT /posts/{id}: Atualiza um post existente
    - DELETE /posts/{id}: Remove um post

A aplicação utiliza:
    - FastAPI para o framework web e documentação automática
    - SQLAlchemy para persistência de dados
    - Pydantic para validação de entrada/saída
    - Dependency Injection para gerenciamento de sessões do banco

Example:
    Para executar a aplicação:

    ```bash
    uvicorn app.main:app --reload
    ```

    A documentação interativa estará disponível em:
    - Swagger UI: http://localhost:8000/docs
    - ReDoc: http://localhost:8000/redoc
"""

from typing import Dict, Generator, List

from fastapi import Depends, FastAPI, HTTPException
from pydantic import UUID4
from sqlalchemy.orm import Session
from starlette.status import HTTP_201_CREATED, HTTP_404_NOT_FOUND

from . import actions, schemas
from .db.session import SessionLocal

# Nota: Para criar tabelas automaticamente sem usar migrações Alembic,
# descomente a linha abaixo. Recomendado apenas para desenvolvimento.
# from .db.session import engine
# from . import models
# models.Base.metadata.create_all(bind=engine)

# Instância principal da aplicação FastAPI
app: FastAPI = FastAPI(
    title="FastAPI Simple App",
    description="Uma API REST simples para gerenciamento de posts",
    version="0.1.0",
)


def get_db() -> Generator[Session, None, None]:
    """
    Dependency que fornece uma sessão do banco de dados.

    Esta função é um generator que cria uma nova sessão do SQLAlchemy
    para cada requisição e garante que ela seja fechada após o uso,
    mesmo em caso de exceções.

    Yields:
        Session: Uma sessão do SQLAlchemy para interação com o banco de dados

    Example:
        >>> @app.get("/example")
        >>> def example_endpoint(db: Session = Depends(get_db)):
        ...     # db está disponível aqui
        ...     pass

    Note:
        O bloco finally garante que a sessão seja sempre fechada,
        liberando a conexão de volta para o pool.
    """
    try:
        # Cria uma nova sessão do banco de dados
        db = SessionLocal()
        yield db
    finally:
        # Garante que a sessão seja fechada após o uso
        db.close()


@app.get("/")
def index() -> Dict[str, str]:
    """
    Endpoint raiz / health check.

    Retorna uma mensagem simples de boas-vindas. Útil para verificar
    se a API está funcionando corretamente.

    Returns:
        Dict[str, str]: Dicionário com mensagem de boas-vindas

    Example:
        >>> response = client.get("/")
        >>> response.json()
        {'message': 'Hello world!'}
    """
    return {"message": "Hello world!"}


@app.get("/posts", response_model=List[schemas.Post], tags=["posts"])
def list_posts(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
) -> List[schemas.Post]:
    """
    Lista todos os posts com suporte a paginação.

    Recupera uma lista de posts do banco de dados, com opções
    de paginação através dos parâmetros skip e limit.

    Args:
        db: Sessão do banco de dados (injetada automaticamente)
        skip: Número de registros a pular (offset). Default: 0
        limit: Número máximo de registros a retornar. Default: 100

    Returns:
        List[schemas.Post]: Lista de posts encontrados

    Example:
        GET /posts?skip=0&limit=10

        Response:
        [
            {"id": "uuid", "title": "Post 1", "body": "Conteúdo..."},
            {"id": "uuid", "title": "Post 2", "body": "Conteúdo..."}
        ]
    """
    posts = actions.post.get_all(db=db, skip=skip, limit=limit)
    return posts


@app.post(
    "/posts",
    response_model=schemas.Post,
    status_code=HTTP_201_CREATED,
    tags=["posts"]
)
def create_post(
    *,
    db: Session = Depends(get_db),
    post_in: schemas.PostCreate
) -> schemas.Post:
    """
    Cria um novo post.

    Recebe os dados do post no corpo da requisição e cria um novo
    registro no banco de dados. O ID é gerado automaticamente como UUID.

    Args:
        db: Sessão do banco de dados (injetada automaticamente)
        post_in: Dados do post a ser criado (título e corpo obrigatórios)

    Returns:
        schemas.Post: O post criado com seu ID gerado

    Raises:
        HTTPException 422: Se os dados de entrada forem inválidos

    Example:
        POST /posts
        Body: {"title": "Meu Post", "body": "Conteúdo do post"}

        Response (201 Created):
        {"id": "uuid-gerado", "title": "Meu Post", "body": "Conteúdo do post"}
    """
    post = actions.post.create(db=db, obj_in=post_in)
    return post


@app.put(
    "/posts/{id}",
    response_model=schemas.Post,
    responses={HTTP_404_NOT_FOUND: {"model": schemas.HTTPError}},
    tags=["posts"],
)
def update_post(
    *,
    db: Session = Depends(get_db),
    id: UUID4,
    post_in: schemas.PostUpdate,
) -> schemas.Post:
    """
    Atualiza um post existente.

    Atualiza os campos de um post identificado pelo ID. Suporta
    atualização parcial - apenas os campos fornecidos serão atualizados.

    Args:
        db: Sessão do banco de dados (injetada automaticamente)
        id: UUID do post a ser atualizado
        post_in: Dados para atualização (campos opcionais)

    Returns:
        schemas.Post: O post atualizado

    Raises:
        HTTPException 404: Se o post não for encontrado
        HTTPException 422: Se os dados de entrada forem inválidos

    Example:
        PUT /posts/123e4567-e89b-12d3-a456-426614174000
        Body: {"title": "Título Atualizado"}

        Response (200 OK):
        {"id": "123e4567-...", "title": "Título Atualizado", "body": "..."}
    """
    # Verifica se o post existe antes de tentar atualizar
    post = actions.post.get(db=db, id=id)
    if not post:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="Post not found")

    # Atualiza o post com os novos dados
    post = actions.post.update(db=db, db_obj=post, obj_in=post_in)
    return post


@app.get(
    "/posts/{id}",
    response_model=schemas.Post,
    responses={HTTP_404_NOT_FOUND: {"model": schemas.HTTPError}},
    tags=["posts"],
)
def get_post(*, db: Session = Depends(get_db), id: UUID4) -> schemas.Post:
    """
    Recupera um post específico pelo ID.

    Busca e retorna um único post identificado pelo seu UUID.

    Args:
        db: Sessão do banco de dados (injetada automaticamente)
        id: UUID do post a ser recuperado

    Returns:
        schemas.Post: O post encontrado

    Raises:
        HTTPException 404: Se o post não for encontrado

    Example:
        GET /posts/123e4567-e89b-12d3-a456-426614174000

        Response (200 OK):
        {"id": "123e4567-...", "title": "Meu Post", "body": "Conteúdo..."}
    """
    post = actions.post.get(db=db, id=id)
    if not post:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="Post not found")
    return post


@app.delete(
    "/posts/{id}",
    response_model=schemas.Post,
    responses={HTTP_404_NOT_FOUND: {"model": schemas.HTTPError}},
    tags=["posts"],
)
def delete_post(*, db: Session = Depends(get_db), id: UUID4) -> schemas.Post:
    """
    Remove um post pelo ID.

    Deleta permanentemente um post do banco de dados.
    Retorna os dados do post removido para confirmação.

    Args:
        db: Sessão do banco de dados (injetada automaticamente)
        id: UUID do post a ser removido

    Returns:
        schemas.Post: O post que foi removido

    Raises:
        HTTPException 404: Se o post não for encontrado

    Example:
        DELETE /posts/123e4567-e89b-12d3-a456-426614174000

        Response (200 OK):
        {"id": "123e4567-...", "title": "Post Removido", "body": "..."}

    Warning:
        Esta operação é irreversível. O post será permanentemente
        removido do banco de dados.
    """
    # Verifica se o post existe antes de tentar remover
    post = actions.post.get(db=db, id=id)
    if not post:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="Post not found")

    # Remove o post do banco de dados
    post = actions.post.remove(db=db, id=id)
    return post
