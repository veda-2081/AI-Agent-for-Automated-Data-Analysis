import pandas as pd
import numpy as np
from typing import Dict, List, Any

class VisualizationEngine:
    def detect_domain(self, df: pd.DataFrame) -> str:
        """Detect dataset domain from column names"""
        text = " ".join(df.columns.astype(str).str.lower())
        
        domains = {
            "healthcare": ["patient", "doctor", "treatment", "diagnosis", "hospital", "gender", "age", "surgery"],
            "sales": ["sale", "revenue", "customer", "product", "order", "price", "quantity"],
            "finance": ["account", "transaction", "payment", "loan", "balance", "profit"],
            "hr": ["employee", "salary", "department", "hire", "gender"],
            "education": ["student", "grade", "course", "teacher", "score"]
        }
        
        scores = {k: sum(1 for kw in v if kw in text) for k, v in domains.items()}
        return max(scores, key=scores.get) if max(scores.values()) > 0 else "general"

    def generate_insights(self, df: pd.DataFrame) -> List[Dict]:
        """Generate business insights"""
        insights = []
        insights.append({
            "title": "Dataset Overview", 
            "value": f"{len(df):,} rows × {len(df.columns)} cols"
        })
        missing_total = df.isnull().sum().sum()
        if missing_total > 0:
            insights.append({
                "title": "Data Quality", 
                "value": f"{int(missing_total):,} missing values"
            })
        return insights

    def generate_charts(self, df: pd.DataFrame) -> List[Dict]:
        """🔥 FIXED: Domain-aware auto-charts that ALWAYS work"""
        charts = []
        numeric_cols = df.select_dtypes(include=np.number).columns.tolist()
        cat_cols = df.select_dtypes(include='object').columns.tolist()
        domain = self.detect_domain(df)
        
        print(f"📊 DOMAIN: {domain} | Num: {len(numeric_cols)} | Cat: {len(cat_cols)}")
        
        # 🔥 DOMAIN-SPECIFIC CHARTS
        if domain == "healthcare":
            charts.extend(self._healthcare_charts(df, cat_cols, numeric_cols))
        elif domain == "sales":
            charts.extend(self._sales_charts(df, cat_cols, numeric_cols))
        elif domain == "hr":
            charts.extend(self._hr_charts(df, cat_cols, numeric_cols))
        elif domain == "finance":
            charts.extend(self._finance_charts(df, cat_cols, numeric_cols))
        else:
            charts.extend(self._general_charts(df, cat_cols, numeric_cols))
        
        # Always add summary chart
        charts.append({
            "id": "summary_stats",
            "title": "📋 Dataset Summary",
            "type": "bar",
            "x": ["Rows", "Columns", "Missing"],
            "y": [len(df), len(df.columns), int(df.isnull().sum().sum())]
        })
        
        print(f"✅ Generated {len(charts)} charts")
        return charts[:4]  # Limit to 4 charts max

    def _healthcare_charts(self, df, cat_cols, num_cols):
        charts = []
        
        # Gender discrimination
        gender_col = next((c for c in cat_cols if 'gender' in c.lower()), None)
        if gender_col and df[gender_col].nunique() <= 10:
            vc = df[gender_col].value_counts().head(8)
            charts.append({
                "id": "gender_dist",
                "title": "👥 Gender Distribution",
                "type": "pie",
                "labels": vc.index.astype(str).tolist(),
                "values": vc.values.tolist()
            })
        
        # Patient age distribution
        age_col = next((c for c in num_cols if 'age' in c.lower()), num_cols[0] if num_cols else None)
        if age_col and df[age_col].notna().sum() > 0:
            values = df[age_col].dropna().tolist()[:100]
            charts.append({
                "id": "age_dist",
                "title": "📈 Patient Age Distribution",
                "type": "histogram",
                "x": values
            })
        
        # Treatment success rate
        treatment_col = next((c for c in cat_cols if any(w in c.lower() for w in ['treatment', 'surgery', 'outcome'])), None)
        if treatment_col:
            vc = df[treatment_col].value_counts().head(8)
            charts.append({
                "id": "treatment",
                "title": "🏥 Treatment Types",
                "type": "bar",
                "x": vc.index.astype(str).tolist(),
                "y": vc.values.tolist()
            })
        
        return charts

    def _sales_charts(self, df, cat_cols, num_cols):
        charts = []
        
        # Top 10 products
        product_col = next((c for c in cat_cols if any(w in c.lower() for w in ['product', 'item'])), None)
        if product_col:
            vc = df[product_col].value_counts().head(10)
            charts.append({
                "id": "top_products",
                "title": "🛍️ Top 10 Products",
                "type": "bar",
                "x": [str(idx)[:20] for idx in vc.index.tolist()],
                "y": vc.values.tolist()
            })
        
        # Revenue trend
        if num_cols:
            values = df[num_cols[0]].dropna().sort_values().head(50).tolist()
            charts.append({
                "id": "revenue_trend",
                "title": "📈 Revenue Trend",
                "type": "line",
                "x": list(range(len(values))),
                "y": values
            })
        
        return charts

    def _hr_charts(self, df, cat_cols, num_cols):
        charts = []
        
        # Department distribution
        dept_col = next((c for c in cat_cols if 'department' in c.lower()), None)
        if dept_col:
            vc = df[dept_col].value_counts().head(10)
            charts.append({
                "id": "departments",
                "title": "🏢 Department Distribution",
                "type": "pie",
                "labels": vc.index.astype(str).tolist(),
                "values": vc.values.tolist()
            })
        
        # Gender breakdown
        gender_col = next((c for c in cat_cols if 'gender' in c.lower()), None)
        if gender_col:
            vc = df[gender_col].value_counts()
            charts.append({
                "id": "gender_hr",
                "title": "👥 Gender Breakdown",
                "type": "bar",
                "x": vc.index.astype(str).tolist(),
                "y": vc.values.tolist()
            })
        
        return charts

    def _finance_charts(self, df, cat_cols, num_cols):
        charts = []
        if num_cols:
            top_col = num_cols[0]
            top_values = df[top_col].nlargest(10).tolist()
            charts.append({
                "id": "top_transactions",
                "title": f"💰 Top {top_col}",
                "type": "bar",
                "x": [f"Item {i+1}" for i in range(len(top_values))],
                "y": top_values
            })
        return charts

    def _general_charts(self, df, cat_cols, num_cols):
        charts = []
        
        # Top categorical
        if cat_cols:
            col = cat_cols[0]
            vc = df[col].value_counts().head(10)
            charts.append({
                "id": f"cat_{col.replace(' ', '_')}",
                "title": f"📊 {col.title()} Distribution",
                "type": "bar",
                "x": [str(label)[:25] for label in vc.index.tolist()],
                "y": vc.values.tolist()
            })
        
        # Numeric histogram
        if num_cols:
            col = num_cols[0]
            values = df[col].dropna().tolist()[:100]
            charts.append({
                "id": f"hist_{col.replace(' ', '_')}",
                "title": f"📈 {col.title()} Distribution",
                "type": "histogram",
                "x": values
            })
        
        return charts

    def generate_relationship_charts(self, df1: pd.DataFrame, df2: pd.DataFrame, join_col: str) -> List[Dict]:
        """Generate charts for dataset relationships"""
        charts = []
        try:
            df1_counts = df1[join_col].value_counts().head(20)
            charts.append({
                "id": f"cardinality_{join_col.replace(' ', '_')}",
                "title": f"🔗 Relationship: {join_col}",
                "type": "bar",
                "x": df1_counts.index.astype(str).tolist(),
                "y": df1_counts.values.tolist()
            })
        except Exception as e:
            print(f"Relationship chart error: {e}")
            pass
        return charts