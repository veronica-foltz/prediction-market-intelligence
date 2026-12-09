from fastapi import APIRouter, HTTPException

from app.schemas.forecasting import (
    BayesianRequest,
    BayesianResult,
    LinearForecastRequest,
    LinearForecastResult,
    ExponentialForecastRequest,
    ExponentialForecastResult
)

from app.quant.forecasting import (
    bayesian_probability,
    linear_probability_forecast,
    exponential_probability_forecast
)


router = APIRouter(
    prefix="/forecasting",
    tags=["Statistical Forecasting"]
)


@router.post(
    "/bayesian",
    response_model=BayesianResult
)
def create_bayesian_forecast(request: BayesianRequest):

    try:

        return bayesian_probability(
            request.prior_alpha,
            request.prior_beta,
            request.successes,
            request.failures,
            request.confidence
        )

    except ValueError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )


@router.post(
    "/linear",
    response_model=LinearForecastResult
)
def create_linear_forecast(
    request: LinearForecastRequest
):

    try:

        return linear_probability_forecast(
            request.prices,
            request.periods
        )

    except ValueError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )


@router.post(
    "/exponential",
    response_model=ExponentialForecastResult
)
def create_exponential_forecast(
    request: ExponentialForecastRequest
):

    try:

        return exponential_probability_forecast(
            request.prices,
            request.alpha,
            request.periods
        )

    except ValueError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )