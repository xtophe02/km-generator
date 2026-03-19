"""File handling module."""
import pandas as pd
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)

class FileHandler:
    @staticmethod
    def read_data_file(file) -> List[Dict]:
        """Read data from uploaded file."""
        try:
            filename = file.name.lower()
            if filename.endswith('.xlsx'):
                df = pd.read_excel(file)
            elif filename.endswith('.csv'):
                df = pd.read_csv(file)
            elif filename.endswith('.json'):
                df = pd.read_json(file)
            else:
                raise ValueError("Unsupported file format")
            
            return df.to_dict('records')
            
        except Exception as e:
            logger.error(f"Error reading file: {e}")
            raise ValueError(f"Error reading file: {str(e)}") 