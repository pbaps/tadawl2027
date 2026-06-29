"""SQLAlchemy 2.x declarative models for Phase 4 database schema implementation.

These models implement the approved Phase 3/CO-004 architecture only. They do not
perform database connections, ingestion, provider integration, feature computation,
or trading-signal generation.
"""

from __future__ import annotations

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Index, Integer, JSON, Numeric, String, UniqueConstraint
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from trading_system.db.base import Base
from trading_system.db.enums import AssetClass, JobStatus, LineageRole, MappingStatus, QualityStatus, RecordStatus, Severity, SignalDirection

APPROVED_SCHEMAS = ("ref", "market_raw", "market_clean", "market_live", "ingestion", "quality", "features", "signals", "audit", "config")

class RefAsset(Base):
    """Canonical tradable instrument metadata sourced from the approved asset universe."""

    __tablename__ = "asset"
    __table_args__ = (
        UniqueConstraint("display_name"),
        Index("ix_asset_class_status", "asset_class", "status"),
        {"schema": "ref"},
    )

    asset_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    display_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    asset_class: Mapped[str | None] = mapped_column(SAEnum(AssetClass, name="assetclass_enum", native_enum=False), nullable=True)
    base_currency: Mapped[str | None] = mapped_column(String(255), nullable=True)
    quote_currency: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[str | None] = mapped_column(SAEnum(RecordStatus, name="recordstatus_enum", native_enum=False), nullable=True)
    created_at: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)


class RefProvider(Base):
    """Data-provider registry supporting future providers without schema redesign."""

    __tablename__ = "provider"
    __table_args__ = (
        UniqueConstraint("provider_name"),
        {"schema": "ref"},
    )

    provider_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    provider_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    provider_type: Mapped[str | None] = mapped_column(String(255), nullable=True)
    capability_profile: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    status: Mapped[str | None] = mapped_column(SAEnum(RecordStatus, name="recordstatus_enum", native_enum=False), nullable=True)


class RefAssetProviderSymbol(Base):
    """Provider-specific symbols for each asset with effective dating and confidence notes."""

    __tablename__ = "asset_provider_symbol"
    __table_args__ = (
        UniqueConstraint("provider_id", "provider_symbol"),
        Index("ix_asset_provider_symbol_lookup", "provider_id", "provider_symbol"),
        {"schema": "ref"},
    )

    asset_provider_symbol_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    asset_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.asset.asset_id"), nullable=False)
    provider_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.provider.provider_id"), nullable=False)
    provider_symbol: Mapped[str | None] = mapped_column(String(255), nullable=True)
    symbol_status: Mapped[str | None] = mapped_column(SAEnum(RecordStatus, name="recordstatus_enum", native_enum=False), nullable=True)
    effective_from: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=True)
    effective_to: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=True)
    notes: Mapped[str | None] = mapped_column(String(255), nullable=True)
    asset = relationship("RefAsset")
    provider = relationship("RefProvider")


class RefTimeframe(Base):
    """Canonical and derived timeframe catalog."""

    __tablename__ = "timeframe"
    __table_args__ = (
        UniqueConstraint("timeframe_code"),
        {"schema": "ref"},
    )

    timeframe_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    timeframe_code: Mapped[str | None] = mapped_column(String(255), nullable=True)
    seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    category: Mapped[str | None] = mapped_column(String(255), nullable=True)
    is_canonical: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    aggregation_rule: Mapped[str | None] = mapped_column(String(255), nullable=True)


class RefExchange(Base):
    """Exchange or venue metadata for assets where exchange context matters."""

    __tablename__ = "exchange"
    __table_args__ = (
        UniqueConstraint("exchange_code"),
        {"schema": "ref"},
    )

    exchange_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    calendar_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.market_calendar.calendar_id"), nullable=False)
    exchange_code: Mapped[str | None] = mapped_column(String(255), nullable=True)
    display_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    timezone: Mapped[str | None] = mapped_column(String(255), nullable=True)
    country: Mapped[str | None] = mapped_column(String(255), nullable=True)
    calendar = relationship("RefMarketCalendar")


class RefMarketCalendar(Base):
    """Named trading calendar metadata used by future aggregation and session rules."""

    __tablename__ = "market_calendar"
    __table_args__ = (
        UniqueConstraint("calendar_code"),
        {"schema": "ref"},
    )

    calendar_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    calendar_code: Mapped[str | None] = mapped_column(String(255), nullable=True)
    timezone: Mapped[str | None] = mapped_column(String(255), nullable=True)
    session_policy_status: Mapped[str | None] = mapped_column(String(255), nullable=True)
    notes: Mapped[str | None] = mapped_column(String(255), nullable=True)


class RefAssetListing(Base):
    """Optional exchange/listing metadata for stocks, ETFs, futures-like instruments, and indices."""

    __tablename__ = "asset_listing"
    __table_args__ = (
        UniqueConstraint("asset_id", "exchange_id", "listing_symbol"),
        {"schema": "ref"},
    )

    asset_listing_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    asset_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.asset.asset_id"), nullable=False)
    exchange_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.exchange.exchange_id"), nullable=False)
    listing_symbol: Mapped[str | None] = mapped_column(String(255), nullable=True)
    listing_status: Mapped[str | None] = mapped_column(SAEnum(RecordStatus, name="recordstatus_enum", native_enum=False), nullable=True)
    primary_listing: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    asset = relationship("RefAsset")
    exchange = relationship("RefExchange")


class RefAssetCftcMapping(Base):
    """CFTC mapping state without invented commodity codes."""

    __tablename__ = "asset_cftc_mapping"
    __table_args__ = (
        {"schema": "ref"},
    )

    asset_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    mapping_status: Mapped[str | None] = mapped_column(SAEnum(MappingStatus, name="mappingstatus_enum", native_enum=False), nullable=True)
    commodity_code: Mapped[str | None] = mapped_column(String(255), nullable=True)
    verification_status: Mapped[str | None] = mapped_column(SAEnum(RecordStatus, name="recordstatus_enum", native_enum=False), nullable=True)
    notes: Mapped[str | None] = mapped_column(String(255), nullable=True)
    asset = relationship("RefAsset")


class MarketRawRawCandle(Base):
    """Immutable raw OHLCV bars as delivered by a provider, including provider metadata."""

    __tablename__ = "raw_candle"
    __table_args__ = (
        UniqueConstraint("asset_id", "provider_id", "timeframe_id", "observed_at", "raw_payload_hash"),
        Index("ix_raw_candle_series", "asset_id", "provider_id", "timeframe_id", "observed_at"),
        {"schema": "market_raw"},
    )

    raw_candle_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    asset_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.asset.asset_id"), nullable=False)
    provider_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.provider.provider_id"), nullable=False)
    timeframe_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.timeframe.timeframe_id"), nullable=False)
    ingestion_job_id: Mapped[str] = mapped_column(String(64), ForeignKey("ingestion.ingestion_job.ingestion_job_id"), nullable=False)
    provider_symbol: Mapped[str | None] = mapped_column(String(255), nullable=True)
    observed_at: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)
    open: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    high: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    low: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    close: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    volume: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    raw_payload_hash: Mapped[str | None] = mapped_column(String(255), nullable=True)
    asset = relationship("RefAsset")
    provider = relationship("RefProvider")
    timeframe = relationship("RefTimeframe")
    ingestion_job = relationship("IngestionIngestionJob")


class MarketRawRawTick(Base):
    """Optional immutable tick-level observations for providers/assets that support ticks."""

    __tablename__ = "raw_tick"
    __table_args__ = (
        {"schema": "market_raw"},
    )

    raw_tick_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    asset_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.asset.asset_id"), nullable=False)
    provider_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.provider.provider_id"), nullable=False)
    ingestion_job_id: Mapped[str] = mapped_column(String(64), ForeignKey("ingestion.ingestion_job.ingestion_job_id"), nullable=False)
    observed_at: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)
    bid: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    ask: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    last: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    volume: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    asset = relationship("RefAsset")
    provider = relationship("RefProvider")
    ingestion_job = relationship("IngestionIngestionJob")


class MarketCleanCleanCandle(Base):
    """Validated OHLCV bars normalized to canonical conventions and quality state."""

    __tablename__ = "clean_candle"
    __table_args__ = (
        UniqueConstraint("asset_id", "timeframe_id", "candle_time"),
        Index("ix_clean_candle_series", "asset_id", "timeframe_id", "candle_time"),
        {"schema": "market_clean"},
    )

    clean_candle_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    asset_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.asset.asset_id"), nullable=False)
    timeframe_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.timeframe.timeframe_id"), nullable=False)
    source_lineage_id: Mapped[str] = mapped_column(String(64), ForeignKey("market_clean.candle_lineage.source_lineage_id"), nullable=False)
    candle_time: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)
    open: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    high: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    low: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    close: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    volume: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    quality_status: Mapped[str | None] = mapped_column(SAEnum(QualityStatus, name="qualitystatus_enum", native_enum=False), nullable=True)
    asset = relationship("RefAsset")
    timeframe = relationship("RefTimeframe")
    source_lineage = relationship("MarketCleanCandleLineage")


class MarketCleanDerivedCandle(Base):
    """Higher-timeframe bars aggregated from clean canonical data."""

    __tablename__ = "derived_candle"
    __table_args__ = (
        UniqueConstraint("asset_id", "timeframe_id", "candle_time"),
        Index("ix_derived_candle_series", "asset_id", "timeframe_id", "candle_time"),
        {"schema": "market_clean"},
    )

    derived_candle_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    asset_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.asset.asset_id"), nullable=False)
    timeframe_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.timeframe.timeframe_id"), nullable=False)
    aggregation_run_id: Mapped[str] = mapped_column(String(64), ForeignKey("market_clean.aggregation_run.aggregation_run_id"), nullable=False)
    candle_time: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)
    open: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    high: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    low: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    close: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    volume: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    completeness_ratio: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    asset = relationship("RefAsset")
    timeframe = relationship("RefTimeframe")
    aggregation_run = relationship("MarketCleanAggregationRun")


class MarketCleanCandleLineage(Base):
    """Lineage linking clean candles back to raw provider observations and cleaning decisions."""

    __tablename__ = "candle_lineage"
    __table_args__ = (
        {"schema": "market_clean"},
    )

    source_lineage_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    cleaning_run_id: Mapped[str] = mapped_column(String(64), ForeignKey("market_clean.cleaning_run.cleaning_run_id"), nullable=False)
    raw_source_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    provider_priority_used: Mapped[str | None] = mapped_column(String(255), nullable=True)
    transformation_notes: Mapped[str | None] = mapped_column(String(255), nullable=True)
    cleaning_run = relationship("MarketCleanCleaningRun")


class MarketCleanCleaningRun(Base):
    """Batch-level metadata for cleaning and normalization operations."""

    __tablename__ = "cleaning_run"
    __table_args__ = (
        {"schema": "market_clean"},
    )

    cleaning_run_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    run_started_at: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=True)
    run_completed_at: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=True)
    ruleset_version: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[str | None] = mapped_column(SAEnum(JobStatus, name="jobstatus_enum", native_enum=False), nullable=True)


class MarketCleanAggregationRun(Base):
    """Batch metadata for deriving higher timeframes from clean canonical bars."""

    __tablename__ = "aggregation_run"
    __table_args__ = (
        {"schema": "market_clean"},
    )

    aggregation_run_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    source_timeframe_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.timeframe.timeframe_id"), nullable=False)
    target_timeframe_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.timeframe.timeframe_id"), nullable=False)
    calendar_policy_version: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[str | None] = mapped_column(SAEnum(JobStatus, name="jobstatus_enum", native_enum=False), nullable=True)
    source_timeframe = relationship("RefTimeframe")
    target_timeframe = relationship("RefTimeframe")


class MarketLiveLiveQuote(Base):
    """Latest or recent live quote snapshots separated from historical stores."""

    __tablename__ = "live_quote"
    __table_args__ = (
        Index("ix_live_quote_series", "asset_id", "provider_id", "observed_at"),
        {"schema": "market_live"},
    )

    live_quote_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    asset_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.asset.asset_id"), nullable=False)
    provider_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.provider.provider_id"), nullable=False)
    provider_symbol: Mapped[str | None] = mapped_column(String(255), nullable=True)
    observed_at: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)
    bid: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    ask: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    last: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    volume: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    received_at: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=True)
    asset = relationship("RefAsset")
    provider = relationship("RefProvider")


class MarketLiveLiveCandleBuffer(Base):
    """Transient in-progress live candles before acceptance into historical ingestion flow."""

    __tablename__ = "live_candle_buffer"
    __table_args__ = (
        {"schema": "market_live"},
    )

    live_candle_buffer_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    asset_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.asset.asset_id"), nullable=False)
    provider_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.provider.provider_id"), nullable=False)
    timeframe_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.timeframe.timeframe_id"), nullable=False)
    candle_time: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)
    open: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    high: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    low: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    close: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    volume: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    state: Mapped[str | None] = mapped_column(SAEnum(RecordStatus, name="recordstatus_enum", native_enum=False), nullable=True)
    asset = relationship("RefAsset")
    provider = relationship("RefProvider")
    timeframe = relationship("RefTimeframe")


class MarketLiveLiveSession(Base):
    """Provider live-stream session metadata and heartbeat state."""

    __tablename__ = "live_session"
    __table_args__ = (
        {"schema": "market_live"},
    )

    live_session_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    provider_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.provider.provider_id"), nullable=False)
    started_at: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=True)
    ended_at: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str | None] = mapped_column(SAEnum(RecordStatus, name="recordstatus_enum", native_enum=False), nullable=True)
    heartbeat_at: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=True)
    provider = relationship("RefProvider")


class IngestionIngestionJob(Base):
    """Planned or executed ingestion unit metadata without implementing ingestion itself."""

    __tablename__ = "ingestion_job"
    __table_args__ = (
        Index("ix_ingestion_job_status_lookup", "status", "provider_id", "asset_id", "timeframe_id"),
        {"schema": "ingestion"},
    )

    ingestion_job_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    provider_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.provider.provider_id"), nullable=False)
    asset_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.asset.asset_id"), nullable=False)
    timeframe_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.timeframe.timeframe_id"), nullable=False)
    job_type: Mapped[str | None] = mapped_column(String(255), nullable=True)
    range_start: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=True)
    range_end: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str | None] = mapped_column(SAEnum(JobStatus, name="jobstatus_enum", native_enum=False), nullable=True)
    priority: Mapped[int | None] = mapped_column(Integer, nullable=True)
    provider = relationship("RefProvider")
    asset = relationship("RefAsset")
    timeframe = relationship("RefTimeframe")


class IngestionIngestionAttempt(Base):
    """Attempt-level execution metadata for retry and failure analysis."""

    __tablename__ = "ingestion_attempt"
    __table_args__ = (
        {"schema": "ingestion"},
    )

    ingestion_attempt_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    ingestion_job_id: Mapped[str] = mapped_column(String(64), ForeignKey("ingestion.ingestion_job.ingestion_job_id"), nullable=False)
    attempt_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    started_at: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str | None] = mapped_column(SAEnum(JobStatus, name="jobstatus_enum", native_enum=False), nullable=True)
    error_class: Mapped[str | None] = mapped_column(String(255), nullable=True)
    ingestion_job = relationship("IngestionIngestionJob")


class IngestionIngestionCheckpoint(Base):
    """Provider/asset/timeframe checkpoint state for resumable future ingestion."""

    __tablename__ = "ingestion_checkpoint"
    __table_args__ = (
        {"schema": "ingestion"},
    )

    ingestion_checkpoint_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    provider_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.provider.provider_id"), nullable=False)
    asset_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.asset.asset_id"), nullable=False)
    timeframe_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.timeframe.timeframe_id"), nullable=False)
    last_successful_observed_at: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=True)
    checkpoint_state: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    provider = relationship("RefProvider")
    asset = relationship("RefAsset")
    timeframe = relationship("RefTimeframe")


class QualityValidationReport(Base):
    """Summary of validation results for a job, cleaning run, aggregation run, or time range."""

    __tablename__ = "validation_report"
    __table_args__ = (
        {"schema": "quality"},
    )

    validation_report_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    asset_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.asset.asset_id"), nullable=False)
    timeframe_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.timeframe.timeframe_id"), nullable=False)
    scope_type: Mapped[str | None] = mapped_column(String(255), nullable=True)
    scope_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    report_started_at: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=True)
    report_completed_at: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str | None] = mapped_column(SAEnum(JobStatus, name="jobstatus_enum", native_enum=False), nullable=True)
    summary: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    asset = relationship("RefAsset")
    timeframe = relationship("RefTimeframe")


class QualityDataQualityEvent(Base):
    """Atomic quality finding such as missing candles, duplicates, abnormal prices, or schema drift."""

    __tablename__ = "data_quality_event"
    __table_args__ = (
        Index("ix_quality_event_asset_time", "asset_id", "timeframe_id", "observed_at", "severity"),
        {"schema": "quality"},
    )

    data_quality_event_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    validation_report_id: Mapped[str] = mapped_column(String(64), ForeignKey("quality.validation_report.validation_report_id"), nullable=False)
    asset_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.asset.asset_id"), nullable=False)
    provider_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.provider.provider_id"), nullable=False)
    timeframe_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.timeframe.timeframe_id"), nullable=False)
    event_type: Mapped[str | None] = mapped_column(String(255), nullable=True)
    severity: Mapped[str | None] = mapped_column(SAEnum(Severity, name="severity_enum", native_enum=False), nullable=True)
    observed_at: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)
    details: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    validation_report = relationship("QualityValidationReport")
    asset = relationship("RefAsset")
    provider = relationship("RefProvider")
    timeframe = relationship("RefTimeframe")


class QualityMissingCandleGap(Base):
    """Normalized representation of contiguous missing candle intervals."""

    __tablename__ = "missing_candle_gap"
    __table_args__ = (
        {"schema": "quality"},
    )

    missing_candle_gap_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    asset_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.asset.asset_id"), nullable=False)
    timeframe_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.timeframe.timeframe_id"), nullable=False)
    provider_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.provider.provider_id"), nullable=False)
    gap_start: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=True)
    gap_end: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=True)
    expected_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    missing_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    resolution_status: Mapped[str | None] = mapped_column(SAEnum(RecordStatus, name="recordstatus_enum", native_enum=False), nullable=True)
    asset = relationship("RefAsset")
    timeframe = relationship("RefTimeframe")
    provider = relationship("RefProvider")


class FeaturesFeatureDefinition(Base):
    """Versioned feature definition metadata for returns, rolling statistics, lead-lag, correlations, z-scores, and stationarity diagnostics."""

    __tablename__ = "feature_definition"
    __table_args__ = (
        UniqueConstraint("feature_name", "version"),
        {"schema": "features"},
    )

    feature_definition_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    feature_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    feature_family: Mapped[str | None] = mapped_column(String(255), nullable=True)
    parameters: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    version: Mapped[str | None] = mapped_column(String(255), nullable=True)
    output_type: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[str | None] = mapped_column(SAEnum(RecordStatus, name="recordstatus_enum", native_enum=False), nullable=True)


class FeaturesFeatureRun(Base):
    """Feature computation run metadata and source data window."""

    __tablename__ = "feature_run"
    __table_args__ = (
        CheckConstraint("available_at >= as_of_time", name="available_after_as_of"),
        CheckConstraint("data_cutoff_time <= as_of_time", name="cutoff_not_after_as_of"),
        {"schema": "features"},
    )

    feature_run_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    feature_definition_id: Mapped[str] = mapped_column(String(64), ForeignKey("features.feature_definition.feature_definition_id"), nullable=False)
    source_timeframe_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.timeframe.timeframe_id"), nullable=False)
    range_start: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=True)
    range_end: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=True)
    run_started_at: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str | None] = mapped_column(SAEnum(JobStatus, name="jobstatus_enum", native_enum=False), nullable=True)
    as_of_time: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)
    data_cutoff_time: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)
    available_at: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)
    feature_definition = relationship("FeaturesFeatureDefinition")
    source_timeframe = relationship("RefTimeframe")


class FeaturesFeatureValue(Base):
    """Time-indexed feature values keyed by asset, timeframe, feature definition, and timestamp."""

    __tablename__ = "feature_value"
    __table_args__ = (
        UniqueConstraint("asset_id", "timeframe_id", "feature_definition_id", "feature_time", "as_of_time"),
        CheckConstraint("available_at >= as_of_time", name="available_after_as_of"),
        CheckConstraint("data_cutoff_time <= as_of_time", name="cutoff_not_after_as_of"),
        Index("ix_feature_value_lookup", "feature_definition_id", "asset_id", "timeframe_id", "feature_time"),
        {"schema": "features"},
    )

    feature_value_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    asset_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.asset.asset_id"), nullable=False)
    timeframe_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.timeframe.timeframe_id"), nullable=False)
    feature_definition_id: Mapped[str] = mapped_column(String(64), ForeignKey("features.feature_definition.feature_definition_id"), nullable=False)
    feature_run_id: Mapped[str] = mapped_column(String(64), ForeignKey("features.feature_run.feature_run_id"), nullable=False)
    feature_time: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)
    value_numeric: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    value_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    as_of_time: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)
    data_cutoff_time: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)
    available_at: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)
    asset = relationship("RefAsset")
    timeframe = relationship("RefTimeframe")
    feature_definition = relationship("FeaturesFeatureDefinition")
    feature_run = relationship("FeaturesFeatureRun")


class FeaturesPairFeatureValue(Base):
    """Pairwise feature storage for correlations, lead-lag, spreads, and cross-asset diagnostics."""

    __tablename__ = "pair_feature_value"
    __table_args__ = (
        UniqueConstraint("asset_id_left", "asset_id_right", "timeframe_id", "feature_definition_id", "feature_time", "as_of_time"),
        CheckConstraint("available_at >= as_of_time", name="available_after_as_of"),
        CheckConstraint("data_cutoff_time <= as_of_time", name="cutoff_not_after_as_of"),
        Index("ix_pair_feature_value_lookup", "feature_definition_id", "asset_id_left", "asset_id_right", "timeframe_id", "feature_time"),
        {"schema": "features"},
    )

    pair_feature_value_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    asset_id_left: Mapped[str] = mapped_column(String(64), ForeignKey("ref.asset.asset_id"), nullable=False)
    asset_id_right: Mapped[str] = mapped_column(String(64), ForeignKey("ref.asset.asset_id"), nullable=False)
    timeframe_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.timeframe.timeframe_id"), nullable=False)
    feature_definition_id: Mapped[str] = mapped_column(String(64), ForeignKey("features.feature_definition.feature_definition_id"), nullable=False)
    feature_time: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)
    value_numeric: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    value_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    as_of_time: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)
    data_cutoff_time: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)
    available_at: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)
    asset_left = relationship("RefAsset")
    asset_right = relationship("RefAsset")
    timeframe = relationship("RefTimeframe")
    feature_definition = relationship("FeaturesFeatureDefinition")


class FeaturesStationarityDiagnostic(Base):
    """Dedicated diagnostic outputs for stationarity tests and related metadata."""

    __tablename__ = "stationarity_diagnostic"
    __table_args__ = (
        CheckConstraint("available_at >= as_of_time", name="available_after_as_of"),
        CheckConstraint("data_cutoff_time <= as_of_time", name="cutoff_not_after_as_of"),
        {"schema": "features"},
    )

    stationarity_diagnostic_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    asset_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.asset.asset_id"), nullable=False)
    timeframe_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.timeframe.timeframe_id"), nullable=False)
    feature_run_id: Mapped[str] = mapped_column(String(64), ForeignKey("features.feature_run.feature_run_id"), nullable=False)
    diagnostic_time: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=True)
    method: Mapped[str | None] = mapped_column(String(255), nullable=True)
    statistic: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    p_value: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    conclusion: Mapped[str | None] = mapped_column(String(255), nullable=True)
    as_of_time: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)
    data_cutoff_time: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)
    available_at: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)
    asset = relationship("RefAsset")
    timeframe = relationship("RefTimeframe")
    feature_run = relationship("FeaturesFeatureRun")


class SignalsSignalModel(Base):
    """Versioned signal or model definition metadata independent of generated signals."""

    __tablename__ = "signal_model"
    __table_args__ = (
        UniqueConstraint("model_name", "model_version"),
        {"schema": "signals"},
    )

    signal_model_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    model_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    model_version: Mapped[str | None] = mapped_column(String(255), nullable=True)
    signal_family: Mapped[str | None] = mapped_column(String(255), nullable=True)
    parameters: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    status: Mapped[str | None] = mapped_column(SAEnum(RecordStatus, name="recordstatus_enum", native_enum=False), nullable=True)


class SignalsSignalRun(Base):
    """Signal generation run metadata and source feature window."""

    __tablename__ = "signal_run"
    __table_args__ = (
        CheckConstraint("available_at >= as_of_time", name="available_after_as_of"),
        CheckConstraint("data_cutoff_time <= as_of_time", name="cutoff_not_after_as_of"),
        {"schema": "signals"},
    )

    signal_run_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    signal_model_id: Mapped[str] = mapped_column(String(64), ForeignKey("signals.signal_model.signal_model_id"), nullable=False)
    range_start: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=True)
    range_end: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=True)
    run_started_at: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str | None] = mapped_column(SAEnum(JobStatus, name="jobstatus_enum", native_enum=False), nullable=True)
    as_of_time: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)
    data_cutoff_time: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)
    available_at: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)
    signal_model = relationship("SignalsSignalModel")


class SignalsGeneratedSignal(Base):
    """Generated signal values with confidence, direction, timestamps, and model lineage."""

    __tablename__ = "generated_signal"
    __table_args__ = (
        CheckConstraint("available_at >= as_of_time", name="available_after_as_of"),
        CheckConstraint("data_cutoff_time <= as_of_time", name="cutoff_not_after_as_of"),
        Index("ix_generated_signal_lookup", "asset_id", "timeframe_id", "signal_time", "signal_model_id"),
        {"schema": "signals"},
    )

    generated_signal_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    asset_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.asset.asset_id"), nullable=False)
    timeframe_id: Mapped[str] = mapped_column(String(64), ForeignKey("ref.timeframe.timeframe_id"), nullable=False)
    signal_model_id: Mapped[str] = mapped_column(String(64), ForeignKey("signals.signal_model.signal_model_id"), nullable=False)
    signal_run_id: Mapped[str] = mapped_column(String(64), ForeignKey("signals.signal_run.signal_run_id"), nullable=False)
    signal_time: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)
    direction: Mapped[str | None] = mapped_column(SAEnum(SignalDirection, name="signaldirection_enum", native_enum=False), nullable=True)
    strength: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    confidence: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    horizon: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[str | None] = mapped_column(SAEnum(RecordStatus, name="recordstatus_enum", native_enum=False), nullable=True)
    as_of_time: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)
    data_cutoff_time: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)
    available_at: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)
    asset = relationship("RefAsset")
    timeframe = relationship("RefTimeframe")
    signal_model = relationship("SignalsSignalModel")
    signal_run = relationship("SignalsSignalRun")


class SignalsSignalFeatureReference(Base):
    """Lineage table linking generated signals to the exact single-asset or pairwise feature values used to produce them."""

    __tablename__ = "signal_feature_reference"
    __table_args__ = (
        CheckConstraint(
            "((feature_value_id IS NOT NULL AND pair_feature_value_id IS NULL) "
            "OR (feature_value_id IS NULL AND pair_feature_value_id IS NOT NULL))",
            name="exactly_one_feature_lineage_target",
        ),
        {"schema": "signals"},
    )

    signal_feature_reference_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    generated_signal_id: Mapped[str] = mapped_column(String(64), ForeignKey("signals.generated_signal.generated_signal_id"), nullable=False)
    feature_definition_id: Mapped[str] = mapped_column(String(64), ForeignKey("features.feature_definition.feature_definition_id"), nullable=False)
    feature_value_id: Mapped[str | None] = mapped_column(String(64), ForeignKey("features.feature_value.feature_value_id"), nullable=True)
    pair_feature_value_id: Mapped[str | None] = mapped_column(String(64), ForeignKey("features.pair_feature_value.pair_feature_value_id"), nullable=True)
    contribution_weight: Mapped[float | None] = mapped_column(Numeric(20, 10), nullable=True)
    notes: Mapped[str | None] = mapped_column(String(255), nullable=True)
    lineage_role: Mapped[str | None] = mapped_column(SAEnum(LineageRole, name="lineagerole_enum", native_enum=False), nullable=True)
    generated_signal = relationship("SignalsGeneratedSignal")
    feature_definition = relationship("FeaturesFeatureDefinition")
    feature_value = relationship("FeaturesFeatureValue")
    pair_feature_value = relationship("FeaturesPairFeatureValue")


class AuditAuditEvent(Base):
    """Append-only audit events for configuration, validation, ingestion, and operational decisions."""

    __tablename__ = "audit_event"
    __table_args__ = (
        {"schema": "audit"},
    )

    audit_event_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    event_time: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=True)
    actor_type: Mapped[str | None] = mapped_column(String(255), nullable=True)
    actor_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    event_type: Mapped[str | None] = mapped_column(String(255), nullable=True)
    entity_ref: Mapped[str | None] = mapped_column(String(255), nullable=True)
    before_hash: Mapped[str | None] = mapped_column(String(255), nullable=True)
    after_hash: Mapped[str | None] = mapped_column(String(255), nullable=True)
    details: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class ConfigConfigurationVersion(Base):
    """Immutable configuration snapshots for asset universe, providers, priorities, and runtime policies."""

    __tablename__ = "configuration_version"
    __table_args__ = (
        UniqueConstraint("config_domain", "version_label"),
        {"schema": "config"},
    )

    configuration_version_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    audit_event_id: Mapped[str] = mapped_column(String(64), ForeignKey("audit.audit_event.audit_event_id"), nullable=False)
    config_domain: Mapped[str | None] = mapped_column(String(255), nullable=True)
    version_label: Mapped[str | None] = mapped_column(String(255), nullable=True)
    content_hash: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=False)
    created_by: Mapped[str | None] = mapped_column(String(255), nullable=True)
    activation_status: Mapped[str | None] = mapped_column(SAEnum(RecordStatus, name="recordstatus_enum", native_enum=False), nullable=True)
    audit_event = relationship("AuditAuditEvent")


class ConfigActiveConfiguration(Base):
    """Current active configuration pointer per domain."""

    __tablename__ = "active_configuration"
    __table_args__ = (
        UniqueConstraint("config_domain"),
        {"schema": "config"},
    )

    active_configuration_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    configuration_version_id: Mapped[str] = mapped_column(String(64), ForeignKey("config.configuration_version.configuration_version_id"), nullable=False)
    config_domain: Mapped[str | None] = mapped_column(String(255), nullable=True)
    activated_at: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=True)
    activated_by: Mapped[str | None] = mapped_column(String(255), nullable=True)
    configuration_version = relationship("ConfigConfigurationVersion")


