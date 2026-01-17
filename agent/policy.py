# rules: hard constraints vs soft preferences, reachable definition

from typing import List
from agent.schemas import ProviderCandidate, ProviderResult, SearchRequest, SoftConstraint
from config.settings import settings


class Policy:
    """Policy rules for filtering and ranking providers"""
    
    @staticmethod
    def is_reachable(route_info, max_commute_minutes: int) -> bool:
        """Check if provider is reachable within time threshold"""
        if not route_info or not route_info.duration_seconds:
            return False
        commute_minutes = route_info.duration_seconds / 60
        return commute_minutes <= max_commute_minutes
    
    @staticmethod
    def passes_hard_constraints(
        result: ProviderResult,
        request: SearchRequest
    ) -> bool:
        """Check if provider passes all hard constraints"""
        # Constraint 1: Must be reachable
        if not result.reachable:
            result.failures.append("Exceeds max commute time")
            return False
        
        # Constraint 2: Must be open now if requested
        if request.open_now:
            if result.provider.open_now is False:
                result.failures.append("Not open now")
                return False
            # If unknown, allow it (don't assume closed)
        
        # Constraint 3: Required services (only if confidently known)
        if request.required_services:
            provider_services = set(result.provider.services_tags)
            required = set(request.required_services)
            # Only filter if we have service data and it doesn't match
            if provider_services and not required.issubset(provider_services):
                missing = required - provider_services
                result.failures.append(f"Missing services: {', '.join(missing)}")
                return False
        
        return True
    
    @staticmethod
    def get_default_weights(ranking_mode: str) -> dict[SoftConstraint, float]:
        """Get default weights for ranking mode"""
        if ranking_mode == "closest":
            return {
                SoftConstraint.COMMUTE_TIME: 0.70,
                SoftConstraint.RATING: 0.20,
                SoftConstraint.REVIEW_VOLUME: 0.10,
                SoftConstraint.SOURCE_TRUST: 0.0,
            }
        elif ranking_mode == "best_rated":
            return {
                SoftConstraint.RATING: 0.70,
                SoftConstraint.REVIEW_VOLUME: 0.20,
                SoftConstraint.COMMUTE_TIME: 0.10,
                SoftConstraint.SOURCE_TRUST: 0.0,
            }
        else:  # best_overall
            return {
                SoftConstraint.RATING: settings.DEFAULT_RATING_WEIGHT,
                SoftConstraint.COMMUTE_TIME: settings.DEFAULT_COMMUTE_WEIGHT,
                SoftConstraint.REVIEW_VOLUME: settings.DEFAULT_REVIEW_VOLUME_WEIGHT,
                SoftConstraint.SOURCE_TRUST: 0.0,  # Currently not used
            }
    
    @staticmethod
    def normalize_weights(custom_weights: dict[SoftConstraint, float]) -> dict[SoftConstraint, float]:
        """Normalize user-provided weights to sum to 1.0"""
        if not custom_weights:
            return {}
        
        total = sum(custom_weights.values())
        if total == 0:
            return {}
        
        return {k: v / total for k, v in custom_weights.items()}
    
    @staticmethod
    def merge_weights(
        default_weights: dict[SoftConstraint, float],
        custom_weights: dict[SoftConstraint, float]
    ) -> dict[SoftConstraint, float]:
        """Merge default and custom weights, with custom taking precedence"""
        normalized_custom = Policy.normalize_weights(custom_weights)
        merged = default_weights.copy()
        merged.update(normalized_custom)
        
        # Re-normalize if needed
        total = sum(merged.values())
        if total > 0:
            merged = {k: v / total for k, v in merged.items()}
        
        return merged
