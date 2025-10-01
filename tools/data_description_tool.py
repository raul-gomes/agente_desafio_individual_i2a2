from crewai.tools import BaseTool

class DataDescriptionTool(BaseTool):
    """
    Tool para realizar análise descritiva estatística de um DataFrame armazenado na memória do agente.

    Função:
        Recupera o DataFrame atualmente armazenado na memória do agente com a chave 'dataset',
        extrai informações como tipos de dados, estatísticas descritivas completas,
        e gera um relatório textual detalhado com resumo estatístico para as colunas numéricas.

    Argumentos de Entrada:
        Nenhum argumento explícito, pois o DataFrame é obtido da memória do agente.

    Retorno:
        str: relatório textual formatado contendo:
             - Tipos de dados por coluna,
             - Estatísticas descritivas (mínimo, máximo, média, mediana, desvio padrão, variância)
             - Estatísticas detalhadas para cada coluna numérica.
    """

    name: str = "DataDescriptionTool"
    description: str = """
    Realiza uma análise descritiva estatística detalhada de um DataFrame armazenado na memória do agente.
    """

    def _run(self):
        dataset = self.memory.get("dataset")
        if dataset is None:
            return "Erro: Nenhum dataset encontrado na memória."

        # Tipos de dados
        dtypes = dataset.dtypes.apply(lambda x: x.name).to_dict()
        
        column_names = list(dataset.columns)

        # Estatísticas descritivas para numéricos e categóricos
        stats = dataset.describe(include='all').to_string()

        # Montagem do relatório textual
        report = f"**Tipos de Dados:**\n{dtypes}\n\n"
        report += f"**Estatísticas Descritivas:**\n{stats}\n\n"

        # Estatísticas detalhadas por coluna numérica
        numeric_cols = dataset.select_dtypes(include='number').columns
        for col in numeric_cols:
            data = dataset[col].dropna()
            report += (
                f"Coluna '{col}':\n"
                f"- Intervalo: {data.min()} a {data.max()}\n"
                f"- Média: {data.mean():.2f}\n"
                f"- Mediana: {data.median():.2f}\n"
                f"- Desvio Padrão: {data.std():.2f}\n"
                f"- Variância: {data.var():.2f}\n\n"
                f"- Colunas: {column_names}\n"
            )

        return report
