"""Tests for WO-014 historical download orchestrator."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import pytest

from trading_system.download import HistoricalDownloadJobManager, JobState
from trading_system.download.orchestrator import HistoricalDownloadOrchestrator
from trading_system.download.orchestrator_events import OrchestratorEventType
from trading_system.download.provider_selector import NoProviderAvailable, StaticProviderSelector
from trading_system.providers.dukascopy import DukascopyProvider
from trading_system.providers.mt5 import MT5Provider
from trading_system.providers.yahoo import YahooFinanceProvider

NOW = datetime(2026, 6, 28, 12, 0, tzinfo=UTC)
START = datetime(2026, 1, 1, tzinfo=UTC)
END = datetime(2026, 1, 2, tzinfo=UTC)
PROJECT_ROOT = Path(__file__).resolve().parents[2]


def make_manager_with_job(
    *,
    provider: str = "auto",
    asset: str = "EUR_USD",
    canonical_symbol: str = "EUR/USD",
    asset_class: str = "forex",
    timeframe: str = "1m",
    priority: int = 10,
) -> HistoricalDownloadJobManager:
    manager = HistoricalDownloadJobManager()
    job = manager.create_job(
        job_id="job-orchestrate",
        provider=provider,
        asset=asset,
        timeframe=timeframe,
        start_time=START,
        end_time=END,
        priority=priority,
        created_at=NOW,
    )
    manager._jobs[job.job_id] = job.__class__(
        job_id=job.job_id,
        provider=job.provider,
        asset=job.asset,
        timeframe=job.timeframe,
        start_time=job.start_time,
        end_time=job.end_time,
        priority=job.priority,
        state=job.state,
        created_at=job.created_at,
        attempt=job.attempt,
        max_attempts=job.max_attempts,
        metadata={"asset_class": asset_class, "canonical_symbol": canonical_symbol},
    )
    manager.enqueue(job.job_id, occurred_at=NOW)
    return manager


def make_selector(*, priority: tuple[str, ...] = ("dukascopy", "mt5", "yahoo")) -> StaticProviderSelector:
    return StaticProviderSelector(
        providers={
            "dukascopy": DukascopyProvider(),
            "mt5": MT5Provider(),
            "yahoo": YahooFinanceProvider(),
        },
        priority_policy=priority,
    )


def test_provider_selector_uses_priority_policy_for_auto_jobs() -> None:
    manager = make_manager_with_job(provider="auto", canonical_symbol="EUR/USD", asset_class="forex")
    selector = make_selector(priority=("mt5", "dukascopy", "yahoo"))
    result = HistoricalDownloadOrchestrator(job_manager=manager, provider_selector=selector).orchestrate_next(
        occurred_at=NOW
    )

    assert result is not None
    assert result.provider_id == "mt5"
    assert result.provider_symbol == "EURUSD"
    assert result.reservation.provider_id == "mt5"
    assert manager.get_job("job-orchestrate").state is JobState.RUNNING


def test_requested_provider_limits_selection_to_that_provider() -> None:
    manager = make_manager_with_job(provider="yahoo", asset="BTC_USD", canonical_symbol="BTC/USD", asset_class="crypto")
    result = HistoricalDownloadOrchestrator(job_manager=manager, provider_selector=make_selector()).orchestrate_next(
        occurred_at=NOW
    )

    assert result is not None
    assert result.provider_id == "yahoo"
    assert result.provider_symbol == "BTC-USD"


def test_capability_validation_rejects_unsupported_asset_class_and_selects_next_provider() -> None:
    manager = make_manager_with_job(provider="auto", asset="US500", canonical_symbol="US500", asset_class="indices")
    orchestrator = HistoricalDownloadOrchestrator(job_manager=manager, provider_selector=make_selector())

    result = orchestrator.orchestrate_next(occurred_at=NOW)

    assert result is not None
    assert result.provider_id == "mt5"
    rejected = [event for event in orchestrator.events if event.event_type is OrchestratorEventType.PROVIDER_REJECTED]
    assert rejected
    assert rejected[0].provider_id == "dukascopy"
    assert "asset class unsupported" in (rejected[0].reason or "")


def test_timeframe_capability_validation_rejects_unsupported_provider() -> None:
    manager = make_manager_with_job(provider="dukascopy", canonical_symbol="EUR/USD", asset_class="forex", timeframe="1w")
    orchestrator = HistoricalDownloadOrchestrator(job_manager=manager, provider_selector=make_selector())

    with pytest.raises(NoProviderAvailable):
        orchestrator.orchestrate_next(occurred_at=NOW)

    assert manager.get_job("job-orchestrate").state is JobState.FAILED
    assert orchestrator.events[-1].event_type is OrchestratorEventType.ORCHESTRATION_COMPLETED
    assert orchestrator.events[-1].reason == "provider selection failed"


def test_orchestration_events_are_emitted_in_expected_order() -> None:
    manager = make_manager_with_job(provider="auto", canonical_symbol="EUR/USD", asset_class="forex")
    orchestrator = HistoricalDownloadOrchestrator(job_manager=manager, provider_selector=make_selector())

    result = orchestrator.orchestrate_next(occurred_at=NOW)

    assert result is not None
    assert [event.event_type for event in orchestrator.events] == [
        OrchestratorEventType.PROVIDER_SELECTED,
        OrchestratorEventType.JOB_ASSIGNED,
        OrchestratorEventType.ORCHESTRATION_COMPLETED,
    ]
    assert orchestrator.reservations[result.job_id].provider_id == result.provider_id


def test_orchestrator_returns_none_when_no_queued_job_exists() -> None:
    manager = HistoricalDownloadJobManager()
    orchestrator = HistoricalDownloadOrchestrator(job_manager=manager, provider_selector=make_selector())

    assert orchestrator.orchestrate_next(occurred_at=NOW) is None
    assert orchestrator.events == ()


def test_orchestrator_does_not_call_provider_external_methods() -> None:
    class GuardedDukascopyProvider(DukascopyProvider):
        def download_history(self, request):  # type: ignore[no-untyped-def]
            raise AssertionError("download_history must not be called")

        def download_ticks(self, request):  # type: ignore[no-untyped-def]
            raise AssertionError("download_ticks must not be called")

        def fetch_metadata(self, scope=None):  # type: ignore[no-untyped-def]
            raise AssertionError("fetch_metadata must not be called")

    manager = make_manager_with_job(provider="dukascopy", canonical_symbol="EUR/USD", asset_class="forex")
    selector = StaticProviderSelector(providers={"dukascopy": GuardedDukascopyProvider()}, priority_policy=("dukascopy",))

    result = HistoricalDownloadOrchestrator(job_manager=manager, provider_selector=selector).orchestrate_next(
        occurred_at=NOW
    )

    assert result is not None
    assert result.provider_id == "dukascopy"


def test_provider_selector_rejects_unknown_priority_provider() -> None:
    with pytest.raises(ValueError, match="unknown providers"):
        StaticProviderSelector(providers={"dukascopy": DukascopyProvider()}, priority_policy=("dukascopy", "missing"))


def test_download_orchestrator_source_contains_no_forbidden_integrations() -> None:
    forbidden = (
        "import requests",
        "from requests",
        "import httpx",
        "from httpx",
        "import aiohttp",
        "from aiohttp",
        "import MetaTrader5",
        "import yfinance",
        "import yahooquery",
        "import psycopg",
        "import psycopg2",
        "import threading",
        "import multiprocessing",
        "pandas.read_csv",
        "pyarrow",
        "sqlalchemy.create_engine",
    )
    files = sorted((PROJECT_ROOT / "src" / "trading_system" / "download").glob("*.py"))
    combined = "\n".join(path.read_text(encoding="utf-8") for path in files)

    for token in forbidden:
        assert token not in combined, f"Forbidden token {token!r} found in download package"
