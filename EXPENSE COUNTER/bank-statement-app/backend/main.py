from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import init_db
from routes import upload, dashboard, financial, system

app = FastAPI(
    title="Bank Statement Financial Analyzer",
    description="Upload bank statements, generate 3-statement financial models, and view interactive dashboards",
    version="1.0.0"
)

# CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include route modules
app.include_router(upload.router, prefix="/api", tags=["Upload"])
app.include_router(dashboard.router, prefix="/api", tags=["Dashboard"])
app.include_router(financial.router, prefix="/api", tags=["Financial Model"])
app.include_router(system.router, prefix="/api", tags=["System"])


@app.on_event("startup")
async def startup():
    """Initialize database on startup."""
    init_db()


@app.get("/")
async def root():
    return {
        "message": "Bank Statement Financial Analyzer API",
        "docs": "/docs",
        "endpoints": {
            "upload": "POST /api/upload",
            "dashboard": "GET /api/dashboard",
            "summary": "GET /api/dashboard/summary",
            "months": "GET /api/months",
            "transactions": "GET /api/transactions",
            "financial_model": "GET /api/financial-model"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
