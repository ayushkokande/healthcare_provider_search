# API keys, defaults, constants

import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Application settings and configuration"""
    
    # API Keys
    GOOGLE_API_KEY: Optional[str] = os.getenv("GOOGLE_API_KEY")
    
    # Default values
    DEFAULT_MAX_COMMUTE_MINUTES = 30
    DEFAULT_MAX_RESULTS = 5
    DEFAULT_TRANSPORT_MODE = "transit"
    DEFAULT_RANKING_MODE = "best_overall"
    
    # Ranking weights (default for best_overall)
    DEFAULT_RATING_WEIGHT = 0.55
    DEFAULT_COMMUTE_WEIGHT = 0.25
    DEFAULT_REVIEW_VOLUME_WEIGHT = 0.20
    
    # API settings
    PLACES_API_TIMEOUT = 10
    ROUTING_API_TIMEOUT = 10
    GEOCODING_API_TIMEOUT = 5
    
    # Cache settings (if implemented)
    CACHE_ENABLED = os.getenv("CACHE_ENABLED", "false").lower() == "true"
    CACHE_TTL_MINUTES = 10
    
    # Search settings
    MAX_SEARCH_RADIUS_METERS = 50000  # 50km max search radius
    PLACES_SEARCH_LIMIT = 20  # Fetch more candidates than needed for filtering


settings = Settings()
