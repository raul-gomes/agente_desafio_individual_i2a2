from crewai import Agent
import logging

from tools.data_description_tool import DataDescriptionTool

logger = logging.getLogger(__name__)

class DataDescriptionAgent(Agent):
    def __init__(self, llm):
        description_tool = DataDescriptionTool()
        super().__init__(
            role="Especialista em Análise Descritiva de Dados",
            goal="Fornecer relatório detalhado com a descrição básica do conjunto de dados.",
            backstory="""
            Você é um analista de dados experiente especializado em estatísticas descritivas.
            Produza relatórios técnicos claros e detalhados que descrevam os dados fornecidos.
            """,
            llm=llm,
            tools=[description_tool],
            verbose=True,
            max_iter=5,
            memory=True
        )

    def _run(self):
        # Pega o dataset da memória do agente
        df = self.memory.get("dataset")
        if df is None:
            logger.error("Nenhum dataset encontrado na memória para análise.")
            return "Erro: Nenhum dataset encontrado na memória para análise."

        # Chama a tool de descrição, passando o dataframe
        report = self.tools[0]._run(df)

        return report

def create_data_description_agent(llm):
    return DataDescriptionAgent(llm)
