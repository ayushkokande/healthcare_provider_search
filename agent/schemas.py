# Pydantic models for inputs/outputs

from datetime import datetime
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class ServiceType(str, Enum):
    """Healthcare service types"""
    URGENT_CARE = "urgent_care"
    PRIMARY_CARE = "primary_care"
    DENTIST = "dentist"
    DERMATOLOGIST = "dermatologist"
    THERAPIST = "therapist"
    LAB = "lab"
    PEDIATRICS = "pediatrics"


class TransportMode(str, Enum):
    """Transportation modes for routing"""
    DRIVING = "driving"
    TRANSIT = "transit"
    WALKING = "walking"


class RankingMode(str, Enum):
    """Ranking strategies"""
    BEST_OVERALL = "best_overall"
    CLOSEST = "closest"
    BEST_RATED = "best_rated"


class SoftConstraint(str, Enum):
    """Soft constraints that can be weighted by user"""
    RATING = "rating"
    COMMUTE_TIME = "commute_time"
    REVIEW_VOLUME = "review_volume"
    SOURCE_TRUST = "source_trust"


class SearchRequest(BaseModel):
    """User search request"""
    service_type: ServiceType
    location_input: str = Field(..., description="User text location or lat/lng")
    transport_mode: TransportMode = TransportMode.TRANSIT
    max_commute_minutes: int = Field(default=30, ge=1, le=240)
    max_results: int = Field(default=5, ge=1, le=20)
    open_now: bool = True
    insurance: Optional[str] = None
    required_services: Optional[List[str]] = Field(default_factory=list)
    ranking_mode: RankingMode = RankingMode.BEST_OVERALL
    soft_constraints: Optional[dict[SoftConstraint, float]] = Field(
        default_factory=dict,
        description="Custom weights for soft constraints (should sum to 1.0)"
    )


class ProviderCandidate(BaseModel):
    """Raw provider candidate from search"""
    id: Optional[str] = None
    place_id: Optional[str] = None
    name: str
    address: Optional[str] = None
    lat: Optional[float] = None
    lng: Optional[float] = None
    rating: Optional[float] = Field(None, ge=0, le=5)
    review_count: Optional[int] = Field(None, ge=0)
    phone: Optional[str] = None
    website: Optional[str] = None
    open_now: Optional[bool] = None  # True, False, or None (unknown)
    services_tags: List[str] = Field(default_factory=list)
    source_url: Optional[str] = None
    source_type: str = Field(default="unknown", description="e.g., 'google_places', 'web_search'")


class RouteInfo(BaseModel):
    """Routing information for a provider"""
    distance_meters: Optional[int] = None
    duration_seconds: Optional[int] = None
    mode: TransportMode
    retrieved_at: datetime = Field(default_factory=datetime.now)


class ProviderResult(BaseModel):
    """Final provider result with routing and validation"""
    provider: ProviderCandidate
    route: Optional[RouteInfo] = None
    reachable: bool = False
    failures: List[str] = Field(default_factory=list)
    score: Optional[float] = None
    explanation: Optional[str] = None


class SearchResponse(BaseModel):
    """Complete search response"""
    request: SearchRequest
    results: List[ProviderResult] = Field(default_factory=list)
    unreachable: List[ProviderResult] = Field(default_factory=list)
    execution_time_seconds: Optional[float] = None
    errors: List[str] = Field(default_factory=list)
