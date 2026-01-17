# enrich provider data (hours, phone, website, services)

from typing import Optional, Dict, Any
from integrations.google_places import GooglePlacesClient
from datetime import datetime


async def enrich_provider_details(
    provider: Dict[str, Any],
    api_key: Optional[str] = None
) -> Dict[str, Any]:
    """
    Enrich provider data with additional details from Places API.
    """
    place_id = provider.get("place_id")
    if not place_id:
        return provider
    
    client = GooglePlacesClient(api_key)
    details = await client.get_place_details(place_id)
    
    if not details:
        return provider
    
    # Merge details into provider dict
    enriched = provider.copy()
    
    # Update open_now status
    if "current_opening_hours" in details:
        opening_hours = details.get("current_opening_hours", {})
        enriched["open_now"] = opening_hours.get("open_now")
    
    # Update other fields if missing
    if not enriched.get("phone") and details.get("formatted_phone_number"):
        enriched["phone"] = details.get("formatted_phone_number")
    
    if not enriched.get("website") and details.get("website"):
        enriched["website"] = details.get("website")
    
    if not enriched.get("rating") and details.get("rating"):
        enriched["rating"] = details.get("rating")
    
    if not enriched.get("review_count") and details.get("user_ratings_total"):
        enriched["review_count"] = details.get("user_ratings_total")
    
    # Extract services from types
    types = details.get("types", [])
    service_keywords = [
        "doctor", "hospital", "clinic", "pharmacy", "lab", "x-ray",
        "wheelchair_accessible", "parking"
    ]
    services_tags = [t for t in types if any(kw in t.lower() for kw in service_keywords)]
    if services_tags:
        enriched["services_tags"] = services_tags
    
    return enriched
