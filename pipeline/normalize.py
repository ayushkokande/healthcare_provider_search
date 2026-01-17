# normalize raw tool outputs into canonical Provider objects

from typing import List, Dict, Any
from agent.schemas import ProviderCandidate


def normalize_providers(raw_providers: List[Dict[str, Any]]) -> List[ProviderCandidate]:
    """
    Normalize raw provider data from APIs into ProviderCandidate objects.
    Handles Google Places format and other sources.
    """
    normalized = []
    
    for raw in raw_providers:
        try:
            # Extract geometry
            lat = None
            lng = None
            if "geometry" in raw and "location" in raw["geometry"]:
                loc = raw["geometry"]["location"]
                lat = loc.get("lat")
                lng = loc.get("lng")
            
            # Extract opening hours
            open_now = None
            if "opening_hours" in raw:
                open_now = raw["opening_hours"].get("open_now")
            elif "current_opening_hours" in raw:
                open_now = raw["current_opening_hours"].get("open_now")
            
            # Extract services from types
            services_tags = []
            if "types" in raw:
                services_tags = raw["types"]
            
            # Build source URL
            source_url = None
            place_id = raw.get("place_id")
            if place_id:
                source_url = f"https://www.google.com/maps/place/?q=place_id:{place_id}"
            
            provider = ProviderCandidate(
                id=place_id,
                place_id=place_id,
                name=raw.get("name", "Unknown"),
                address=raw.get("formatted_address"),
                lat=lat,
                lng=lng,
                rating=raw.get("rating"),
                review_count=raw.get("user_ratings_total"),
                phone=raw.get("formatted_phone_number"),
                website=raw.get("website"),
                open_now=open_now,
                services_tags=services_tags,
                source_url=source_url,
                source_type="google_places" if place_id else "web_search"
            )
            
            normalized.append(provider)
        except Exception as e:
            print(f"Error normalizing provider: {e}")
            continue
    
    return normalized
