"""
Módulo de configuração da aplicação.

Este módulo define as configurações da aplicação usando Pydantic BaseSettings,
que permite carregar valores de variáveis de ambiente automaticamente.

As configurações incluem credenciais do PostgreSQL e a URI de conexão
com o banco de dados, que é construída automaticamente a partir das
credenciais individuais.

Example:
    As variáveis de ambiente podem ser definidas no sistema ou em um arquivo .env:

    ```
    POSTGRES_SERVER=localhost
    POSTGRES_USER=postgres
    POSTGRES_PASSWORD=password
    POSTGRES_DB=app
    ```
"""

from typing import Any, Dict, Optional

from pydantic import BaseSettings, PostgresDsn, validator


class Settings(BaseSettings):
    """
    Classe de configurações da aplicação.

    Esta classe utiliza Pydantic BaseSettings para carregar configurações
    de variáveis de ambiente. Todas as variáveis são case-sensitive.

    Attributes:
        POSTGRES_SERVER: Endereço do servidor PostgreSQL (ex: 'localhost' ou 'db')
        POSTGRES_USER: Nome de usuário para conexão com o PostgreSQL
        POSTGRES_PASSWORD: Senha para conexão com o PostgreSQL
        POSTGRES_DB: Nome do banco de dados PostgreSQL
        SQLALCHEMY_DATABASE_URI: URI completa de conexão com o banco de dados.
            Se não fornecida, é construída automaticamente a partir das outras variáveis.

    Example:
        >>> from app.config import settings
        >>> print(settings.POSTGRES_SERVER)
        'localhost'
    """

    POSTGRES_SERVER: str
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str

    SQLALCHEMY_DATABASE_URI: Optional[PostgresDsn] = None

    @validator("SQLALCHEMY_DATABASE_URI", pre=True)
    def assemble_db_connection(cls, v: Optional[str], values: Dict[str, Any]) -> Any:
        """
        Valida e constrói a URI de conexão com o banco de dados.

        Este validador é executado antes da validação padrão do Pydantic.
        Se uma URI já foi fornecida como string, ela é retornada diretamente.
        Caso contrário, a URI é construída a partir das credenciais individuais.

        Args:
            v: Valor atual do campo SQLALCHEMY_DATABASE_URI (pode ser None ou string)
            values: Dicionário com os valores dos outros campos já validados

        Returns:
            Any: A URI de conexão com o banco de dados no formato PostgresDsn

        Example:
            URI gerada: postgresql://postgres:password@localhost/app
        """
        if isinstance(v, str):
            return v

        # Constrói a URI PostgreSQL a partir das credenciais individuais
        return PostgresDsn.build(
            scheme="postgresql",
            user=values.get("POSTGRES_USER"),
            password=values.get("POSTGRES_PASSWORD"),
            host=values.get("POSTGRES_SERVER"),
            path=f"/{values.get('POSTGRES_DB') or ''}",
        )

    class Config:
        """
        Configurações internas do Pydantic BaseSettings.

        Attributes:
            case_sensitive: Define que os nomes das variáveis de ambiente
                são case-sensitive (POSTGRES_SERVER != postgres_server)
        """

        case_sensitive = True

        # Se você deseja ler variáveis de ambiente de um arquivo .env,
        # descomente a linha abaixo e crie o arquivo .env na raiz do projeto.
        # env_file = ".env"


# Instância global das configurações, carregada automaticamente das variáveis de ambiente
settings: Settings = Settings()
