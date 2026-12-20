correctly.

I'll give you the README inside a raw Markdown code block instead. Use the Copy button and paste directly into GitHub's README editor.
# Prediction Market Intelligence & Forecasting Platform (MarketIntel)

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?logo=react&logoColor=61DAFB)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?logo=typescript&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-123_Passing-brightgreen)
![Vercel](https://img.shields.io/badge/Vercel-000000?logo=vercel)
![Render](https://img.shields.io/badge/Render-46E3B7?logo=render&logoColor=black)

A full-stack quantitative intelligence platform for prediction market analysis, statistical probability forecasting, quantitative risk modeling, and historical model evaluation.

MarketIntel integrates prediction market data from multiple providers with mathematical forecasting algorithms and statistical simulations to evaluate market behavior, probability movements, uncertainty, and forecasting performance.

## Live Application

- Live Dashboard — Deployment in progress
- [Source Code](https://github.com/veronica-foltz/prediction-market-intelligence)

## Key Features

### Prediction Market Intelligence

- Polymarket API integration
- Kalshi API integration
- Multi-provider market aggregation
- Market probability and implied odds analysis
- Market volume and liquidity monitoring
- Historical market price retrieval
- Persistent market snapshots

### Statistical Probability Forecasting

- Linear regression forecasting
- Exponential smoothing
- Historical probability trend analysis
- Simple and exponential moving averages
- Historical volatility calculations
- Bayesian probability estimation
- Posterior probability distributions
- Bayesian credible intervals

### Cross-Market Analytics

- Cross-provider probability comparisons
- Weighted probability consensus
- Market probability discrepancy analysis
- Probability spread calculations
- Market disagreement measurements
- Binary information entropy
- Fair decimal odds calculations

### Quantitative Risk Analysis

- Monte Carlo probability simulations
- Configurable drift and volatility parameters
- Probability distribution analysis
- Simulation percentile ranges
- Value at Risk (VaR)
- Expected Shortfall (ES)
- Maximum drawdown analysis

### Backtesting and Model Evaluation

- Walk-forward historical backtesting
- Rolling training windows
- Statistical forecasting model comparisons
- Naive persistence baseline
- Mean Absolute Error (MAE)
- Root Mean Squared Error (RMSE)
- Brier score and Brier skill score
- Logarithmic loss
- Probability calibration analysis
- Expected calibration error

### Interactive Analytics Dashboard

- Multi-provider market discovery
- Historical probability visualization
- Interactive forecasting charts
- Bayesian inference workspace
- Monte Carlo risk visualization
- Cross-market comparison interface
- Historical backtesting interface
- Forecast model evaluation tools

## Mathematical Framework

### Implied Probability

The platform calculates implied market probabilities using:

$$
P = \frac{C}{V}
$$

Where:

- $P$ = Implied probability
- $C$ = Contract price
- $V$ = Contract payout upon successful resolution

For contracts with a normalized payout of $1, the market price represents the implied probability before accounting for fees, liquidity, and other market effects.

### Bayesian Probability Estimation

The platform implements Bayesian inference using the Beta-Binomial framework:

$$
P \sim \operatorname{Beta}(\alpha,\beta)
$$

The posterior expected probability is:

$$
E[P] = \frac{\alpha+s}{\alpha+\beta+s+f}
$$

Where:

- $\alpha$ = Prior success parameter
- $\beta$ = Prior failure parameter
- $s$ = Observed successes
- $f$ = Observed failures

### Exponential Smoothing

$$
S_t = \alpha P_t + (1-\alpha)S_{t-1}
$$

Where:

- $S_t$ = Smoothed probability estimate
- $P_t$ = Current observed probability
- $\alpha$ = Smoothing coefficient
- $S_{t-1}$ = Previous smoothed estimate

### Brier Score

$$
BS = \frac{1}{N}\sum_{i=1}^{N}(p_i-y_i)^2
$$

Where:

- $N$ = Number of predictions
- $p_i$ = Forecast probability
- $y_i$ = Actual binary outcome

Lower Brier scores indicate better probabilistic forecasting performance.

### Monte Carlo Simulation

Monte Carlo simulations introduce stochastic variation into probability trajectories using configurable drift, volatility, simulation periods, and sample sizes.

Simulated outcomes are constrained to valid probability ranges and aggregated to estimate potential probability trajectories and associated uncertainty.

## Technology Stack

| Category | Technologies |
|---|---|
| Backend | Python, FastAPI, Pydantic |
| Frontend | React, TypeScript, Vite |
| Quantitative Computing | NumPy, SciPy, Pandas |
| Statistical Modeling | Bayesian Inference, Linear Regression, Exponential Smoothing |
| Risk Modeling | Monte Carlo Simulation, VaR, Expected Shortfall |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database Migrations | Alembic |
| Data Visualization | Recharts |
| API Integration | HTTPX, REST APIs |
| Market Data | Polymarket, Kalshi |
| Infrastructure | Vercel, Render, Neon |
| Testing | Pytest |
| Version Control | Git, GitHub |

## System Architecture

```mermaid
flowchart TD
    A[User] --> B[React Frontend]
    B --> C[FastAPI Backend]

    C --> D[Market Data Services]
    C --> E[Quantitative Analytics Engine]
    C --> F[Database Persistence]

    D --> G[Polymarket API]
    D --> H[Kalshi API]

    E --> I[Statistical Forecasting]
    E --> J[Bayesian Inference]
    E --> K[Monte Carlo Simulation]
    E --> L[Backtesting and Evaluation]

    F --> M[SQLAlchemy]
    M --> N[PostgreSQL]
```

The production architecture uses Vercel for the React frontend, Render for the FastAPI backend, and Neon for managed PostgreSQL infrastructure.

## Engineering Highlights

- Modular backend architecture separating API routes, business logic, quantitative algorithms, and external data services.
- Provider abstraction layer supporting multiple prediction market APIs.
- Asynchronous HTTP requests and concurrent multi-provider data retrieval.
- Normalized market data schemas across external providers.
- Historical market data retrieval with pagination support.
- Persistent PostgreSQL market records and probability snapshots.
- Database schema management through Alembic migrations.
- Transaction management and database rollback handling.
- Statistical input validation and numerical boundary handling.
- Reproducible Monte Carlo simulations using configurable random seeds.
- Walk-forward backtesting designed to prevent future data leakage.
- Forecast performance comparison against baseline models.
- Centralized application configuration.
- External API error handling and request timeouts.
- Migration to the updated Polymarket historical data API.
- Automated backend testing and frontend build validation.

## API Capabilities

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check application health |
| GET | `/markets/active` | Retrieve active markets |
| GET | `/markets/history/{token_id}` | Retrieve historical prices |
| GET | `/markets/analysis/{token_id}` | Analyze historical probabilities |
| GET | `/providers/` | List supported providers |
| GET | `/providers/{provider}/markets` | Retrieve provider markets |
| GET | `/providers/all/markets` | Aggregate markets |
| POST | `/storage/collect/{provider}` | Collect market snapshots |
| GET | `/storage/markets` | Retrieve stored markets |
| GET | `/storage/markets/{market_id}/snapshots` | Retrieve stored snapshots |
| POST | `/analytics/compare` | Compare market probabilities |
| POST | `/analytics/probability` | Calculate probability metrics |
| POST | `/forecasting/linear` | Generate linear forecasts |
| POST | `/forecasting/exponential` | Generate exponential forecasts |
| POST | `/forecasting/bayesian` | Calculate Bayesian probabilities |
| POST | `/risk/monte-carlo` | Simulate probability trajectories |
| POST | `/risk/value-at-risk` | Estimate quantitative risk |
| POST | `/risk/drawdown` | Calculate maximum drawdown |
| POST | `/backtesting/evaluate` | Evaluate prediction performance |
| POST | `/backtesting/walk-forward` | Perform historical backtesting |

Interactive API documentation is available through FastAPI's Swagger interface at `/docs`.

## Project Structure

```text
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
```

## Automated Testing

The application includes automated tests covering:

- Probability calculations
- Market data normalization
- Historical time-series analysis
- External provider integration
- Database persistence
- Bayesian inference
- Statistical forecasting
- Monte Carlo simulations
- Quantitative risk calculations
- Historical backtesting
- Forecast model evaluation
- API validation and error handling

## Production Deployment

The application is currently being deployed using:

- Vercel frontend hosting
- Render cloud infrastructure
- Neon managed PostgreSQL
- Environment-based database configuration
- Automated database schema migrations
- Static React production assets
- HTTPS-enabled cloud hosting

Production releases are managed through GitHub-connected deployment services.

## Current Limitations

- Historical market price retrieval currently focuses on Polymarket.
- Cross-provider comparisons require manual confirmation of equivalent contract resolution criteria.
- External data providers may experience temporary outages or API changes.
- Market prices may be influenced by liquidity constraints and participant behavior.
- Forecast accuracy depends on historical data quality and model assumptions.
- Monte Carlo simulations use simplified stochastic probability models.
- Market snapshot collection currently requires explicit API requests.
- Forecasting models require additional validation against resolved market outcomes.

## Future Development

- Real-time market streaming through WebSockets
- Automated historical market data collection
- Cross-provider contract matching algorithms
- Cross-market probability discrepancy alerts
- Order book depth and liquidity analysis
- Expanded Kalshi historical data integration
- Additional statistical forecasting models
- Automated forecasting performance monitoring
- Resolved-event probability calibration
- GitHub Actions continuous integration
- Frontend performance optimization

## Disclaimer

MarketIntel is an independent software engineering and quantitative research project intended for educational and analytical purposes.

Forecasts, probability estimates, and simulations represent hypothetical outcomes based on historical data and mathematical model assumptions. They are not guarantees of future market behavior, trading recommendations, or financial advice.

The platform does not execute trades or manage financial assets.

MarketIntel is not affiliated with Polymarket or Kalshi.

## Author

**Veronica Foltz**

Software Engineering | Quantitative Financial Technology | Statistical Computing

- [GitHub](https://github.com/veronica-foltz)
- [Portfolio](https://veronica-foltz.github.io/portfolio/)
