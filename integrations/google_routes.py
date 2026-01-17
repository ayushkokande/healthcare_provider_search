# optional: concrete impl (Google Routes / Distance Matrix)

from typing import Optional, List, Tuple, Dict, Any
import httpx
from config.settings import settings
from agent.schemas import TransportMode


class GoogleRoutesClient:
    """Google Routes/Distance Matrix API client"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.GOOGLE_MAPS_API_KEY or settings.GOOGLE_API_KEY
        self.base_url = "https://maps.googleapis.com/maps/api"
    
    async def get_distance_matrix(
        self,
        origin: Tuple[float, float],
        destinations: List[Tuple[float, float]],
        mode: TransportMode = TransportMode.TRANSIT
    ) -> List[Dict[str, Any]]:
        """
        Get distance and duration for multiple destinations from origin.
        Returns list of route info dicts.
        """
        if not self.api_key:
            raise ValueError("GOOGLE_MAPS_API_KEY or GOOGLE_PLACES_API_KEY is required for routing")
        if not destinations:
            return []
        
        # Google Distance Matrix API supports up to 25 destinations per request
        # Batch if needed
        all_results = []
        batch_size = 25
        
        for i in range(0, len(destinations), batch_size):
            batch = destinations[i:i + batch_size]
            results = await self._get_batch(origin, batch, mode)
            all_results.extend(results)
        
        return all_results
    
    async def _get_batch(
        self,
        origin: Tuple[float, float],
        destinations: List[Tuple[float, float]],
        mode: TransportMode
    ) -> List[Dict[str, Any]]:
        """Get distance matrix for a batch of destinations"""
        url = f"{self.base_url}/distancematrix/json"
        
        origins_str = f"{origin[0]},{origin[1]}"
        destinations_str = "|".join([f"{d[0]},{d[1]}" for d in destinations])
        
        # Map TransportMode to Google API mode string
        mode_map = {
            TransportMode.DRIVING: "driving",
            TransportMode.TRANSIT: "transit",
            TransportMode.WALKING: "walking"
        }
        
        params = {
            "origins": origins_str,
            "destinations": destinations_str,
            "mode": mode_map.get(mode, "transit"),
            "key": self.api_key,
            "units": "metric"
        }
        
        results = []
        try:
            async with httpx.AsyncClient(timeout=settings.ROUTING_API_TIMEOUT) as client:
                response = await client.get(url, params=params)
                response.raise_for_status()
                data = response.json()
                
                if data.get("status") == "OK" and data.get("rows"):
                    row = data["rows"][0]
                    elements = row.get("elements", [])
                    
                    for element in elements:
                        if element.get("status") == "OK":
                            distance = element.get("distance", {}).get("value")  # meters
                            duration = element.get("duration", {}).get("value")  # seconds
                            results.append({
                                "distance_meters": distance,
                                "duration_seconds": duration,
                                "status": "OK"
                            })
                        else:
                            results.append({
                                "distance_meters": None,
                                "duration_seconds": None,
                                "status": element.get("status", "UNKNOWN_ERROR")
                            })
        except Exception as e:
            print(f"Distance matrix error: {e}")
            # Return empty results for failed batch
            results = [{"distance_meters": None, "duration_seconds": None, "status": "ERROR"} 
                      for _ in destinations]
        
        return results
