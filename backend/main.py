from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import pandas as pd
import io
import json
import os
from analyzer import ModelAnalyzer
from documentor import ReportGenerator

app = FastAPI(title="Model Analyzer and Documentor API")

# Ensure reports directory exists
REPORTS_DIR = os.path.join(os.getcwd(), "reports")
if not os.path.exists(REPORTS_DIR):
    os.makedirs(REPORTS_DIR)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files for report downloads (fallback)
app.mount("/static/reports", StaticFiles(directory=REPORTS_DIR), name="reports")

@app.get("/")
async def root():
    return {"message": "Model Analyzer and Documentor API is running."}

@app.get("/favicon.ico")
async def favicon():
    return Response(status_code=204)

@app.get("/download/{filename}")
async def download_report(filename: str):
    file_path = os.path.join(REPORTS_DIR, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(path=file_path, filename=filename, media_type='application/pdf')

@app.post("/analyze")
async def analyze_data(
    file: UploadFile = File(...),
    domain: str = Form(...),
    format: str = Form(...)
):
    try:
        # Read file
        content = await file.read()
        if file.filename.endswith(".csv"):
            df = pd.read_csv(io.BytesIO(content))
        elif file.filename.endswith(".xlsx"):
            df = pd.read_excel(io.BytesIO(content))
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format")

        # Analysis
        analyzer = ModelAnalyzer(df, domain)
        results = analyzer.run_analysis()
        
        # Report
        generator = ReportGenerator(results, domain, format)
        report_path = generator.generate_report()
        
        # Construct URL using the dedicated download endpoint
        report_filename = os.path.basename(report_path)
        report_url = f"http://localhost:8000/download/{report_filename}"
        
        return {
            "status": "success",
            "results": results,
            "report_url": report_url
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}



if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
