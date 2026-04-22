from fastapi import FastAPI, UploadFile, File, HTTPException, Query
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi import Request
from typing import List, Dict
import shutil
import os
import uuid
import traceback
from datetime import datetime
from urllib.parse import unquote

from agent import DataAnalysisAgent

app = FastAPI(title="🤖 AI Data Analysis Agent v4.0 - CHARTS FIXED!")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
CLEANED_DIR = "cleaned"
STATIC_DIR = "static"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(CLEANED_DIR, exist_ok=True)
os.makedirs(STATIC_DIR, exist_ok=True)

agent = DataAnalysisAgent()
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

@app.get("/", response_class=HTMLResponse)
async def home():
    html_path = os.path.join(STATIC_DIR, "index.html")
    if os.path.exists(html_path):
        with open(html_path, "r", encoding="utf-8") as f:
            return f.read()
    return "<h1>AI Data Analysis Agent - Charts Working! 🎉</h1>"

@app.post("/analyze")
async def analyze(files: List[UploadFile] = File(...)):
    try:
        print("\n🚀 ANALYZING FILES...")
        filepaths = []
        filenames = []

        for file in files:
            if not file.filename: 
                continue
            
            print(f"📁 {file.filename} ({file.size} bytes)")
            if file.size > 50 * 1024 * 1024: 
                continue
            
            filepath = os.path.join(UPLOAD_DIR, f"{uuid.uuid4()}_{file.filename}")
            with open(filepath, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            
            filepaths.append(filepath)
            filenames.append(file.filename)

        if not filepaths:
            raise HTTPException(status_code=400, detail="No valid files")

        results = []
        for filepath, filename in zip(filepaths, filenames):
            result = agent.analyze_file(filepath, filename)
            results.append(result)

        relationships = []
        if len(filepaths) >= 2:
            relationships = agent.detect_relationships(filepaths, filenames)

        print(f"✅ ANALYSIS COMPLETE: {len(results)} files")
        return {
            "success": True,
            "results": results,
            "relationships": relationships,
            "timestamp": datetime.now().isoformat()
        }

    except Exception as e:
        print(f"❌ ANALYSIS ERROR: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/clean")
async def auto_clean(filename: str = Query(...)):
    try:
        result = agent.auto_clean(filename)
        return result
    except Exception as e:
        print(f"❌ CLEAN ERROR: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate-chart")
async def generate_chart(request: Request):
    """🔥 FIXED - No more 'df not defined' errors!"""
    try:
        data = await request.json()
        command = data.get('command', '').strip()
        all_datasets = data.get('all_datasets', [])
        
        print(f"\n🎨 CHART REQ: '{command}' | Datasets: {len(all_datasets)}")
        
        if not all_datasets:
            return {"success": False, "error": "No datasets. Analyze files first."}
        
        # 🔥 FIXED DATASET SELECTION - STEP BY STEP
        best_dataset = None
        best_filename = None
        
        # 1. Find BEST dataset matching command
        for dataset in all_datasets:
            filename = dataset.get('filename', '')
            print(f"🔍 Checking: {filename}")
            
            # CRITICAL: Check if in agent memory
            if filename in agent.dataframes:
                df = agent.dataframes[filename]
                if df is not None and len(df) > 0:
                    print(f"   ✅ VALID: {df.shape}")
                    # Score by command relevance
                    score = 0
                    for col in dataset.get('columns', []):
                        if any(word in col['name'].lower() for word in command.lower().split()):
                            score += 10
                    
                    if not best_dataset or score > 0:
                        best_dataset = dataset
                        best_filename = filename
                        print(f"   🎯 SELECTED (score: {score})")
        
        # 2. Fallback to first valid dataset
        if not best_filename:
            print("🔄 Using first valid dataset...")
            for dataset in all_datasets:
                filename = dataset.get('filename', '')
                if filename in agent.dataframes:
                    df = agent.dataframes[filename]
                    if df is not None and len(df) > 0:
                        best_dataset = dataset
                        best_filename = filename
                        print(f"   ✅ FALLBACK: {filename}")
                        break
        
        if not best_filename:
            return {"success": False, "error": "No valid datasets in memory"}
        
        # 3. GET DATAFRAME & GENERATE CHART
        df = agent.dataframes[best_filename]
        columns_info = best_dataset.get('columns', [])
        
        print(f"✅ USING: {best_filename} | Shape: {df.shape}")
        print(f"📋 Columns: {list(df.columns)}")
        
        chart = agent.generate_custom_chart(df, command, columns_info)
        
        # 🔥 DEBUG PRINT FINAL DATA
        print(f"🔥 FINAL CHART:")
        print(f"  Type: {chart['type']}")
        print(f"  Title: {chart['title']}")
        if chart.get('labels'):
            print(f"  Labels: {len(chart['labels'])} = {chart['labels'][:3]}...")
        if chart.get('values'):
            print(f"  Values: {len(chart['values'])} = {chart['values'][:3]}...")
        if chart.get('x'):
            print(f"  X: {len(chart['x'])}")
        if chart.get('y'):
            print(f"  Y: {len(chart['y'])}")
        
        return {
            "success": True,
            "chart": chart,
            "dataset_used": best_filename,
            "command": command
        }
        
    except Exception as e:
        print(f"❌ CHART ERROR: {e}")
        traceback.print_exc()
        return {"success": False, "error": f"Chart failed: {str(e)[:100]}"}

@app.get("/download/{filename:path}")
async def download_cleaned(filename: str):
    try:
        filename = unquote(filename)
        cleaned_path = agent.get_cleaned_file(filename)
        
        if not cleaned_path or not os.path.exists(cleaned_path):
            raise HTTPException(status_code=404, detail="Cleaned file not found")
        
        return FileResponse(
            path=cleaned_path,
            filename=os.path.basename(cleaned_path),
            media_type="text/csv"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "datasets": len(agent.dataframes),
        "files": list(agent.dataframes.keys())
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)