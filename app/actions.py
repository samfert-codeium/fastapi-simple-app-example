"""
Módulo de ações CRUD (Create, Read, Update, Delete).

Este módulo implementa o padrão Repository para operações de banco de dados,
fornecendo uma classe base genérica (BaseActions) que pode ser estendida
para diferentes modelos.

O padrão utilizado permite:
    - Reutilização de código CRUD entre diferentes modelos
    - Type hints genéricos para melhor suporte de IDE
    - Separação clara entre lógica de negócio e acesso a dados

Example:
    >>> from app.actions import post
    >>> from app.schemas import PostCreate
    >>> new_post = PostCreate(title="Título", body="Conteúdo")
    >>> created = post.create(db=session, obj_in=new_post)
"""

from typing import Any, Dict, Generic, List, Optional, Type, TypeVar, Union

from fastapi.encoders import jsonable_encoder
from pydantic import UUID4, BaseModel
from sqlalchemy.orm import Session

from . import schemas
from .db import Base
from .models import Post

# Tipos genéricos para tipagem forte das classes de ações
# ModelType: Tipo do modelo SQLAlchemy (deve herdar de Base)
ModelType = TypeVar("ModelType", bound=Base)
# CreateSchemaType: Tipo do schema Pydantic para criação
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
# UpdateSchemaType: Tipo do schema Pydantic para atualização
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)


class BaseActions(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    """
    Classe base genérica para operações CRUD.

    Esta classe fornece implementações padrão para operações comuns de
    banco de dados (Create, Read, Update, Delete) que podem ser herdadas
    e customizadas por classes específicas de cada modelo.

    A classe utiliza Generics do Python para fornecer tipagem forte,
    permitindo que IDEs e ferramentas de análise estática entendam
    os tipos corretos de entrada e saída.

    Type Parameters:
        ModelType: O modelo SQLAlchemy associado a esta classe de ações
        CreateSchemaType: O schema Pydantic usado para criação de objetos
        UpdateSchemaType: O schema Pydantic usado para atualização de objetos

    Attributes:
        model: A classe do modelo SQLAlchemy para operações de banco de dados

    Example:
        >>> class UserActions(BaseActions[User, UserCreate, UserUpdate]):
        ...     pass
        >>> user_actions = UserActions(User)
    """

    def __init__(self, model: Type[ModelType]) -> None:
        """
        Inicializa a classe de ações com o modelo SQLAlchemy.

        Args:
            model: A classe do modelo SQLAlchemy que será utilizada
                para todas as operações de banco de dados desta instância.

        Example:
            >>> post_actions = BaseActions(Post)
        """
        self.model = model

    def get_all(
        self, db: Session, *, skip: int = 0, limit: int = 100
    ) -> List[ModelType]:
        """
        Recupera uma lista de objetos do banco de dados com paginação.

        Args:
            db: Sessão do SQLAlchemy para acesso ao banco de dados
            skip: Número de registros a pular (offset para paginação). Default: 0
            limit: Número máximo de registros a retornar. Default: 100

        Returns:
            List[ModelType]: Lista de objetos do modelo encontrados

        Example:
            >>> posts = post_actions.get_all(db, skip=0, limit=10)
            >>> len(posts)
            10
        """
        return db.query(self.model).offset(skip).limit(limit).all()

    def get(self, db: Session, id: UUID4) -> Optional[ModelType]:
        """
        Recupera um único objeto pelo seu ID.

        Args:
            db: Sessão do SQLAlchemy para acesso ao banco de dados
            id: UUID do objeto a ser recuperado

        Returns:
            Optional[ModelType]: O objeto encontrado ou None se não existir

        Example:
            >>> post = post_actions.get(db, id=some_uuid)
            >>> if post:
            ...     print(post.title)
        """
        return db.query(self.model).filter(self.model.id == id).first()

    def create(self, db: Session, *, obj_in: CreateSchemaType) -> ModelType:
        """
        Cria um novo objeto no banco de dados.

        O objeto Pydantic de entrada é convertido para um dicionário JSON-compatível,
        que é então usado para instanciar o modelo SQLAlchemy.

        Args:
            db: Sessão do SQLAlchemy para acesso ao banco de dados
            obj_in: Schema Pydantic com os dados para criação do objeto

        Returns:
            ModelType: O objeto criado com ID gerado pelo banco de dados

        Example:
            >>> new_post = PostCreate(title="Título", body="Conteúdo")
            >>> created = post_actions.create(db, obj_in=new_post)
            >>> print(created.id)  # UUID gerado automaticamente
        """
        # Converte o schema Pydantic para dicionário JSON-compatível
        obj_in_data = jsonable_encoder(obj_in)

        # Cria instância do modelo SQLAlchemy com os dados
        db_obj = self.model(**obj_in_data)  # type: ignore

        # Adiciona à sessão, commita e atualiza o objeto com dados do banco
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def update(
        self,
        db: Session,
        *,
        db_obj: ModelType,
        obj_in: Union[UpdateSchemaType, Dict[str, Any]]
    ) -> ModelType:
        """
        Atualiza um objeto existente no banco de dados.

        Suporta atualização parcial - apenas os campos fornecidos em obj_in
        serão atualizados. Aceita tanto um schema Pydantic quanto um dicionário.

        Args:
            db: Sessão do SQLAlchemy para acesso ao banco de dados
            db_obj: O objeto existente do banco de dados a ser atualizado
            obj_in: Schema Pydantic ou dicionário com os campos a atualizar

        Returns:
            ModelType: O objeto atualizado

        Example:
            >>> existing_post = post_actions.get(db, id=some_uuid)
            >>> update_data = PostUpdate(title="Novo Título")
            >>> updated = post_actions.update(db, db_obj=existing_post, obj_in=update_data)
        """
        # Converte o objeto do banco para dicionário para iterar sobre campos
        obj_data = jsonable_encoder(db_obj)

        # Extrai os dados de atualização do schema ou usa o dicionário diretamente
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            # exclude_unset=True garante que apenas campos explicitamente definidos sejam incluídos
            update_data = obj_in.dict(exclude_unset=True)

        # Atualiza apenas os campos que existem tanto no objeto quanto nos dados de atualização
        for field in obj_data:
            if field in update_data:
                setattr(db_obj, field, update_data[field])

        # Persiste as alterações no banco de dados
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def remove(self, db: Session, *, id: UUID4) -> ModelType:
        """
        Remove um objeto do banco de dados pelo seu ID.

        Args:
            db: Sessão do SQLAlchemy para acesso ao banco de dados
            id: UUID do objeto a ser removido

        Returns:
            ModelType: O objeto que foi removido (antes da deleção)

        Example:
            >>> deleted_post = post_actions.remove(db, id=some_uuid)
            >>> print(f"Post '{deleted_post.title}' foi removido")

        Note:
            O objeto retornado não existe mais no banco de dados após esta operação.
        """
        # Recupera o objeto pelo ID
        obj = db.query(self.model).get(id)

        # Remove o objeto e commita a transação
        db.delete(obj)
        db.commit()
        return obj


class PostActions(BaseActions[Post, schemas.PostCreate, schemas.PostUpdate]):
    """
    Classe de ações específica para o modelo Post.

    Herda todas as operações CRUD de BaseActions, tipada especificamente
    para o modelo Post e seus schemas correspondentes.

    Esta classe pode ser estendida com métodos específicos para posts,
    como busca por título, filtragem por data, etc.

    Example:
        >>> from app.actions import post
        >>> all_posts = post.get_all(db)
        >>> single_post = post.get(db, id=some_uuid)
    """

    pass


# Instância global para uso nos endpoints da API
# Permite acesso direto às operações CRUD de posts
post: PostActions = PostActions(Post)
