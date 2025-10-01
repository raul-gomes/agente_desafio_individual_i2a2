# tasks/data_reception_task.py

from crewai import Task

def create_data_reception_task(agent, file_path: str):
    """
    Task para que o agente receptor leia e processe o arquivo CSV ou TXT.

    Args:
        agent: instância do agente receptor.
        file_path: caminho do arquivo.

    Returns:
        Task configurada para leitura e análise inicial do arquivo.
    """
    description = f"""
    Leia o arquivo CSV ou TXT no caminho {file_path}.
    Use suas ferramentas para detectar formato e carregar dados.
    """

    expected_output = """
    Relatório articulado informando:

    - Status do carregamento (sucesso, erros)
    - Delimitador e encoding usados
    - Número linhas e colunas
    - Tipos de dados detectados
    - Observações sobre qualidade, valores faltantes, duplicação
    """

    return Task(
        description=description,
        expected_output=expected_output,
        agent=agent,
        verbose=True
    )
