import pandas as pd
import numpy as np
from typing import List, Dict, Any
from itertools import combinations

def detect_relationships(dataframes: List[pd.DataFrame], filenames: List[str]) -> List[Dict[str, Any]]:
    """Detect one-to-many relationships between multiple datasets"""
    relationships = []
    
    for i, j in combinations(range(len(dataframes)), 2):
        df1, df2 = dataframes[i], dataframes[j]
        name1, name2 = filenames[i], filenames[j]
        
        pair_rels = detect_pairwise_relationships(df1, df2, name1, name2)
        if pair_rels:
            relationships.append(pair_rels)
    
    return relationships

def detect_pairwise_relationships(df1: pd.DataFrame, df2: pd.DataFrame, 
                                 name1: str, name2: str) -> Dict[str, Any]:
    """Detect relationships between two dataframes"""
    relationships = []
    common_cols = set(df1.columns).intersection(set(df2.columns))
    
    for col in common_cols:
        s1 = df1[col].dropna().astype(str).str.strip().str.lower()
        s2 = df2[col].dropna().astype(str).str.strip().str.lower()
        
        matches = set(s1.unique()).intersection(set(s2.unique()))
        if len(matches) == 0:
            continue
        
        match_ratio = len(matches) / max(len(s1.unique()), len(s2.unique()))
        
        rel_type = determine_relationship_type(df1[col], df2[col])
        
        relationships.append({
            "column": col,
            "relationship": rel_type,
            "match_ratio": round(match_ratio * 100, 1),
            "match_count": len(matches),
            "df1_unique": s1.nunique(),
            "df2_unique": s2.nunique(),
            "cardinality": f"{s1.nunique()}:{s2.nunique()}"
        })
    
    if relationships:
        return {
            "files": f"{name1} ↔ {name2}",
            "relationships": relationships,
            "common_columns": len(common_cols),
            "relationship_strength": round(np.mean([r["match_ratio"] for r in relationships]), 1)
        }
    
    return None

def determine_relationship_type(series1: pd.Series, series2: pd.Series) -> str:
    """Determine relationship cardinality"""
    s1_unique = series1.is_unique
    s2_unique = series2.is_unique
    
    if s1_unique and s2_unique:
        return "One-to-One"
    elif s1_unique and not s2_unique:
        return "One-to-Many"
    elif not s1_unique and s2_unique:
        return "Many-to-One"
    else:
        return "Many-to-Many"