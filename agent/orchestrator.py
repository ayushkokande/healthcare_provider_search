# main workflow coordinator (state machine)

import time
from typing import Optional
from agent.schemas import (
    SearchRequest, SearchResponse, ProviderResult, ProviderCandidate
)
from agent.policy import Policy
from tools.geocoding import geocode_location
from tools.search_provider import search_providers
from tools.provider_details import enrich_provider_details
from tools.routing import get_routes
from pipeline.normalize import normalize_providers
from pipeline.validate import validate_and_filter
from pipeline.rank import rank_providers
from pipeline.explain import generate_explanation
from config.settings import settings


class SearchOrchestrator:
    """Main orchestrator for healthcare provider search workflow"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.GOOGLE_API_KEY
    
    async def search(self, request: SearchRequest) -> SearchResponse:
        """
        Execute the complete search workflow:
        1. Geocode location
        2. Search providers
        3. Normalize results
        4. Enrich details
        5. Get routing info
        6. Validate and filter
        7. Rank results
        8. Generate explanations
        """
        start_time = time.time()
        response = SearchResponse(request=request)
        
        try:
            # Step 1: Geocode location
            lat, lng = await geocode_location(request.location_input, self.api_key)
            if not lat or not lng:
                response.errors.append(f"Failed to geocode location: {request.location_input}")
                # Continue with text search if geocoding fails
            
            # Step 2: Search for providers
            raw_providers = await search_providers(
                service_type=request.service_type.value,
                location=(lat, lng),
                location_text=request.location_input,
                max_results=settings.PLACES_SEARCH_LIMIT,
                api_key=self.api_key
            )
            
            if not raw_providers:
                response.errors.append("No providers found")
                response.execution_time_seconds = time.time() - start_time
                return response
            
            # Step 3: Normalize providers
            candidates = normalize_providers(raw_providers)
            
            # Step 4: Enrich provider details (async batch)
            enriched_candidates = []
            for candidate in candidates:
                if candidate.place_id:
                    enriched = await enrich_provider_details(
                        {"place_id": candidate.place_id},
                        self.api_key
                    )
                    # Update candidate with enriched data
                    if enriched.get("phone"):
                        candidate.phone = enriched["phone"]
                    if enriched.get("website"):
                        candidate.website = enriched["website"]
                    if enriched.get("open_now") is not None:
                        candidate.open_now = enriched["open_now"]
                    if enriched.get("services_tags"):
                        candidate.services_tags = enriched["services_tags"]
                enriched_candidates.append(candidate)
            
            # Step 5: Get routing information
            origin = (lat, lng) if (lat and lng) else None
            if origin:
                destinations = [(c.lat, c.lng) for c in enriched_candidates]
                routes = await get_routes(
                    origin=origin,
                    destinations=destinations,
                    mode=request.transport_mode,
                    api_key=self.api_key
                )
            else:
                routes = [None] * len(enriched_candidates)
            
            # Step 6: Create ProviderResult objects
            results = []
            for candidate, route in zip(enriched_candidates, routes):
                result = ProviderResult(
                    provider=candidate,
                    route=route,
                    reachable=False  # Will be set in validate
                )
                results.append(result)
            
            # Step 7: Validate and filter
            reachable, unreachable = validate_and_filter(results, request)
            
            # Step 8: Rank reachable results
            ranked_reachable = rank_providers(reachable, request)
            
            # Step 9: Generate explanations
            for i, result in enumerate(ranked_reachable[:request.max_results], 1):
                result.explanation = generate_explanation(result, i)
            
            # Prepare response
            response.results = ranked_reachable[:request.max_results]
            response.unreachable = unreachable[:request.max_results] if len(ranked_reachable) < request.max_results else []
            response.execution_time_seconds = time.time() - start_time
            
        except Exception as e:
            response.errors.append(f"Search failed: {str(e)}")
            response.execution_time_seconds = time.time() - start_time
        
        return response
