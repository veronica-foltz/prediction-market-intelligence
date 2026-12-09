from fastapi import APIRouter, HTTPException

from app.schemas.risk import (
    MonteCarloRequest,
    MonteCarloResult,
    ValueAtRiskRequest,
    ValueAtRiskResult,
    DrawdownRequest,
    DrawdownResult
)

from app.quant.risk import (
    monte_carlo_simulation,
    calculate_value_at_risk,
    calculate_maximum_drawdown
)


router = APIRouter(
    prefix="/risk",
    tags=["Quantitative Risk Analysis"]
)


@router.post(
    "/monte-carlo",
    response_model=MonteCarloResult
)
def create_monte_carlo_simulation(
    request: MonteCarloRequest
):

    try:

        return monte_carlo_simulation(
            **request.model_dump()
        )

    except ValueError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )


@router.post(
    "/value-at-risk",
    response_model=ValueAtRiskResult
)
def analyze_value_at_risk(
    request: ValueAtRiskRequest
):

    try:

        return calculate_value_at_risk(
            request.changes,
            request.confidence
        )

    except ValueError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )


@router.post(
    "/drawdown",
    response_model=DrawdownResult
)
def analyze_drawdown(
    request: DrawdownRequest
):

    try:

        return calculate_maximum_drawdown(
            request.prices
        )

    except ValueError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )