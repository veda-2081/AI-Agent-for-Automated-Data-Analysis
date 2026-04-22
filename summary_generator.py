import pandas as pd
import numpy as np
from typing import Dict, List, Any
from automl import AutoMLEngine

class SummaryGenerator:
    def __init__(self):
        self.automl = AutoMLEngine()
    
    def generate_ml_summary(self, df: pd.DataFrame, filename: str) -> str:
        """🔥 2-3 LINE DOMAIN-AWARE SUMMARIES"""
        try:
            if len(df) < 10:
                return "⚠️ Dataset too small for analysis"
            
            domain = self._detect_domain(df)
            col_names = [col.lower() for col in df.columns]
            
            # Line 1: What dataset is about
            if domain == "healthcare":
                summary1 = "🏥 Patient healthcare dataset with demographics & treatment records"
            elif domain == "sales":
                summary1 = "🛍️ Sales dataset tracking products, revenue & customer orders"
            elif domain == "hr":
                summary1 = "🏢 HR dataset with employee demographics & department info"
            elif domain == "finance":
                summary1 = "💰 Financial transactions with account & payment details"
            else:
                summary1 = f"📊 {len(df):,} row dataset with {len(df.columns)} features"
            
            # Line 2: Key insights
            summary2 = self._key_insights(df, col_names)
            
            # Line 3: Use case
            summary3 = self._use_case(df, domain)
            
            return f"{summary1} | {summary2} | {summary3}"
            
        except Exception as e:
            return f"📊 {len(df):,} rows | Ready for AI charts ✨"
    
    def _detect_domain(self, df: pd.DataFrame) -> str:
        """Quick domain detection"""
        text = " ".join(df.columns.astype(str).str.lower())
        domains = {
            "healthcare": ["patient", "doctor", "treatment", "gender", "surgery"],
            "sales": ["sale", "product", "revenue", "customer", "order"],
            "hr": ["employee", "department", "salary", "gender"],
            "finance": ["account", "transaction", "payment", "loan"]
        }
        scores = {k: sum(1 for kw in v if kw in text) for k, v in domains.items()}
        return max(scores, key=scores.get) if max(scores.values()) > 0 else "general"
    
    def _key_insights(self, df: pd.DataFrame, col_names: List[str]) -> str:
        """Key insights line"""
        insights = []
        
        # Missing data
        missing_pct = (df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100
        if missing_pct > 5:
            insights.append(f"{missing_pct:.0f}% missing")
        
        # Key columns detected
        if any('gender' in col for col in col_names):
            insights.append("gender data")
        if any('age' in col for col in col_names):
            insights.append("age demographics")
        if any(word in col for col in col_names for word in ['sale', 'revenue', 'price']):
            insights.append("financial metrics")
        
        return ", ".join(insights) if insights else "clean data"
    
    def _use_case(self, df: pd.DataFrame, domain: str) -> str:
        """Use case line"""
        use_cases = {
            "healthcare": "Useful for treatment analysis & patient profiling",
            "sales": "Perfect for revenue forecasting & product optimization", 
            "hr": "Ideal for workforce analytics & diversity reporting",
            "finance": "Great for fraud detection & financial modeling",
            "general": "Ready for custom ML models & business intelligence"
        }
        return use_cases.get(domain, "Ready for AI analysis & ML modeling")
    
    def generate_dataset_summary(self, df: pd.DataFrame, filename: str) -> Dict[str, Any]:
        """Data quality summary"""
        missing_pct = (df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100
        duplicates = df.duplicated().sum()
        
        quality = "🟢 Excellent"
        if missing_pct > 10 or duplicates > len(df) * 0.1:
            quality = "🔴 Poor"
        elif missing_pct > 2 or duplicates > 0:
            quality = "🟡 Fair"
        
        return {
            "data_quality_summary": f"{quality} | {missing_pct:.1f}% missing",
            "row_count": len(df),
            "col_count": len(df.columns)
        }