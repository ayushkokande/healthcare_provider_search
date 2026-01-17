# scoring/ranking logic + preset modes

from typing import List
from agent.schemas import ProviderResult, SearchRequest, SoftConstraint
from agent.policy import Policy
import math


def calculate_score(
    result: ProviderResult,
    weights: dict[SoftConstraint, float],
    max_commute_minutes: int
) -> float:
    """
    Calculate composite score for a provider result.
    Higher score = better ranking.
    """
    score = 0.0
    
    # Normalize values to 0-1 range for scoring
    rating_weight = weights.get(SoftConstraint.RATING, 0)
    commute_weight = weights.get(SoftConstraint.COMMUTE_TIME, 0)
    review_weight = weights.get(SoftConstraint.REVIEW_VOLUME, 0)
    
    # Rating component (0-5 -> 0-1)
    if result.provider.rating is not None and rating_weight > 0:
        normalized_rating = result.provider.rating / 5.0
        score += rating_weight * normalized_rating
    
    # Commute component (shorter is better, inverted)
    if result.route and result.route.duration_seconds and commute_weight > 0:
        commute_minutes = result.route.duration_seconds / 60
        # Normalize: 0 minutes = 1.0, max_commute_minutes = 0.0
        if commute_minutes <= max_commute_minutes:
            normalized_commute = 1.0 - (commute_minutes / max_commute_minutes)
        else:
            normalized_commute = 0.0
        score += commute_weight * normalized_commute
    
    # Review volume component (log scale, diminishing returns)
    if result.provider.review_count is not None and review_weight > 0:
        # Log scale: log(review_count + 1) / log(1000) -> 0-1
        # Assumes 1000+ reviews is "excellent"
        log_reviews = math.log10(max(result.provider.review_count, 1) + 1)
        normalized_reviews = min(log_reviews / math.log10(1001), 1.0)
        score += review_weight * normalized_reviews
    
    return score


def rank_providers(
    results: List[ProviderResult],
    request: SearchRequest
) -> List[ProviderResult]:
    """
    Rank providers based on request criteria.
    """
    # Get weights for ranking
    default_weights = Policy.get_default_weights(request.ranking_mode.value)
    if request.soft_constraints:
        weights = Policy.merge_weights(default_weights, request.soft_constraints)
    else:
        weights = default_weights
    
    # Calculate scores
    for result in results:
        result.score = calculate_score(result, weights, request.max_commute_minutes)
    
    # Sort by score (descending)
    ranked = sorted(results, key=lambda x: x.score or 0.0, reverse=True)
    
    return ranked
