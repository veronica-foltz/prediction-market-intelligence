from fastapi import APIRouter, HTTPException

from app.schemas.analytics import (
    MarketComparisonRequest,
    MarketComparisonResult,
    ProbabilityAnalysisRequest,
    ProbabilityAnalysisResult
)

from app.quant.market_analytics import (
    calculate_probability_spread,
    calculate_consensus,
    calculate_entropy,
    calculate_disagreement,
    classify_discrepancy,
    calculate_fair_odds
)


router = APIRouter(
    prefix="/analytics",
    tags=["Quantitative Analytics"]
)


@router.post(
    "/compare",
    response_model=MarketComparisonResult
)
def compare_markets(request: MarketComparisonRequest):

    if not request.equivalent_contracts_confirmed:

        raise HTTPException(
            status_code=422,
            detail="Equivalent contract rules must be confirmed"
        )

    providers = [
        item.provider.strip().lower()
        for item in request.probabilities
    ]

    if len(set(providers)) != len(providers):

        raise HTTPException(
            status_code=422,
            detail="Duplicate providers are not allowed"
        )

    probabilities = [
        item.probability
        for item in request.probabilities
    ]

    weights = [
        item.weight
        for item in request.probabilities
    ]

    try:

        consensus = calculate_consensus(probabilities)

        weighted_consensus = calculate_consensus(
            probabilities,
            weights
        )

        minimum = min(probabilities)
        maximum = max(probabilities)

        spread = calculate_probability_spread(
            minimum,
            maximum
        )

        highest = max(
            request.probabilities,
            key=lambda item: item.probability
        )

        lowest = min(
            request.probabilities,
            key=lambda item: item.probability
        )

        return MarketComparisonResult(
            question=request.question,
            probabilities=request.probabilities,
            consensus_probability=consensus,
            weighted_consensus=weighted_consensus,
            minimum_probability=minimum,
            maximum_probability=maximum,
            probability_spread=spread,
            spread_percentage_points=spread * 100,
            disagreement=calculate_disagreement(probabilities),
            entropy=calculate_entropy(consensus),
            discrepancy_level=classify_discrepancy(
                round(spread, 12)
            ),
            highest_probability_provider=highest.provider,
            lowest_probability_provider=lowest.provider
        )

    except ValueError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )


@router.post(
    "/probability",
    response_model=ProbabilityAnalysisResult
)
def analyze_probability(
    request: ProbabilityAnalysisRequest
):

    probability = request.probability
    complement = 1 - probability

    return ProbabilityAnalysisResult(
        probability=probability,
        complementary_probability=complement,
        entropy=calculate_entropy(probability),
        fair_decimal_odds=calculate_fair_odds(probability),
        complementary_decimal_odds=calculate_fair_odds(
            complement
        )
    )