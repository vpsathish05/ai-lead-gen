"""
Stage 1 — Discover
Collect raw company records from multiple sources.
Each source implements the DiscoverSource protocol.
"""
from abc import ABC, abstractmethod
from typing import AsyncIterator
from src.core.models import Company


class DiscoverSource(ABC):
    async def fetch(self) -> AsyncIterator[Company]:
        """Yield Company records from this source."""
        raise NotImplementedError
        yield  # makes it an async generator


class MCASource(DiscoverSource):
    async def fetch(self) -> AsyncIterator[Company]:
        # TODO: integrate MCA open data API
        raise NotImplementedError
        yield


class UdyamSource(DiscoverSource):
    async def fetch(self) -> AsyncIterator[Company]:
        # TODO: integrate Udyam registration portal
        raise NotImplementedError
        yield


class GoogleBusinessSource(DiscoverSource):
    async def fetch(self) -> AsyncIterator[Company]:
        from src.discover.google_business import fetch_google_businesses
        async for company in fetch_google_businesses():
            yield company


class IndiaMARTSource(DiscoverSource):
    async def fetch(self) -> AsyncIterator[Company]:
        # TODO: integrate IndiaMART lead API
        raise NotImplementedError
        yield


class LinkedInSource(DiscoverSource):
    async def fetch(self) -> AsyncIterator[Company]:
        # TODO: integrate LinkedIn Company Search API
        raise NotImplementedError
        yield


SOURCES: list[DiscoverSource] = [
    MCASource(),
    UdyamSource(),
    GoogleBusinessSource(),
    IndiaMARTSource(),
    LinkedInSource(),
]
