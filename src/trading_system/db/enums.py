"""Enum definitions used by Phase 4 database models."""

from __future__ import annotations

from enum import StrEnum


class AssetClass(StrEnum):
    FOREX = "forex"
    CRYPTO = "crypto"
    METALS = "metals"
    US_STOCKS = "us_stocks"
    US_SECTOR_ETFS = "us_sector_etfs"
    NON_US_ETFS_STOCKS = "non_us_etfs_stocks"
    ENERGY = "energy"
    BONDS = "bonds"
    CURRENCY_INDEXES = "currency_indexes"


class RecordStatus(StrEnum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    DEPRECATED = "deprecated"


class MappingStatus(StrEnum):
    MAPPED = "mapped"
    UNMAPPED = "unmapped"
    NOT_APPLICABLE = "not_applicable"


class JobStatus(StrEnum):
    PLANNED = "planned"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"


class QualityStatus(StrEnum):
    VALID = "valid"
    WARNING = "warning"
    INVALID = "invalid"
    QUARANTINED = "quarantined"


class Severity(StrEnum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class SignalDirection(StrEnum):
    LONG = "long"
    SHORT = "short"
    FLAT = "flat"


class LineageRole(StrEnum):
    INPUT = "input"
    FILTER = "filter"
    NORMALIZATION = "normalization"
    REGIME = "regime"
    DIAGNOSTIC = "diagnostic"
