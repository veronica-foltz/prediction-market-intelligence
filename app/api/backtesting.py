from fastapi import APIRouter, HTTPException

from app.schemas.backtesting import (
    EvaluationRequest,
    EvaluationResult,
    BacktestRequest,
    BacktestResult
)

from app.quant.backtesting import (
    evaluate_predictions,
    walk_forward_backtest
)


router = APIRouter(
    prefix="/backtesting",
    tags=["Backtesting and Model Evaluation"]
)


@router.post(
    "/evaluate",
    response_model=EvaluationResult
)
def evaluate_model(request: EvaluationRequest):

    try:

        return evaluate_predictions(
            request.predictions,
            request.outcomes,
            request.bins
        )

    except ValueError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )


@router.post(
    "/walk-forward",
    response_model=BacktestResult
)
def create_walk_forward_backtest(
    request: BacktestRequest
):

    try:

        return walk_forward_backtest(
            **request.model_dump()
        )

    except ValueError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )