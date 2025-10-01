import pandas as pd
import numpy as np
from io import StringIO
import chardet
import logging
from typing import Tuple, Optional, Dict, Any, Union
from dataclasses import dataclass
import tempfile
import os

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class ProcessingResult:
    """Standardized result structure for CSV processing"""
    success: bool
    data: Optional[pd.DataFrame] = None
    error_message: Optional[str] = None
    metadata: Dict[str, Any] = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}

class CSVProcessor:
    """Main CSV processing class with robust parsing capabilities"""

    # Supported delimiters in order of preference
    DELIMITERS = [',', ';', '	', '|', ':']

    # Supported encodings in order of preference
    ENCODINGS = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252', 'utf-16']

    # Maximum file size (100MB)
    MAX_FILE_SIZE = 100 * 1024 * 1024

    def __init__(self):
        self.logger = logger

    def detect_encoding(self, raw_bytes: bytes) -> str:
        """Detect file encoding using chardet"""
        try:
            result = chardet.detect(raw_bytes)
            encoding = result.get('encoding', 'utf-8')
            confidence = result.get('confidence', 0)

            self.logger.info(f"Detected encoding: {encoding} (confidence: {confidence:.2f})")

            # If confidence is too low, default to utf-8
            if confidence < 0.5:
                self.logger.warning(f"Low confidence encoding detection, using utf-8")
                return 'utf-8'

            return encoding
        except Exception as e:
            self.logger.error(f"Encoding detection failed: {e}")
            return 'utf-8'

    def validate_dataframe(self, df: pd.DataFrame) -> Tuple[bool, str]:
        """Validate if DataFrame is properly parsed"""
        try:
            # Check basic structure
            if df.empty:
                return False, "DataFrame está vazio"

            if df.shape[0] == 0:
                return False, "Nenhuma linha de dados encontrada"

            if df.shape[1] == 0:
                return False, "Nenhuma coluna encontrada"

            # Check for single giant column (wrong delimiter)
            if df.shape[1] == 1:
                first_col = df.columns[0]
                # Check if there are potential delimiters in the column name or data
                potential_delims = [';', '	', '|', ':']
                if any(delim in first_col for delim in potential_delims):
                    return False, "Possível delimitador incorreto detectado"

                # Check first few values for delimiters
                sample_values = df.iloc[:5, 0].astype(str)
                if any(any(delim in val for delim in potential_delims) for val in sample_values):
                    return False, "Possível delimitador incorreto detectado nos dados"

            # Check for reasonable column names
            unnamed_cols = [col for col in df.columns if str(col).startswith('Unnamed')]
            if len(unnamed_cols) > len(df.columns) * 0.5:
                return False, "Muitas colunas sem nome detectadas"

            return True, "DataFrame válido"

        except Exception as e:
            return False, f"Erro na validação: {str(e)}"

    def try_parse_csv(self, data_source: Union[StringIO, bytes, str], is_file: bool = True) -> ProcessingResult:
        """Try to parse CSV with different delimiters and encodings"""

        best_result = None
        best_score = 0
        attempts = []

        # Prepare data source for different encodings if it's bytes
        if isinstance(data_source, bytes):
            detected_encoding = self.detect_encoding(data_source)
            # Try detected encoding first, then fallback to others
            encodings_to_try = [detected_encoding] + [enc for enc in self.ENCODINGS if enc != detected_encoding]
        else:
            encodings_to_try = self.ENCODINGS

        for delimiter in self.DELIMITERS:
            for encoding in encodings_to_try:
                try:
                    # Prepare data for pandas
                    if isinstance(data_source, bytes):
                        text_data = data_source.decode(encoding)
                        data_io = StringIO(text_data)
                    elif isinstance(data_source, str):
                        data_io = StringIO(data_source)
                    else:
                        # File-like object
                        data_source.seek(0)
                        if is_file:
                            data_io = data_source
                        else:
                            data_io = StringIO(data_source.read())

                    # Try to read CSV
                    df = pd.read_csv(data_io, delimiter=delimiter, encoding=encoding if is_file else None)

                    # Validate the result
                    is_valid, validation_msg = self.validate_dataframe(df)

                    if is_valid:
                        # Calculate score based on data quality
                        score = self.calculate_parsing_score(df)

                        attempts.append({
                            'delimiter': delimiter,
                            'encoding': encoding,
                            'score': score,
                            'shape': df.shape,
                            'columns': len(df.columns),
                            'validation': validation_msg
                        })

                        if score > best_score:
                            best_score = score
                            best_result = ProcessingResult(
                                success=True,
                                data=df,
                                metadata={
                                    'delimiter': delimiter,
                                    'encoding': encoding,
                                    'score': score,
                                    'shape': df.shape,
                                    'columns': list(df.columns),
                                    'data_types': df.dtypes.to_dict(),
                                    'memory_usage_mb': df.memory_usage(deep=True).sum() / 1024 / 1024,
                                    'attempts': len(attempts)
                                }
                            )

                except Exception as e:
                    attempts.append({
                        'delimiter': delimiter,
                        'encoding': encoding,
                        'error': str(e),
                        'score': 0
                    })
                    continue

        if best_result:
            self.logger.info(f"Successfully parsed CSV: {best_result.metadata['shape']} with delimiter '{best_result.metadata['delimiter']}'")
            return best_result
        else:
            error_msg = f"Não foi possível processar o CSV. Tentativas: {len(attempts)}"
            if attempts:
                error_msg += f". Última tentativa: {attempts[-1].get('error', 'Erro desconhecido')}"

            return ProcessingResult(
                success=False,
                error_message=error_msg,
                metadata={'attempts': attempts}
            )

    def calculate_parsing_score(self, df: pd.DataFrame) -> float:
        """Calculate a score to determine the best parsing result"""
        score = 0.0

        # Base score for successful parsing
        score += 10.0

        # Bonus for reasonable number of columns (not too few, not too many)
        cols = df.shape[1]
        if 2 <= cols <= 50:
            score += 20.0
        elif cols > 50:
            score += 10.0  # Still good, but might be over-split
        else:
            score += 5.0   # Single column might be wrong delimiter

        # Bonus for multiple rows
        rows = df.shape[0]
        if rows > 1:
            score += 15.0
        if rows > 10:
            score += 10.0
        if rows > 100:
            score += 5.0

        # Penalty for too many null values (might indicate wrong parsing)
        null_percentage = df.isnull().sum().sum() / (df.shape[0] * df.shape[1])
        if null_percentage < 0.1:
            score += 15.0
        elif null_percentage < 0.3:
            score += 5.0
        else:
            score -= 10.0

        # Bonus for named columns (not Unnamed)
        unnamed_cols = [col for col in df.columns if str(col).startswith('Unnamed')]
        named_ratio = (len(df.columns) - len(unnamed_cols)) / len(df.columns)
        score += named_ratio * 10.0

        # Bonus for data type variety (indicates proper parsing)
        unique_dtypes = len(df.dtypes.unique())
        score += unique_dtypes * 2.0

        return score

    def process_uploaded_file(self, uploaded_file) -> ProcessingResult:
        """Process an uploaded file from Streamlit file_uploader"""
        try:
            # Check file size
            if hasattr(uploaded_file, 'size') and uploaded_file.size > self.MAX_FILE_SIZE:
                return ProcessingResult(
                    success=False,
                    error_message=f"Arquivo muito grande ({uploaded_file.size / 1024 / 1024:.1f}MB). Máximo: {self.MAX_FILE_SIZE / 1024 / 1024:.0f}MB"
                )

            # Read file content
            uploaded_file.seek(0)
            file_bytes = uploaded_file.read()
            uploaded_file.seek(0)

            # Process the file
            result = self.try_parse_csv(file_bytes, is_file=True)

            if result.success:
                result.metadata['source'] = f"Arquivo: {uploaded_file.name}"
                result.metadata['file_size_mb'] = len(file_bytes) / 1024 / 1024

            return result

        except Exception as e:
            self.logger.error(f"Error processing uploaded file: {e}")
            return ProcessingResult(
                success=False,
                error_message=f"Erro ao processar arquivo: {str(e)}"
            )

    def process_pasted_text(self, csv_text: str) -> ProcessingResult:
        """Process CSV text pasted by user"""
        try:
            if not csv_text or not csv_text.strip():
                return ProcessingResult(
                    success=False,
                    error_message="Texto CSV está vazio"
                )

            # Clean up the text
            csv_text = csv_text.strip()

            # Process the text
            result = self.try_parse_csv(csv_text, is_file=False)

            if result.success:
                result.metadata['source'] = "Dados colados"
                result.metadata['text_length'] = len(csv_text)

            return result

        except Exception as e:
            self.logger.error(f"Error processing pasted text: {e}")
            return ProcessingResult(
                success=False,
                error_message=f"Erro ao processar texto: {str(e)}"
            )

# Global processor instance
csv_processor = CSVProcessor()

# Convenience functions for easy use
def process_file(uploaded_file) -> ProcessingResult:
    """Process an uploaded file"""
    return csv_processor.process_uploaded_file(uploaded_file)

def process_text(csv_text: str) -> ProcessingResult:
    """Process pasted CSV text"""
    return csv_processor.process_pasted_text(csv_text)