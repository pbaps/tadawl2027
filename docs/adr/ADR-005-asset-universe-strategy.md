# ADR-005: Asset Universe Strategy

## Status

Accepted

## Context

The project requires a broad multi-asset universe while avoiding premature provider integration or database seed workflows. Asset metadata must be reviewable and expandable.

## Decision

The official asset universe is configuration-driven and covers forex, crypto, metals, US stocks, US sector ETFs, non-US ETFs/stocks, energy assets, bonds, and currency indexes.

## Consequences

The universe can be reviewed and expanded without provider integrations or database seed workflows. Provider symbol verification and CFTC mapping verification remain future work.

## Stability

Stable
