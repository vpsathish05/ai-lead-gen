"""
Stage 1 — Discover
Collect raw company records from multiple sources.
Each source implements the DiscoverSource protocol.
"""
from abc import ABC, abstractmethod
from typing import AsyncIterator
from src.core.models import Company


class DiscoverSource(ABC):
    @abstractmethod
    async def fetch(self) -> AsyncIterator[Company]:
        """Yield Company records from this source."""
        ...


class MCASource(DiscoverSource):
    async def fetch(self) -> AsyncIterator[Company]:
        # TODO: integrate MCA open data API
        raise NotImplementedError


class UdyamSource(DiscoverSource):
    async def fetch(self) -> AsyncIterator[Company]:
        # TODO: integrate Udyam registration portal
        raise NotImplementedError


class GoogleBusinessSource(DiscoverSource):
    async def fetch(self) -> AsyncIterator[Company]:
        # TODO: integrate Google Places API
        raise NotImplementedError


class IndiaMARTSource(DiscoverSource):
    async def fetch(self) -> AsyncIterator[Company]:
        # TODO: integrate IndiaMART lead API
        raise NotImplementedError


class LinkedInSource(DiscoverSource):
    async def fetch(self) -> AsyncIterator[Company]:
        # TODO: integrate LinkedIn Company Search API
        raise NotImplementedError


SOURCES: list[DiscoverSource] = [
    MCASource(),
    UdyamSource(),
    GoogleBusinessSource(),
    IndiaMARTSource(),
    LinkedInSource(),
]
