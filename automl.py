import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import (
    f1_score, r2_score, accuracy_score
)
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
import warnings
warnings.filterwarnings('ignore')

class AutoMLEngine:
    """Automated ML with model selection"""
    
    def detect_best_target(self, df: pd.DataFrame) -> Optional[str]:
        """Auto-detect best target column"""
        candidates = []
        
        for col in df.columns:
            score = 0
            col_lower = col.lower()
            
            target_keywords = [
                'target', 'label', 'class', 'outcome', 'result', 'status',
                'price', 'revenue', 'sales', 'amount', 'score', 'rating'
            ]
            
            for keyword in target_keywords:
                if keyword in col_lower:
                    score += 10
            
            if 'id' in col_lower or col_lower in ['index', 'key']:
                score -= 20
            
            candidates.append((col, score))
        
        candidates.sort(key=lambda x: x[1], reverse=True)
        return candidates[0][0] if candidates and candidates[0][1] > -10 else None
    
    def detect_task_type(self, df: pd.DataFrame, target_col: str) -> str:
        """Detect classification vs regression"""
        target = df[target_col]
        if target.dtype == 'object' or target.nunique() <= 10:
            return "classification"
        return "regression"
    
    def prepare_data(self, df: pd.DataFrame, target_col: str):
        """Clean and prepare data for ML"""
        df_clean = df.copy()
        
        # Fill missing values
        for col in df_clean.columns:
            if df_clean[col].isnull().any():
                if pd.api.types.is_numeric_dtype(df_clean[col]):
                    df_clean[col] = df_clean[col].fillna(df_clean[col].median())
                else:
                    df_clean[col] = df_clean[col].fillna('Unknown')
        
        # Encode categoricals (simple)
        for col in df_clean.select_dtypes(include=['object']).columns:
            if col != target_col:
                df_clean[col] = pd.Categorical(df_clean[col]).codes
        
        X = df_clean.drop(columns=[target_col])
        y = df_clean[target_col]
        
        # Scale numeric features
        scaler = StandardScaler()
        numeric_cols = X.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            X[numeric_cols] = scaler.fit_transform(X[numeric_cols])
        
        return train_test_split(X, y, test_size=0.2, random_state=42)
    
    def train_and_evaluate(self, df: pd.DataFrame, target_col: str = None) -> Dict:
        """Train models and return best results"""
        try:
            if target_col is None:
                target_col = self.detect_best_target(df)
            
            if target_col is None or target_col not in df.columns:
                return {"error": "No suitable target column found"}
            
            task_type = self.detect_task_type(df, target_col)
            X_train, X_test, y_train, y_test = self.prepare_data(df, target_col)
            
            models = {
                "classification": [
                    RandomForestClassifier(n_estimators=50, random_state=42, max_depth=8)
                ],
                "regression": [
                    RandomForestRegressor(n_estimators=50, random_state=42, max_depth=8)
                ]
            }
            
            results = []
            for model in models[task_type]:
                model.fit(X_train, y_train)
                y_pred = model.predict(X_test)
                
                if task_type == "classification":
                    score = f1_score(y_test, y_pred, average='weighted', zero_division=0)
                else:
                    score = r2_score(y_test, y_pred)
                
                # Feature importance
                importance = {}
                if hasattr(model, 'feature_importances_'):
                    importance = dict(zip(X_train.columns, model.feature_importances_))
                    importance = dict(sorted(importance.items(), key=lambda x: x[1], reverse=True)[:5])
                
                results.append({
                    "model": model.__class__.__name__,
                    "score": round(float(score), 4),
                    "feature_importance": importance
                })
            
            best = max(results, key=lambda x: x['score']) if results else None
            
            return {
                "task_type": task_type,
                "target_column": target_col,
                "best_model": best['model'] if best else "None",
                "best_score": best['score'] if best else 0,
                "feature_importance": best['feature_importance'] if best else {},
                "status": "success"
            }
            
        except Exception as e:
            return {"error": f"ML analysis failed: {str(e)[:100]}"}