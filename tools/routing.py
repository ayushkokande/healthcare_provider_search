# commute time + distance via Maps/Routes API

from typing import List, Optional, Tuple
from integrations.google_routes import GoogleRoutesClient
from agent.schemas import TransportMode, RouteInfo
from datetime import datetime


async def get_routes(
    origin: Tuple[float, float],
    destinations: List[Tuple[Optional[float], Optional[float]]],
    mode: TransportMode,
    api_key: Optional[str] = None
) -> List[Optional[RouteInfo]]:
    """
    Get route information for multiple destinations from origin.
    
    Args:
        origin: (lat, lng) of starting point
        destinations: List of (lat, lng) tuples
        mode: Transportation mode
        api_key: Google Maps API key
    
    Returns:
        List of RouteInfo objects (None if routing failed for that destination)
    """
    # Filter out destinations without coordinates
    valid_dests = [(lat, lng) for lat, lng in destinations if lat and lng]
    indices_map = {i: j for j, (lat, lng) in enumerate(destinations) if lat and lng}
    
    if not valid_dests:
        return [None] * len(destinations)
    
    client = GoogleRoutesClient(api_key)
    route_data = await client.get_distance_matrix(origin, valid_dests, mode)
    
    # Map results back to original destination list
    results = [None] * len(destinations)
    for orig_idx, valid_idx in indices_map.items():
        if valid_idx < len(route_data):
            data = route_data[valid_idx]
            if data.get("status") == "OK":
                results[orig_idx] = RouteInfo(
                    distance_meters=data.get("distance_meters"),
                    duration_seconds=data.get("duration_seconds"),
                    mode=mode,
                    retrieved_at=datetime.now()
                )
    
    return results
