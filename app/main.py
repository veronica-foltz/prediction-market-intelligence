from fastapi import FastAPI

from app.api.markets import router as markets_router
from app.api.providers import router as providers_router
from app.api.storage import router as storage_router
from app.api.analytics import router as analytics_router
from app.api.forecasting import router as forecasting_router
from app.api.risk import router as risk_router
from app.api.backtesting import router as backtesting_router
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(
    title="Prediction Market Intelligence & Forecasting Platform",
    description="Quantitative market analysis, probability forecasting, "
                "and statistical model validation.",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://prediction-market-intelligence.vercel.app",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(markets_router)
app.include_router(providers_router)
app.include_router(storage_router)
app.include_router(analytics_router)
app.include_router(forecasting_router)
app.include_router(risk_router)
app.include_router(backtesting_router)


@app.get("/")
def root():

    return {
        "name": "Prediction Market Intelligence & Forecasting Platform",
        "version": "0.1.0",
        "status": "running"
    }


@app.get("/health", tags=["Health"])
def health_check():

    return {"status": "healthy"}