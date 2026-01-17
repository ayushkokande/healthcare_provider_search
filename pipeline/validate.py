# deterministic validation + reachable filtering

from typing import List
from agent.schemas import ProviderResult, SearchRequest
from agent.policy import Policy


def validate_and_filter(
    candidates: List[ProviderResult],
    request: SearchRequest
) -> tuple[List[ProviderResult], List[ProviderResult]]:
    """
    Validate candidates against hard constraints and split into reachable/unreachable.
    
    Returns:
        Tuple of (reachable_results, unreachable_results)
    """
    reachable = []
    unreachable = []
    
    for candidate in candidates:
        # Check reachability first
        if candidate.route:
            candidate.reachable = Policy.is_reachable(
                candidate.route,
                request.max_commute_minutes
            )
        
        # Apply hard constraints
        if Policy.passes_hard_constraints(candidate, request):
            reachable.append(candidate)
        else:
            unreachable.append(candidate)
    
    return reachable, unreachable
