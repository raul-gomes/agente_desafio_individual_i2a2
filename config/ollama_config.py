# config/ollama_config.py

import requests
import logging
from langchain_ollama import OllamaLLM  # Conector Ollama para LangChain

logger = logging.getLogger(__name__)

class OllamaConfig:
    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url
        self.model_name = "ollama/llama3.2:3b"  # ou "llama2:latest"

    def test_connection(self) -> bool:
        try:
            r = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return r.status_code == 200
        except:
            return False

    def create_llm(self):
        """
        Retorna uma instância de OllamaLLM para uso no LangChain/CrewAI.
        """
        if not self.test_connection():
            logger.error("Ollama não acessível")
            return None

        llm = OllamaLLM(
            model=self.model_name,
            base_url=self.base_url,
            temperature=0.1
        )
        logger.info(f"LLM criado: model={self.model_name}")
        return llm
