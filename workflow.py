"""
Workflow Orquestrador Atualizado - Sistema EDA Completo
"""

from crewai import Crew, Process
import pandas as pd
import logging



# Importar configurações
from agents.data_description_agent import create_data_description_agent
from agents.data_receiver_agent import create_data_receiver_agent
from config.crew_config import CrewConfig

from tasks.data_description_task import create_data_description_task
from tasks.data_reception_task import create_data_reception_task

logger = logging.getLogger(__name__)

# Instância global da configuração
crew_config = CrewConfig()

def process_csv_data(file_path, delimiter="unknown", encoding="unknown", user_question=None):
    """
    Função principal de orquestração do EDA completo

    Args:
        df: DataFrame com os dados CSV
        data_source: Origem dos dados
        delimiter: Delimitador detectado
        encoding: Codificação detectada  
        user_question: Pergunta específica do usuário (opcional)

    Returns:
        dict: Resultado estruturado com análise completa
    """
    
    try:
        logger.info("=== INICIANDO EDA COMPLETO COM TOOLS ESPECIALIZADAS ===")

        # PASSO 1: Inicializar configuração
        logger.info("🔧 Inicializando configuração...")
        if not crew_config.initialized:
            if not crew_config.initialize():
                return {
                    "success": False,
                    "error": "Falha ao inicializar configuração. Verifique Ollama.",
                    "step": "configuração"
                }

        llm = crew_config.get_llm()
        
        
        if not llm:
            return {
                "success": False,
                "error": "LLM não disponível. Verifique Ollama.",
                "step": "configuração"
            }

        # PASSO 2: Criar agentes especializados com tools
        logger.info("🤖 Criando agentes especializados...")
        
        data_receiver_agent = create_data_receiver_agent(llm)
        data_description_agent = create_data_description_agent(llm)

        logger.info("✅ Agentes criados: Data Receiver (Buffer Bytes), EDA Analyst (Viz+Stats)")

        # PASSO 3: Criar tasks especializadas
        logger.info("📋 Criando tasks especializadas...")
        data_receiver_task = create_data_reception_task(data_receiver_agent, file_path)
        data_description_task = create_data_description_task(data_description_agent)
        
        logger.info("✅ Tasks criadas: Processing + EDA Analysis")

        # PASSO 4: Configurar Crew com processo sequencial
        logger.info("🔗 Configurando Crew...")
        crew = Crew(
            agents=[data_receiver_agent],
            tasks=[data_receiver_task],
            process=Process.sequential,  # Processamento → EDA
            verbose=True,
            memory=True
        )

        logger.info("✅ Crew configurado: Data Processor → EDA Analyst")

        # # PASSO 5: Executar análise completa
        # logger.info("🚀 Executando análise EDA completa...")
        # logger.info(f"📊 Dataset: {df.shape[0]} linhas × {df.shape[1]} colunas")
        # logger.info(f"📁 Fonte: {data_source}")
        # if user_question:
        #     logger.info(f"❓ Pergunta: {user_question}")

        result = crew.kickoff()

        # logger.info("✅ EDA completa finalizada com sucesso!")
        
    

        # PASSO 6: Estruturar resultado final
        return {
            "success": True,
            "report": result,
        }

    except Exception as e:
        error_msg = f"Erro na orquestração EDA: {str(e)}"
        logger.error(error_msg)

        return {
            "success": False,
            "error": error_msg,
            "metadata": {
                "data_shape": 'df.shape if df is not None else None',
                "data_source": 'data_source',
                "user_question": user_question
            }
        }

def get_workflow_status():
    """
    Status do workflow EDA com tools especializadas
    """
    # Inicializar se necessário
    if not crew_config.initialized:
        crew_config.initialize()

    status = crew_config.get_status()

    return {
        "orchestrator_ready": True,
        "crew_config_status": status,
        "available_agents": [
            "Data Processor (CSV Loader + Statistical Analysis)", 
            "EDA Analyst (Visualization + Statistical Analysis)"
        ],
        "available_tasks": ["Data Processing Task", "EDA Analysis Task"],
        "available_tools": ["CSV Loader Tool", "Statistical Analysis Tool", "Data Visualization Tool"],
        "process_type": "Sequential EDA Pipeline",
        "backend_ready": status["initialized"] and status["llm_ready"],
        "supports_user_questions": True
    }

def reset_workflow():
    """
    Reinicia o workflow EDA
    """
    global crew_config
    crew_config.initialized = False
    crew_config.llm = None
    logger.info("Workflow EDA reiniciado")