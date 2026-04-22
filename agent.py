import pandas as pd
import numpy as np
import os
from typing import Dict, List, Any
from datetime import datetime

# Graceful imports with fallbacks
try:
    from relationdetector import detect_relationships
except ImportError:
    def detect_relationships(*args, **kwargs): 
        return []

try:
    from datatransformer import DataTransformer
except ImportError:
    class DataTransformer:
        def analyze_data_quality(self, df): 
            return {}
        def auto_clean(self, df): 
            return df, []

try:
    from visualizationengine import VisualizationEngine
except ImportError:
    class VisualizationEngine:
        def detect_domain(self, df): 
            return "general"
        def generate_insights(self, df): 
            return []
        def generate_charts(self, df): 
            return []
        def generate_relationship_charts(self, *args): 
            return []

try:
    from summary_generator import SummaryGenerator
except ImportError:
    class SummaryGenerator:
        def generate_ml_summary(self, df, filename): 
            return "ML summary unavailable"
        def generate_dataset_summary(self, df, filename): 
            return {}

class DataAnalysisAgent:
    def __init__(self):
        self.transformer = DataTransformer()
        self.visualizer = VisualizationEngine()
        self.summary_gen = SummaryGenerator()
        self.dataframes = {}
        self.cleaned_dataframes = {}

    def load_file(self, filepath: str) -> pd.DataFrame:
        """🔧 Robust file loader with encoding detection"""
        encodings = ['utf-8', 'utf-8-sig', 'windows-1252', 'iso-8859-1', 'cp1252', 'latin1']
        
        try:
            if filepath.endswith('.csv'):
                for encoding in encodings:
                    try:
                        df = pd.read_csv(filepath, encoding=encoding, low_memory=False)
                        if len(df) > 0:
                            print(f"✅ Loaded CSV with encoding: {encoding}")
                            return df
                    except (UnicodeDecodeError, UnicodeError):
                        continue
                df = pd.read_csv(filepath, encoding='latin1', low_memory=False)
                print("✅ Loaded CSV with fallback latin1 encoding")
                return df
                
            elif filepath.endswith(('.xlsx', '.xls')):
                return pd.read_excel(filepath)
            elif filepath.endswith('.json'):
                return pd.read_json(filepath)
            return pd.DataFrame()
            
        except Exception as e:
            print(f"❌ Load failed: {e}")
            return pd.DataFrame()

    def analyze_file(self, filepath: str, filename: str) -> Dict[str, Any]:
        """✅ FIXED: Auto-charts + 2-3 line smart summaries"""
        try:
            df = self.load_file(filepath)
            if df is None or len(df) == 0:
                return {"error": f"Failed to load {filename}"}

            print(f"✅ Analyzing {filename}: {len(df)} rows, {len(df.columns)} cols")
            self.dataframes[filename] = df.copy()
            
            domain = self.visualizer.detect_domain(df)
            charts = self.visualizer.generate_charts(df)  # ✅ AUTO-CHARTS FIXED
            insights = self.visualizer.generate_insights(df)
            ml_summary = self.summary_gen.generate_ml_summary(df, filename)  # ✅ 2-3 LINE SUMMARY
            
            result = {
                "filename": filename,
                "shape": [len(df), len(df.columns)],
                "columns": [
                    {
                        "name": col,
                        "dtype": str(df[col].dtype),
                        "missing": int(df[col].isnull().sum()),
                        "missing_pct": round(100 * df[col].isnull().sum() / max(len(df), 1), 1),
                        "unique": int(df[col].nunique()),
                        "sample": str(df[col].dropna().iloc[0])[:30] if len(df) > 0 else "-"
                    }
                    for col in df.columns
                ],
                "summary": {
                    "rows": len(df),
                    "columns": len(df.columns),
                    "missing_total": int(df.isnull().sum().sum()),
                    "duplicates": int(df.duplicated().sum()),
                    "domain": domain
                },
                "insights": insights,
                "charts": charts,  # ✅ CHARTS NOW WORKING
                "ml_summary": ml_summary,  # ✅ 2-3 LINE SUMMARY
                "timestamp": datetime.now().isoformat()
            }
            
            print(f"✅ {filename}: Generated {len(charts)} charts | Domain: {domain}")
            return result
            
        except Exception as e:
            print(f"Analysis error: {e}")
            return {"error": f"Analysis failed: {str(e)}", "filename": filename}

    def detect_relationships(self, filepaths: List[str], filenames: List[str]) -> List[Dict]:
        """Detect relationships between datasets"""
        try:
            dfs = [self.load_file(fp) for fp in filepaths]
            return detect_relationships(dfs, filenames)
        except Exception as e:
            print(f"Relationship detection failed: {e}")
            return []

    def auto_clean(self, filename: str) -> Dict[str, Any]:
        """Auto-clean dataset"""
        if filename not in self.dataframes:
            return {"success": False, "error": f"{filename} not found"}

        df = self.dataframes[filename].copy()
        df_clean = df.copy()
        
        # Simple cleaning
        df_clean = df_clean.drop_duplicates()
        for col in df_clean.columns:
            if df_clean[col].isnull().sum() > 0:
                if pd.api.types.is_numeric_dtype(df_clean[col]):
                    df_clean[col] = df_clean[col].fillna(df_clean[col].median())
                else:
                    df_clean[col] = df_clean[col].fillna('Unknown')
        
        os.makedirs("cleaned", exist_ok=True)
        clean_path = os.path.join("cleaned", f"cleaned_{filename}")
        if filename.endswith('.xlsx'):
            df_clean.to_excel(clean_path, index=False)
        else:
            df_clean.to_csv(clean_path, index=False)
        
        self.cleaned_dataframes[filename] = df_clean
        return {"success": True, "filename": filename, "clean_filename": os.path.basename(clean_path)}

    def get_cleaned_file(self, filename: str) -> str:
        path = os.path.join("cleaned", f"cleaned_{filename}")
        if os.path.exists(path):
            return path
        return None

    def generate_custom_chart(self, df: pd.DataFrame, command: str, columns_info: List[Dict]) -> Dict:
        """🚀 AI CHART GENERATOR - Domain aware"""
        try:
            print(f"✨ AI CHART: '{command}' | Shape: {df.shape}")
            
            df_work = df.copy()
            for col in df_work.columns:
                if df_work[col].dtype == 'object':
                    df_work[col] = df_work[col].fillna('Unknown')
                else:
                    df_work[col] = pd.to_numeric(df_work[col], errors='coerce').fillna(0)
            
            if len(df_work) == 0:
                return self._fallback_chart()
            
            command_lower = command.lower().strip()
            col_names = [col['name'].lower() for col in columns_info]
            
            # 🥧 PIE CHART
            if any(word in command_lower for word in ['pie', 'pie chart']):
                pie_col = self._smart_column_finder(command_lower, df_work, col_names, prefer_categorical=True)
                if pie_col in df_work.columns:
                    vc = df_work[pie_col].value_counts().head(10)
                    return {
                        "type": "pie",
                        "title": f"🥧 {pie_col.title()} Distribution",
                        "labels": [str(label).strip()[:25] for label in vc.index.tolist()],
                        "values": [float(val) for val in vc.values.tolist()]
                    }
            
            # 📊 BAR CHART
            elif any(word in command_lower for word in ['bar', 'bar chart', 'top']):
                cat_col = self._smart_column_finder(command_lower, df_work, col_names, prefer_categorical=True)
                if cat_col in df_work.columns:
                    vc = df_work[cat_col].value_counts().head(12)
                    return {
                        "type": "bar",
                        "title": f"📊 Top {cat_col.title()}",
                        "x": [str(label)[:25] for label in vc.index.tolist()],
                        "y": [float(val) for val in vc.values.tolist()]
                    }
            
            # Default
            cat_cols = df_work.select_dtypes(include=['object']).columns
            if len(cat_cols) > 0:
                col = cat_cols[0]
                vc = df_work[col].value_counts().head(10)
                return {
                    "type": "bar",
                    "title": f"📊 {col.title()} Categories",
                    "x": [str(label)[:25] for label in vc.index.tolist()],
                    "y": [float(val) for val in vc.values.tolist()]
                }
            
            return self._fallback_chart()
            
        except Exception as e:
            print(f"❌ CHART ERROR: {e}")
            return self._fallback_chart()

    def _smart_column_finder(self, command: str, df: pd.DataFrame, col_names: List[str], 
                           prefer_categorical: bool = False, prefer_numeric: bool = False) -> str:
        words = command.split()
        for col in df.columns:
            col_lower = col.lower()
            if any(word in col_lower for word in words):
                return col
        if prefer_categorical:
            cat_cols = df.select_dtypes(include=['object']).columns
            return cat_cols[0] if len(cat_cols) > 0 else None
        elif prefer_numeric:
            num_cols = df.select_dtypes(include=[np.number]).columns
            return num_cols[0] if len(num_cols) > 0 else None
        return df.columns[0] if len(df.columns) > 0 else None

    def _fallback_chart(self) -> Dict:
        return {
            "type": "bar",
            "title": "✨ Ready! Try: 'pie chart gender'",
            "x": ["AI", "Charts", "Work"],
            "y": [1, 2, 3]
        }