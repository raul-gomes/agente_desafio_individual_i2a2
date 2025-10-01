from crewai.tools import BaseTool
import pandas as pd
import chardet
import logging

logger = logging.getLogger(__name__)

class ReaderTool(BaseTool):
    """
    Tool para leitura de arquivos CSV e TXT com detecção automática de encoding e delimitador.

    Args:
        file_path (str): caminho completo do arquivo CSV a ser carregado.

    Returns:
        tuple: (mensagem:str, df:pd.DataFrame ou None)
        Mensagem de status e DataFrame carregado (ou None caso falhe).
    """
    name: str = "ReaderTool"
    description: str = "Lê dados a partir de um caminho do arquivo, detecta encoding e delimitador"

    def _run(self, file_path: str):
        try:
            with open(file_path, "rb") as f:
                raw = f.read(10000)
            
            detected = chardet.detect(raw)
            encoding = detected['encoding'] or 'utf-8'

            delimiters = [",", ";", "\t", "|", " "]
            for delim in delimiters:
                try:
                    
                    df = pd.read_csv(file_path, delimiter=delim, encoding=encoding)
                    logger.info(
                        "Dataframe criado com sucesso com delimitador '%s', encoding '%s', primeiras linhas:\n%s",
                        delim, encoding, df.head()
                    )
                    if df.shape[0] > 0 and df.shape[1] > 1:
                        return f"Buffer lido com sucesso usando delimitador '{delim}'", df
                except Exception:
                    continue

            return "Falha ao ler Buffered: delimitador inválido", None

        except Exception as e:
            logger.error(f"Erro na leitura do CSV: {e}")
            return f"Erro na leitura do CSV: {str(e)}", None