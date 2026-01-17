# optional: LLM-based extraction from webpages/snippets

from typing import List, Dict, Any, Optional


async def extract_provider_data(
    raw_text: str,
    llm_api_key: Optional[str] = None
) -> Dict[str, Any]:
    """
    Extract structured provider data from unstructured text using LLM.
    Placeholder for MVP - would use OpenAI, Anthropic, etc.
    """
    # Placeholder implementation
    # Would use LLM to extract: name, address, phone, rating, services, etc.
    return {}
