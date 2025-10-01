from crewai import Agent

import logging

from tools.reader_tool import ReaderTool

logger = logging.getLogger(__name__)

class DataReceiverAgent(Agent):
    def __init__(self, llm):
        reader_tool = ReaderTool()
        super().__init__(
            role="Especialista em Leitura e Validação de Arquivos CSV e TXT",
            goal="Receber o caminho do arquivo, detectar encoding e delimitador, e fornecer dados prontos para análise.",
            backstory="""
            Você é um agente especializado em receber arquivos bytes de arquivo. Você dispõe de uma ferramenta ReaderTool.
            Seu objetivo é analisar o caminho do arquivo, usar ReaderTool para ler o arquivo e reportar resultados.
            """,
            llm=llm,
            tools=[reader_tool],
            verbose=True,
            allow_delegation=True,
            max_iter=3,
            memory=True
        )

    def _run(self, file_path: str):
        # Executa a tool de leitura
        message, df = self.tools[0]._run(file_path)
        
        logger.info(f"Leitura do arquivo concluída. Mensagem: {message}")

        if df is not None:
            # Armazena o DataFrame na memória do agente com chave 'dataset'
            self.memory.set("dataset", df)
            logger.info("Dataframe armazenado na memória do agente.")
        else:
            logger.warning("Erro na leitura do arquivo: DataFrame não carregado.")

        return message

def create_data_receiver_agent(llm):
    return DataReceiverAgent(llm)
