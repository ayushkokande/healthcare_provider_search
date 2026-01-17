# optional: generate human-readable rationale from structured data

from agent.schemas import ProviderResult


def generate_explanation(result: ProviderResult, rank: int) -> str:
    """
    Generate a brief explanation for why a provider was ranked at this position.
    """
    parts = []
    
    if result.provider.rating:
        parts.append(f"{result.provider.rating:.1f}/5 rating")
    
    if result.provider.review_count:
        parts.append(f"{result.provider.review_count} reviews")
    
    if result.route and result.route.duration_seconds:
        commute_mins = result.route.duration_seconds / 60
        parts.append(f"{commute_mins:.0f} min commute")
    
    if result.route and result.route.distance_meters:
        distance_km = result.route.distance_meters / 1000
        parts.append(f"{distance_km:.1f} km away")
    
    explanation = ", ".join(parts)
    
    if rank == 1:
        return f"Best Overall: {explanation}"
    elif rank <= 3:
        return f"Top Option: {explanation}"
    else:
        return explanation
