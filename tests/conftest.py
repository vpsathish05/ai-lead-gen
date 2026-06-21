import pytest
from src.core.models import EnrichedCompany, Signals


@pytest.fixture
def base_company() -> EnrichedCompany:
    return EnrichedCompany(name="Test Co", website="test.com", industry="Manufacturing")


@pytest.fixture
def no_signals() -> Signals:
    return Signals()


@pytest.fixture
def all_signals() -> Signals:
    return Signals(hiring=True, funding=True, expansion=True, seo_weakness=True, running_ads=True)
