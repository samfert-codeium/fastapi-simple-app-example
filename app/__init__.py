"""
FastAPI Simple App Example.

Este pacote contém uma aplicação FastAPI de exemplo que demonstra
uma estrutura básica de API REST com operações CRUD para posts.

A aplicação utiliza:
    - FastAPI para o framework web
    - SQLAlchemy para ORM e interação com banco de dados
    - Pydantic para validação de dados
    - PostgreSQL como banco de dados
    - Alembic para migrações de banco de dados

Modules:
    config: Configurações da aplicação usando variáveis de ambiente
    models: Modelos SQLAlchemy para o banco de dados
    schemas: Schemas Pydantic para validação de entrada/saída
    actions: Operações CRUD genéricas e específicas
    main: Endpoints da API FastAPI
    db: Configuração de conexão com o banco de dados
"""

__version__: str = "0.1.0"
