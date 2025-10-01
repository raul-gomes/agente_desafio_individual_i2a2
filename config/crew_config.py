# config/crew_config.py

from config.ollama_config import OllamaConfig
import logging

logger = logging.getLogger(__name__)
ollama_conf = OllamaConfig()

class CrewConfig:
    def __init__(self):
        self.llm = None
        self.initialized = False

    def initialize(self) -> bool:
        if not ollama_conf.test_connection():
            logger.error("Ollama não conectado")
            return False
        self.llm = ollama_conf.create_llm()
        if not self.llm:
            return False
        self.initialized = True
        return True

    def get_llm(self):
        if not self.initialized:
            self.initialize()
        return self.llm

    def get_status(self):
        return {
            "initialized": self.initialized,
            "llm_ready": self.llm is not None,
            "current_model": ollama_conf.model_name,
            "ollama_connected": ollama_conf.test_connection()
        }
