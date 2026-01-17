# address/location → lat/lng (if needed)

import re
from typing import Optional, Tuple
from integrations.google_places import GooglePlacesClient


def parse_lat_lng(location_input: str) -> Optional[Tuple[float, float]]:
    """Parse lat,lng from string if already provided"""
    # Try to match patterns like "40.7128,-74.0060" or "40.7128, -74.0060"
    pattern = r'^(-?\d+\.?\d*)\s*,\s*(-?\d+\.?\d*)$'
    match = re.match(pattern, location_input.strip())
    if match:
        try:
            lat = float(match.group(1))
            lng = float(match.group(2))
            if -90 <= lat <= 90 and -180 <= lng <= 180:
                return (lat, lng)
        except ValueError:
            pass
    return None


async def geocode_location(
    location_input: str,
    api_key: Optional[str] = None
) -> Tuple[Optional[float], Optional[float]]:
    """
    Convert location text to lat/lng coordinates.
    
    Returns:
        Tuple of (lat, lng) or (None, None) if geocoding fails
    """
    # First check if it's already lat/lng
    coords = parse_lat_lng(location_input)
    if coords:
        return coords
    
    # Use Google Geocoding API
    client = GooglePlacesClient(api_key)
    result = await client.geocode(location_input)
    if result:
        return (result.get("lat"), result.get("lng"))
    
    return (None, None)
