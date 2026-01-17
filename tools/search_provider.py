# provider discovery (Places API or web search adapter)

from typing import List, Optional, Tuple
from integrations.google_places import GooglePlacesClient
from integrations.web_search import WebSearchClient


async def search_providers(
    service_type: str,
    location: Tuple[Optional[float], Optional[float]],
    location_text: str,
    max_results: int = 20,
    api_key: Optional[str] = None
) -> List[dict]:
    """
    Search for healthcare providers using Places API or web search fallback.
    
    Args:
        service_type: Type of healthcare service
        location: (lat, lng) tuple if available
        location_text: Original location text
        max_results: Maximum number of results to return
        api_key: Google Places API key
    
    Returns:
        List of raw provider dictionaries
    """
    # Try Google Places API first
    client = GooglePlacesClient(api_key)
    
    # Build search query
    query = f"{service_type} near {location_text}"
    
    # Search with location if available
    lat, lng = location
    if lat and lng:
        places = await client.search_places(
            query=query,
            location=(lat, lng),
            radius=50000,  # 50km
            max_results=max_results
        )
    else:
        places = await client.search_places(
            query=query,
            max_results=max_results
        )
    
    if places:
        return places
    
    # Fallback to web search (placeholder)
    web_client = WebSearchClient(api_key)
    web_results = await web_client.search_providers(
        service_type=service_type,
        location=location_text,
        max_results=max_results
    )
    
    return web_results
