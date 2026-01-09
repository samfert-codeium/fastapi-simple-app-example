"""
Módulo de testes da aplicação.

Este módulo contém os testes unitários e de integração para a aplicação
FastAPI. Os testes são executados usando pytest.

Para executar os testes:
    ```bash
    pytest tests/
    ```

Para executar com cobertura de código:
    ```bash
    pytest tests/ --cov=app
    ```

Example:
    >>> pytest tests/test_app.py -v
    tests/test_app.py::test_version PASSED
"""

from app import __version__


def test_version() -> None:
    """
    Testa se a versão da aplicação está correta.

    Verifica se a variável __version__ do pacote app corresponde
    à versão esperada (0.1.0). Este teste garante que a versão
    seja atualizada corretamente quando necessário.

    Raises:
        AssertionError: Se a versão não corresponder a '0.1.0'

    Example:
        >>> from app import __version__
        >>> assert __version__ == '0.1.0'
    """
    assert __version__ == '0.1.0'
