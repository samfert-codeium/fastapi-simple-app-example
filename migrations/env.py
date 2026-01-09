"""
Módulo de configuração do ambiente Alembic para migrações.

Este módulo é executado pelo Alembic quando migrações são aplicadas.
Ele configura a conexão com o banco de dados e executa as migrações
tanto em modo offline quanto online.

O modo offline gera scripts SQL sem conectar ao banco de dados,
enquanto o modo online aplica as migrações diretamente no banco.

Usage:
    Para gerar uma nova migração:
    ```bash
    alembic revision --autogenerate -m "descrição da migração"
    ```

    Para aplicar migrações:
    ```bash
    alembic upgrade head
    ```

    Para reverter migrações:
    ```bash
    alembic downgrade -1
    ```
"""

from logging.config import fileConfig
from typing import Optional

from sqlalchemy import engine_from_config, pool
from sqlalchemy.engine import Engine

from alembic import context
from alembic.config import Config

# Objeto de configuração do Alembic que fornece acesso aos valores
# definidos no arquivo alembic.ini
config: Config = context.config

# Configura os loggers do Python usando o arquivo de configuração do Alembic
# Isso permite que mensagens de log sejam exibidas durante as migrações
fileConfig(config.config_file_name)

# Importa Base para obter os metadados de todos os modelos registrados
# Isso é necessário para o suporte a 'autogenerate' do Alembic
from app.db import Base  # noqa: E402

# Metadados dos modelos SQLAlchemy para geração automática de migrações
# O Alembic compara esses metadados com o estado atual do banco de dados
target_metadata = Base.metadata


def get_url() -> str:
    """
    Constrói a URL de conexão com o banco de dados PostgreSQL.

    Obtém as credenciais das configurações da aplicação e monta
    a string de conexão no formato esperado pelo SQLAlchemy.

    Returns:
        str: URL de conexão no formato postgresql://user:password@server/db

    Example:
        >>> url = get_url()
        >>> print(url)
        'postgresql://postgres:password@localhost/app'
    """
    from app.config import settings

    # Extrai as credenciais das configurações
    user: str = settings.POSTGRES_USER
    password: str = settings.POSTGRES_PASSWORD
    server: str = settings.POSTGRES_SERVER
    db: str = settings.POSTGRES_DB

    # Monta e retorna a URL de conexão
    return f"postgresql://{user}:{password}@{server}/{db}"


def run_migrations_offline() -> None:
    """
    Executa migrações em modo 'offline'.

    No modo offline, o Alembic gera scripts SQL sem conectar ao banco
    de dados. Isso é útil para:
    - Gerar scripts SQL para revisão antes da aplicação
    - Ambientes onde não há acesso direto ao banco de dados
    - Geração de scripts para aplicação manual por DBAs

    O contexto é configurado apenas com a URL, sem criar um Engine.
    As chamadas a context.execute() emitem SQL para a saída do script.

    Note:
        literal_binds=True faz com que os valores sejam renderizados
        diretamente no SQL ao invés de usar placeholders.
    """
    url: str = get_url()

    # Configura o contexto do Alembic para modo offline
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    # Executa as migrações dentro de uma transação
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """
    Executa migrações em modo 'online'.

    No modo online, o Alembic cria uma conexão real com o banco de dados
    e aplica as migrações diretamente. Este é o modo padrão e mais comum
    de executar migrações.

    O processo:
    1. Obtém a configuração da seção do alembic.ini
    2. Substitui a URL do banco de dados pela URL dinâmica
    3. Cria um Engine com pool NullPool (sem pooling de conexões)
    4. Conecta ao banco e executa as migrações em uma transação

    Note:
        NullPool é usado para garantir que a conexão seja fechada
        imediatamente após o uso, evitando problemas com conexões
        pendentes após a migração.
    """
    # Obtém a configuração do arquivo alembic.ini
    configuration: Optional[dict] = config.get_section(config.config_ini_section)

    # Substitui a URL estática pela URL dinâmica das configurações
    configuration["sqlalchemy.url"] = get_url()

    # Cria o Engine a partir da configuração
    # NullPool garante que conexões não fiquem abertas após a migração
    connectable: Engine = engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    # Conecta ao banco e executa as migrações
    with connectable.connect() as connection:
        # Configura o contexto com a conexão ativa
        context.configure(
            connection=connection,
            target_metadata=target_metadata
        )

        # Executa as migrações dentro de uma transação
        with context.begin_transaction():
            context.run_migrations()


# Ponto de entrada: determina qual modo de migração usar
# O modo é determinado pela flag --sql na linha de comando do Alembic
if context.is_offline_mode():
    # Modo offline: gera scripts SQL sem conectar ao banco
    run_migrations_offline()
else:
    # Modo online: aplica migrações diretamente no banco
    run_migrations_online()
