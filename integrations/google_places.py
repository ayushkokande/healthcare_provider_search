# optional: concrete impl (Google Places)

import asyncio
from typing import Optional, Dict, List, Any, Tuple
import httpx
from config.settings import settings


class GooglePlacesClient:
    """Google Places API client"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.GOOGLE_API_KEY
        self.base_url = "https://maps.googleapis.com/maps/api"
    
    async def geocode(self, address: str) -> Optional[Dict[str, float]]:
        """Geocode an address to lat/lng"""
        if not self.api_key:
            raise ValueError("GOOGLE_PLACES_API_KEY is required for geocoding")
        
        url = f"{self.base_url}/geocode/json"
        params = {
            "address": address,
            "key": self.api_key
        }
        
        try:
            async with httpx.AsyncClient(timeout=settings.GEOCODING_API_TIMEOUT) as client:
                response = await client.get(url, params=params)
                response.raise_for_status()
                data = response.json()
                
                if data.get("status") == "OK" and data.get("results"):
                    location = data["results"][0]["geometry"]["location"]
                    return {"lat": location["lat"], "lng": location["lng"]}
        except Exception as e:
            print(f"Geocoding error: {e}")
        
        return None
    
    async def search_places(
        self,
        query: str,
        location: Optional[Tuple[float, float]] = None,
        radius: int = 5000,
        max_results: int = 20
    ) -> List[Dict[str, Any]]:
        """Search for places using Google Places API (Text Search)"""
        if not self.api_key:
            raise ValueError("GOOGLE_PLACES_API_KEY is required for place search")
        
        url = f"{self.base_url}/place/textsearch/json"
        params = {
            "query": query,
            "key": self.api_key,
            "fields": "place_id,name,formatted_address,geometry,rating,user_ratings_total,opening_hours,formatted_phone_number,website,types"
        }
        
        if location:
            params["location"] = f"{location[0]},{location[1]}"
            params["radius"] = radius
        
        results = []
        try:
            async with httpx.AsyncClient(timeout=settings.PLACES_API_TIMEOUT) as client:
                # Get first page
                response = await client.get(url, params=params)
                response.raise_for_status()
                data = response.json()
                
                if data.get("status") == "OK":
                    results.extend(data.get("results", []))
                    
                    # Handle pagination if needed (simplified - only first page for MVP)
                    # Next page token would be in data.get("next_page_token")
        except Exception as e:
            print(f"Places search error: {e}")
        
        return results[:max_results]
    
    async def get_place_details(self, place_id: str) -> Optional[Dict[str, Any]]:
        """Get detailed information about a place"""
        if not self.api_key:
            raise ValueError("GOOGLE_PLACES_API_KEY is required for place details")
        
        url = f"{self.base_url}/place/details/json"
        params = {
            "place_id": place_id,
            "key": self.api_key,
            "fields": "place_id,name,formatted_address,geometry,rating,user_ratings_total,opening_hours,current_opening_hours,formatted_phone_number,website,types,business_status"
        }
        
        try:
            async with httpx.AsyncClient(timeout=settings.PLACES_API_TIMEOUT) as client:
                response = await client.get(url, params=params)
                response.raise_for_status()
                data = response.json()
                
                if data.get("status") == "OK":
                    return data.get("result")
        except Exception as e:
            print(f"Place details error: {e}")
        
        return None
