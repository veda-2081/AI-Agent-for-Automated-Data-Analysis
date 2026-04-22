import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Any

class DataTransformer:
    def analyze_data_quality(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Comprehensive data quality report"""
        report = {
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "missing_total": int(df.isnull().sum().sum()),
            "duplicates": int(df.duplicated().sum())
        }
        return report

    def auto_clean(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, List[Dict]]:
        """Automatic data cleaning with audit trail"""
        log = []
        df_clean = df.copy()
        
        # Remove duplicate rows
        if df_clean.duplicated().sum() > 0:
            df_clean = df_clean.drop_duplicates()
            log.append({"action": "remove_duplicates", "count": int(df_clean.duplicated().sum())})
        
        # Fill missing values
        for col in df_clean.columns:
            missing = df_clean[col].isnull().sum()
            if missing > 0:
                if df_clean[col].dtype in ['int64', 'float64']:
                    fill_val = df_clean[col].median()
                else:
                    fill_val = df_clean[col].mode().iloc[0] if not df_clean[col].mode().empty else "Unknown"
                
                df_clean[col] = df_clean[col].fillna(fill_val)
                log.append({"action": "fill_missing", "column": col, "count": int(missing)})
        
        return df_clean, log