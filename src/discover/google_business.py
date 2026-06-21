"""
Discover companies via SerpAPI Google Maps search.
Searches by industry + city across major Indian metros.
"""
import asyncio
from typing import AsyncIterator
import httpx
from src.core.config import settings
from src.core.logging import logger
from src.core.models import Company

INDUSTRIES = [
    "manufacturing company",
    "healthcare clinic",
    "IT services company",
    "logistics company",
    "education institute",
]

CITIES = ["Mumbai", "Delhi", "Bangalore", "Chennai", "Hyderabad", "Pune", "Ahmedabad"]

SERPAPI_URL = "https://serpapi.com/search"


async def _search(client: httpx.AsyncClient, query: str, location: str) -> list[dict]:
    params = {
        "engine": "google_local",
        "q": f"{query} {location} India",
        "location": f"{location}, India",
        "api_key": settings.SERPAPI_KEY,
        "hl": "en",
        "gl": "in",
    }
    try:
        resp = await client.get(SERPAPI_URL, params=params, timeout=15)
        resp.raise_for_status()
        return resp.json().get("local_results", [])
    except Exception as e:
        logger.error("serpapi_failed", query=query, location=location, error=str(e))
        return []


def _parse(result: dict, industry: str, city: str) -> Company | None:
    name = result.get("title", "").strip()
    if not name:
        return None
    website = result.get("website") or (result.get("links") or {}).get("website")
    return Company(
        name=name,
        website=website,
        industry=industry.replace(" company", "").replace(" institute", "").title(),
        location=result.get("address", city),
        source="google_maps",
        rating=result.get("rating"),
        reviews=result.get("reviews"),
    )


async def fetch_google_businesses(
    industries: list[str] = INDUSTRIES,
    cities: list[str] = CITIES,
) -> AsyncIterator[Company]:
    async with httpx.AsyncClient() as client:
        for city in cities:
            for industry in industries:
                results = await _search(client, industry, city)
                logger.info("serpapi_results", city=city, industry=industry, count=len(results))
                for r in results:
                    company = _parse(r, industry, city)
                    if company:
                        yield company
                await asyncio.sleep(0.5)  # respect rate limit
