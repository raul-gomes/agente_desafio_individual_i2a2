
from crewai import Task

def create_data_description_task(agent):
    description = """
    Analise o DataFrame fornecido e gere um relatório detalhado contendo:
    - Nome das colunas
    - Tipos de dados (numéricos, categóricos)
    - Distribuição geral das variáveis
    - Intervalos, tendências centrais (média, mediana)
    - Variabilidade das variáveis (desvio padrão, variância)
    """

    expected = """
    Relatório textual abrangente da descrição dos dados conforme solicitado.
    """

    return Task(
        description=description,
        expected_output=expected,
        agent=agent
    )