Prediction Market Intelligence & Forecasting Platform (MarketIntel)










A full-stack quantitative intelligence platform for prediction market analysis, statistical probability forecasting, quantitative risk modeling, and historical model evaluation.

MarketIntel integrates prediction market data from multiple providers with mathematical forecasting algorithms and statistical simulations to analyze market behavior, probability movements, uncertainty, and forecasting performance.

Live Application

Live Dashboard — Deployment in progress

Source Code

Key Features

Prediction Market Intelligence

Polymarket API integration

Kalshi API integration

Multi-provider market aggregation

Market probability and implied odds analysis

Market volume and liquidity monitoring where available

Historical market price retrieval

Persistent market snapshots

Searchable market discovery interface

Statistical Probability Forecasting

Linear regression forecasting

Exponential smoothing

Historical probability trend analysis

Simple and exponential moving averages

Historical volatility calculations

Forecast error estimation

Bayesian probability estimation

Posterior probability distributions

Bayesian credible intervals

Cross-Market Analytics

Cross-provider probability comparisons

Weighted probability consensus

Market probability discrepancy analysis

Probability spread calculations

Market disagreement measurements

Binary information entropy

Fair decimal odds calculations

Contract equivalence validation through user confirmation

Quantitative Risk Analysis

Monte Carlo probability simulations

Configurable simulation parameters

Probability distribution analysis

Simulation percentile ranges

Value at Risk (VaR)

Expected Shortfall (ES)

Maximum drawdown analysis

Historical probability volatility

Backtesting & Model Evaluation

Walk-forward historical backtesting

Rolling training windows

Linear and exponential forecasting model comparisons

Naive persistence baseline

Mean Absolute Error (MAE)

Root Mean Squared Error (RMSE)

Brier score and Brier skill score

Logarithmic loss

Prediction accuracy

Probability calibration analysis

Expected calibration error

Interactive Analytics Dashboard

Multi-provider market discovery

Historical market probability visualization

Interactive statistical forecasting charts

Bayesian inference workspace

Monte Carlo simulation visualization

Cross-market comparison interface

Historical backtesting workspace

Forecast model evaluation tools

Terminal-inspired dark interface

Mathematical Framework

Implied Probability

For a binary prediction market contract:

$$
P = \frac{C}{V}
$$

Where:

$P$ = Implied probability

$C$ = Contract price

$V$ = Contract payout upon successful resolution

For contracts with a normalized payout of $1, the market price directly represents the implied probability before accounting for fees, liquidity, and other market effects.

Bayesian Probability Estimation

The platform implements Bayesian inference using the Beta-Binomial framework.

$$
P \sim \operatorname{Beta}(\alpha,\beta)
$$

After observing successes and failures:

$$
\alpha_{posterior} = \alpha + s
$$

$$
\beta_{posterior} = \beta + f
$$

The posterior expected probability is:

$$
E[P] = \frac{\alpha+s}{\alpha+\beta+s+f}
$$

Where:

$\alpha$ = Prior success parameter

$\beta$ = Prior failure parameter

$s$ = Observed successes

$f$ = Observed failures

The posterior distribution provides an updated probability estimate and credible interval based on observed evidence.

Exponential Smoothing

$$
S_t = \alpha P_t + (1-\alpha)S_{t-1}
$$

Where:

$S_t$ = Smoothed probability estimate

$P_t$ = Current observed probability

$\alpha$ = Smoothing coefficient

$S_{t-1}$ = Previous smoothed estimate

Exponential smoothing assigns greater weight to recent observations while retaining information from historical market behavior.

Brier Score

$$
BS = \frac{1}{N}\sum_{i=1}^{N}(p_i-y_i)^2
$$

Where:

$N$ = Number of predictions

$p_i$ = Forecast probability

$y_i$ = Actual binary outcome

Lower Brier scores indicate better probabilistic forecasting performance.

Root Mean Squared Error

$$
RMSE = \sqrt{\frac{1}{N}\sum_{i=1}^{N}(\hat{y}_i-y_i)^2}
$$

RMSE measures the magnitude of historical forecasting errors and supports comparisons between statistical forecasting models and baseline predictions.

Monte Carlo Simulation

Monte Carlo simulations introduce stochastic variation into probability trajectories using configurable drift, volatility, simulation periods, and sample sizes.

Simulated outcomes are constrained to valid probability ranges and aggregated to estimate potential probability trajectories, percentile ranges, and uncertainty under specified model assumptions.

Technology Stack

Category

Technologies

Backend

Python, FastAPI, Pydantic

Frontend

React, TypeScript, Vite

Quantitative Computing

NumPy, SciPy, Pandas

Statistical Modeling

Bayesian Inference, Linear Regression, Exponential Smoothing

Risk Modeling

Monte Carlo Simulation, VaR, Expected Shortfall

Database

PostgreSQL

ORM

SQLAlchemy

Database Migrations

Alembic

Database Driver

Psycopg

Data Visualization

Recharts

API Integration

HTTPX, REST APIs

Market Data

Polymarket, Kalshi

Frontend Hosting

Vercel

Backend Hosting

Render

Database Hosting

Neon

Testing

Pytest

Version Control

Git, GitHub

System Architecture

flowchart TD
    A[User] --> B[React / TypeScript Dashboard]
    B --> C[FastAPI REST API]
    C --> D[Market Data Services]
    C --> E[Quantitative Analytics Engine]
    C --> F[Data Persistence Layer]

    D --> G[Polymarket API]
    D --> H[Kalshi API]

    E --> I[Statistical Forecasting]
    E --> J[Bayesian Inference]
    E --> K[Monte Carlo Risk Analysis]
    E --> L[Backtesting and Model Evaluation]

    F --> M[SQLAlchemy]
    M --> N[PostgreSQL]

The platform uses a modular architecture separating external market data integration, mathematical algorithms, API routing, database persistence, and frontend visualization.

The production deployment architecture uses Vercel for the React frontend, Render for the FastAPI backend, and Neon for managed PostgreSQL infrastructure.

Engineering Highlights

Modular backend architecture separating API routes, quantitative algorithms, external data services, and database repositories.

Provider abstraction layer supporting multiple prediction market APIs.

Asynchronous HTTP requests and concurrent multi-provider data retrieval.

Normalized market data schemas across external providers.

Historical market data retrieval with pagination support.

PostgreSQL persistence for market records and historical probability snapshots.

Database schema management through Alembic migrations.

Transaction management and database rollback handling.

Statistical probability validation and numerical boundary handling.

Reproducible Monte Carlo simulations through configurable random seeds.

Walk-forward backtesting designed to prevent future data leakage.

Forecast performance comparison against naive baseline models.

Centralized configuration through environment variables.

External API error handling and request timeouts.

Migration from a retired Polymarket historical data endpoint to its replacement API.

Comprehensive automated backend testing with 123 passing tests.

TypeScript compilation and production frontend build validation.

API Capabilities

Method

Endpoint

Description

GET

/health

Check application health

GET

/markets/active

Retrieve active Polymarket markets

GET

/markets/history/{token_id}

Retrieve historical market prices

GET

/markets/analysis/{token_id}

Analyze historical probability movements

GET

/providers/

List supported market providers

GET

/providers/{provider}/markets

Retrieve provider-specific markets

GET

/providers/all/markets

Aggregate markets across providers

POST

/storage/collect/{provider}

Collect and persist market snapshots

GET

/storage/markets

Retrieve stored markets

GET

/storage/markets/{market_id}/snapshots

Retrieve historical market snapshots

POST

/analytics/compare

Compare equivalent market probabilities

POST

/analytics/probability

Calculate probability metrics

POST

/forecasting/linear

Generate linear regression forecasts

POST

/forecasting/exponential

Generate exponential smoothing forecasts

POST

/forecasting/bayesian

Calculate Bayesian posterior probabilities

POST

/risk/monte-carlo

Simulate probability trajectories

POST

/risk/value-at-risk

Estimate Value at Risk and Expected Shortfall

POST

/risk/drawdown

Calculate maximum drawdown

POST

/backtesting/evaluate

Evaluate probabilistic predictions

POST

/backtesting/walk-forward

Perform historical forecast backtesting

Interactive API documentation is available through FastAPI's Swagger interface at /docs.

Project Structure

prediction-market-intelligence/
├── app/
│   ├── api/
│   ├── core/
│   ├── models/
│   ├── quant/
│   ├── repositories/
│   ├── schemas/
│   ├── services/
│   │   └── providers/
│   └── main.py
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── services/
│   │   ├── App.tsx
│   │   ├── App.css
│   │   └── index.css
│   └── package.json
├── migrations/
├── tests/
├── alembic.ini
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md

Local Development

Backend Setup

Create and activate a Python virtual environment:

python3 -m venv venv
source venv/bin/activate

Install dependencies:

pip install -r requirements.txt

Configure the PostgreSQL database connection in a local .env file:

DATABASE_URL=postgresql+psycopg://localhost:5432/prediction_market_db

Create the local PostgreSQL database if it does not already exist:

createdb prediction_market_db

Apply database migrations:

alembic upgrade head

Start the backend:

uvicorn app.main:app --reload

Frontend Setup

cd frontend
npm install
npm run dev

The frontend runs locally at http://localhost:5173, while the backend runs at http://127.0.0.1:8000.

Automated Testing

The platform includes 123 passing automated tests covering:

Probability calculations

Market data normalization

Historical time-series analysis

External provider integration

Database persistence

Bayesian inference

Statistical forecasting

Monte Carlo simulations

Quantitative risk calculations

Historical backtesting

Forecast model evaluation

API validation and error handling

Run the automated test suite:

python -m pytest -q

Latest verified test results:

123 passed in 1.99s

Validate the frontend production build:

cd frontend
npm run build

Production Deployment

Production deployment is currently in progress using:

Vercel frontend hosting

Render backend infrastructure

Neon managed PostgreSQL database

Environment-based database configuration

Automated database schema migrations

React production build assets

HTTPS-enabled cloud hosting

Production releases are managed through GitHub-connected deployment services.

Current Limitations

Historical price retrieval currently focuses on Polymarket.

Cross-provider market comparisons require manual confirmation of equivalent contract resolution criteria.

External market data providers may experience outages, rate limits, or API changes.

Market prices may reflect liquidity constraints, transaction costs, and participant behavior rather than objective event probabilities.

Statistical forecasts depend on historical observations and model assumptions.

Historical price forecasting does not guarantee accurate event outcome prediction.

Monte Carlo simulations use simplified stochastic probability models.

Bayesian estimates depend on the suitability of prior assumptions and observed evidence.

Market snapshot collection currently requires explicit API requests.

Forecasting models require further validation against real-world resolved market outcomes.

Future Development

Real-time market data streaming through WebSockets

Automated historical market data collection

Cross-provider contract matching algorithms

Cross-market probability discrepancy alerts

Order book depth and liquidity analysis

Expanded Kalshi historical data integration

Additional statistical forecasting models

Automated forecasting performance monitoring

Resolved-event datasets for probability calibration

Persistent model evaluation results

GitHub Actions continuous integration

Frontend performance optimization

Expanded quantitative research tools

Disclaimer

MarketIntel is an independent software engineering and quantitative research project intended for educational and analytical purposes.

Forecasts, probability estimates, and simulations represent hypothetical outcomes based on historical data and mathematical model assumptions. They do not constitute guarantees of future market behavior, trading recommendations, or financial advice.

The platform does not execute trades or manage financial assets.

MarketIntel is not affiliated with Polymarket or Kalshi.

Author

Veronica Foltz

Software Engineering | Quantitative Financial Technology | Statistical Computing

GitHub

Portfolio
