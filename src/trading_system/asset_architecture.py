"""Configuration validation for Phase 2B official asset universe population.

This module intentionally performs validation only. It does not download data,
connect to external APIs, integrate with MT5/Yahoo/Dukascopy, create database
objects, or implement ingestion/trading logic.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

VALID_ASSET_CLASSES = {
    "forex",
    "crypto",
    "metals",
    "us_stocks",
    "us_sector_etfs",
    "non_us_etfs_stocks",
    "energy_assets",
    "bonds",
    "currency_indexes",
}

REQUIRED_PROVIDERS = {"dukascopy", "mt5", "yahoo_finance"}
REQUIRED_DERIVED_TIMEFRAMES = {"5m", "15m", "1h", "4h", "1d", "1w", "1mo"}

MINIMUM_ASSET_COUNTS = {
    "forex": 20,
    "crypto": 10,
    "metals": 10,
    "us_stocks": 10,
    "us_sector_etfs": 10,
    "non_us_etfs_stocks": 10,
    "energy_assets": 10,
    "bonds": 2,
    "currency_indexes": 2,
}

VALID_FEASIBILITY_STATUSES = {
    "available",
    "partially_available",
    "unavailable",
    "requires_paid_provider",
}

VALID_CFTC_STATUSES = {"mapped", "unmapped", "not_applicable"}
FORBIDDEN_CFTC_CODES = {"PLACEHOLDER_DO_NOT_TRADE", "TODO", "TBD", "UNKNOWN", "PLACEHOLDER"}


@dataclass(frozen=True)
class ValidationResult:
    """Result returned by architecture configuration validation."""

    is_valid: bool
    errors: tuple[str, ...]

    def raise_for_errors(self) -> None:
        """Raise ValueError when validation failed."""

        if not self.is_valid:
            raise ValueError("Invalid architecture configuration:\n" + "\n".join(self.errors))


def load_architecture_config(path: str | Path) -> dict[str, Any]:
    """Load an architecture YAML file."""

    with Path(path).open("r", encoding="utf-8") as file_handle:
        data = yaml.safe_load(file_handle)
    if not isinstance(data, dict):
        raise ValueError("Architecture configuration must be a YAML mapping.")
    return data


def validate_architecture_config(config: dict[str, Any]) -> ValidationResult:
    """Validate the Phase 2B asset universe configuration.

    Validation is intentionally scoped to static configuration consistency and official asset-universe population rules.
    """

    errors: list[str] = []
    _validate_timeframes(config, errors)
    _validate_providers(config, errors)
    _validate_assets(config, errors)
    _validate_feasibility(config, errors)
    _validate_source_priority(config, errors)
    return ValidationResult(is_valid=not errors, errors=tuple(errors))


def _validate_timeframes(config: dict[str, Any], errors: list[str]) -> None:
    strategy = config.get("canonical_timeframe_strategy", {})
    timeframes = config.get("timeframes", {})
    canonical = strategy.get("canonical_historical_timeframe")

    if not canonical:
        errors.append("canonical_timeframe_strategy.canonical_historical_timeframe is required.")
    elif canonical not in timeframes:
        errors.append(f"Canonical timeframe '{canonical}' is not defined in timeframes.")
    elif canonical != "1m":
        errors.append("Canonical historical timeframe must be '1m'.")

    for timeframe, definition in timeframes.items():
        if not isinstance(definition, dict):
            errors.append(f"Timeframe '{timeframe}' definition must be a mapping.")
            continue
        seconds = definition.get("seconds")
        category = definition.get("category")
        if category == "event":
            if seconds != 0:
                errors.append(f"Event timeframe '{timeframe}' must define seconds as 0.")
        elif category == "calendar_bar":
            if seconds != 0:
                errors.append(f"Calendar timeframe '{timeframe}' must define seconds as 0.")
        elif not isinstance(seconds, int) or seconds <= 0:
            errors.append(f"Bar timeframe '{timeframe}' must define a positive integer seconds value.")

    derived = strategy.get("derived_timeframes", [])
    if not isinstance(derived, list):
        errors.append("canonical_timeframe_strategy.derived_timeframes must be a list.")
        return

    missing_required = REQUIRED_DERIVED_TIMEFRAMES - set(derived)
    if missing_required:
        errors.append(f"Missing required derived timeframes: {sorted(missing_required)}.")

    for timeframe in derived:
        if timeframe not in timeframes:
            errors.append(f"Derived timeframe '{timeframe}' is not defined in timeframes.")


def _validate_providers(config: dict[str, Any], errors: list[str]) -> None:
    providers = config.get("providers", {})
    timeframes = config.get("timeframes", {})

    if not isinstance(providers, dict) or not providers:
        errors.append("providers must be a non-empty mapping.")
        return

    missing_providers = REQUIRED_PROVIDERS - set(providers)
    if missing_providers:
        errors.append(f"Missing required providers: {sorted(missing_providers)}.")

    for provider_id, provider in providers.items():
        if not isinstance(provider, dict):
            errors.append(f"Provider '{provider_id}' must be a mapping.")
            continue

        supported_classes = provider.get("supported_asset_classes", [])
        unknown_classes = set(supported_classes) - VALID_ASSET_CLASSES
        if unknown_classes:
            errors.append(f"Provider '{provider_id}' has unknown asset classes: {sorted(unknown_classes)}.")

        supported_timeframes = provider.get("supported_timeframes", [])
        unknown_timeframes = set(supported_timeframes) - set(timeframes)
        if unknown_timeframes:
            errors.append(f"Provider '{provider_id}' has undefined timeframes: {sorted(unknown_timeframes)}.")

        capabilities = provider.get("capabilities", {})
        required_capabilities = [
            "historical_support",
            "live_support",
            "minute_history_availability",
            "tick_availability",
            "historical_depth",
            "rate_limits",
            "authentication",
            "retry_requirements",
        ]
        for key in required_capabilities:
            if key not in capabilities:
                errors.append(f"Provider '{provider_id}' missing capability '{key}'.")


def _validate_assets(config: dict[str, Any], errors: list[str]) -> None:
    asset_universe = config.get("asset_universe", {})
    providers = config.get("providers", {})
    seen_asset_ids: set[str] = set()
    provider_symbols: dict[tuple[str, str], str] = {}

    for required_class, minimum_count in MINIMUM_ASSET_COUNTS.items():
        assets = asset_universe.get(required_class)
        if not isinstance(assets, list):
            errors.append(f"Required asset class '{required_class}' must be present as a list.")
        elif len(assets) < minimum_count:
            errors.append(
                f"Asset class '{required_class}' has {len(assets)} assets; minimum required is {minimum_count}."
            )

    for asset_class, assets in asset_universe.items():
        if asset_class not in VALID_ASSET_CLASSES:
            errors.append(f"Unknown asset class '{asset_class}'.")
            continue
        if not isinstance(assets, list):
            errors.append(f"Asset class '{asset_class}' must be a list.")
            continue

        for asset in assets:
            if not isinstance(asset, dict):
                errors.append(f"Asset in '{asset_class}' must be a mapping.")
                continue
            asset_id = asset.get("asset_id")
            if not asset_id:
                errors.append(f"Asset in '{asset_class}' is missing asset_id.")
                continue
            if asset_id in seen_asset_ids:
                errors.append(f"Duplicate asset_id '{asset_id}'.")
            seen_asset_ids.add(asset_id)

            if asset.get("asset_class") != asset_class:
                errors.append(f"Asset '{asset_id}' has asset_class '{asset.get('asset_class')}' but is listed under '{asset_class}'.")

            required_asset_fields = [
                "display_name",
                "asset_class",
                "base_currency",
                "quote_currency",
                "provider_symbols",
                "cftc",
                "data_source_feasibility",
                "notes",
            ]
            for field in required_asset_fields:
                if field not in asset:
                    errors.append(f"Asset '{asset_id}' is missing required field '{field}'.")

            symbols = asset.get("provider_symbols", {})
            for provider_id, symbol in symbols.items():
                if provider_id not in providers:
                    errors.append(f"Asset '{asset_id}' references unknown provider '{provider_id}'.")
                if symbol is None:
                    continue
                key = (provider_id, symbol)
                if key in provider_symbols:
                    errors.append(
                        f"Duplicate provider symbol '{symbol}' for provider '{provider_id}' "
                        f"used by '{provider_symbols[key]}' and '{asset_id}'."
                    )
                provider_symbols[key] = asset_id

            cftc = asset.get("cftc", {})
            status = cftc.get("mapping_status")
            code = cftc.get("commodity_code")
            if status not in VALID_CFTC_STATUSES:
                errors.append(f"Asset '{asset_id}' has invalid CFTC status '{status}'.")
            if isinstance(code, str) and code.strip().upper() in FORBIDDEN_CFTC_CODES:
                errors.append(f"Asset '{asset_id}' uses forbidden placeholder CFTC code '{code}'.")
            if status == "mapped" and not code:
                errors.append(f"Asset '{asset_id}' has CFTC status mapped but no code.")
            if status == "unmapped" and code is not None:
                errors.append(f"Asset '{asset_id}' has CFTC status unmapped but code is not null.")
            if status == "not_applicable" and code is not None:
                errors.append(f"Asset '{asset_id}' has CFTC code while status is not_applicable.")


def _validate_feasibility(config: dict[str, Any], errors: list[str]) -> None:
    matrix = config.get("data_source_feasibility_matrix", {})
    providers = config.get("providers", {})
    timeframes = config.get("timeframes", {})
    asset_ids = {
        asset.get("asset_id")
        for assets in config.get("asset_universe", {}).values()
        if isinstance(assets, list)
        for asset in assets
        if isinstance(asset, dict)
    }

    if not isinstance(matrix, dict) or not matrix:
        errors.append("data_source_feasibility_matrix must be a non-empty asset mapping.")
        return

    for asset_id, provider_entries in matrix.items():
        if asset_id not in asset_ids:
            errors.append(f"Feasibility matrix references unknown asset_id '{asset_id}'.")
        if not isinstance(provider_entries, dict):
            errors.append(f"Feasibility entry '{asset_id}' must map providers to timeframes.")
            continue
        missing_providers = set(providers) - set(provider_entries)
        if missing_providers:
            errors.append(f"Feasibility entry '{asset_id}' missing providers: {sorted(missing_providers)}.")
        for provider_id, timeframe_entries in provider_entries.items():
            if provider_id not in providers:
                errors.append(f"Feasibility entry '{asset_id}' references unknown provider '{provider_id}'.")
                continue
            if not isinstance(timeframe_entries, dict) or not timeframe_entries:
                errors.append(f"Feasibility entry '{asset_id}.{provider_id}' must map timeframes to entries.")
                continue
            missing_timeframes = set(timeframes) - set(timeframe_entries)
            if missing_timeframes:
                errors.append(
                    f"Feasibility entry '{asset_id}.{provider_id}' missing timeframes: {sorted(missing_timeframes)}."
                )
            for timeframe, entry in timeframe_entries.items():
                if timeframe not in timeframes:
                    errors.append(
                        f"Feasibility entry '{asset_id}.{provider_id}' references unknown timeframe '{timeframe}'."
                    )
                if not isinstance(entry, dict):
                    errors.append(f"Feasibility entry '{asset_id}.{provider_id}.{timeframe}' must be a mapping.")
                    continue
                status = entry.get("status")
                if status not in VALID_FEASIBILITY_STATUSES:
                    errors.append(
                        f"Feasibility entry '{asset_id}.{provider_id}.{timeframe}' has invalid status '{status}'."
                    )
                if "remarks" not in entry:
                    errors.append(f"Feasibility entry '{asset_id}.{provider_id}.{timeframe}' missing remarks.")


def _validate_source_priority(config: dict[str, Any], errors: list[str]) -> None:
    policy = config.get("source_priority_policy", {})
    providers = config.get("providers", {})
    asset_ids = {
        asset.get("asset_id")
        for assets in config.get("asset_universe", {}).values()
        if isinstance(assets, list)
        for asset in assets
        if isinstance(asset, dict)
    }

    global_priority = policy.get("global_priority", [])
    _validate_priority_list("source_priority_policy.global_priority", global_priority, providers, errors)

    class_overrides = policy.get("asset_class_priority_overrides", {})
    if not isinstance(class_overrides, dict):
        errors.append("source_priority_policy.asset_class_priority_overrides must be a mapping.")
    else:
        for asset_class, priority in class_overrides.items():
            if asset_class not in VALID_ASSET_CLASSES:
                errors.append(f"Source priority class override references unknown asset class '{asset_class}'.")
            _validate_priority_list(
                f"source_priority_policy.asset_class_priority_overrides.{asset_class}",
                priority,
                providers,
                errors,
            )

    asset_overrides = policy.get("asset_priority_overrides", {})
    if not isinstance(asset_overrides, dict):
        errors.append("source_priority_policy.asset_priority_overrides must be a mapping.")
    else:
        for asset_id, priority in asset_overrides.items():
            if asset_id not in asset_ids:
                errors.append(f"Source priority asset override references unknown asset_id '{asset_id}'.")
            _validate_priority_list(
                f"source_priority_policy.asset_priority_overrides.{asset_id}",
                priority,
                providers,
                errors,
            )

    fallback = policy.get("fallback_behavior")
    if fallback not in {"next_provider", "fail_fast", "manual_review"}:
        errors.append("source_priority_policy.fallback_behavior must be next_provider, fail_fast, or manual_review.")


def _validate_priority_list(
    path: str,
    priority: Any,
    providers: dict[str, Any],
    errors: list[str],
) -> None:
    if not isinstance(priority, list) or not priority:
        errors.append(f"{path} must be a non-empty provider list.")
        return

    seen: set[str] = set()
    for provider_id in priority:
        if provider_id not in providers:
            errors.append(f"{path} references unknown provider '{provider_id}'.")
        if provider_id in seen:
            errors.append(f"{path} duplicates provider '{provider_id}'.")
        seen.add(provider_id)
