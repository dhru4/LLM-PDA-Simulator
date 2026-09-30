"""Deterministic integer-only device clock mapping."""
from __future__ import annotations

from math import gcd
from typing import Optional

from .device_contracts import ClockDomain, ClockMapping, MappedTimestamp


def round_half_even_ratio(numerator: int, denominator: int) -> int:
    """Return numerator/denominator rounded to nearest, ties to even."""
    if denominator <= 0:
        raise ValueError("denominator must be positive.")
    sign = -1 if numerator < 0 else 1
    quotient, remainder = divmod(abs(numerator), denominator)
    twice = remainder * 2
    if twice > denominator or (twice == denominator and quotient % 2):
        quotient += 1
    return sign * quotient


def normalize_mapping(mapping: ClockMapping) -> ClockMapping:
    factor = gcd(mapping.numerator, mapping.denominator)
    if factor == 1:
        return mapping
    values = mapping.__dict__.copy()
    values["numerator"] //= factor
    values["denominator"] //= factor
    return ClockMapping(**values)


def map_timestamp(
    source_timestamp_ns: int,
    host_receive_monotonic_ns: int,
    mapping: Optional[ClockMapping],
    *,
    connection_epoch: int,
    reset_epoch: int,
    expected_revision: Optional[int] = None,
) -> MappedTimestamp:
    reason = None
    if mapping is None:
        reason = "mapping_unavailable"
    elif not mapping.healthy:
        reason = "mapping_unhealthy"
    elif mapping.connection_epoch != connection_epoch:
        reason = "connection_epoch_mismatch"
    elif mapping.reset_epoch != reset_epoch:
        reason = "reset_epoch_mismatch"
    elif expected_revision is not None and mapping.revision != expected_revision:
        reason = "mapping_revision_mismatch"
    else:
        low = mapping.valid_from_ns - mapping.maximum_extrapolation_ns
        high = mapping.valid_until_ns + mapping.maximum_extrapolation_ns
        if source_timestamp_ns < low or source_timestamp_ns > high:
            reason = "mapping_interval_exceeded"
    if reason is not None:
        return MappedTimestamp(source_timestamp_ns, host_receive_monotonic_ns, None, None, None, False, reason)

    mapping = normalize_mapping(mapping)
    delta = source_timestamp_ns - mapping.source_anchor_ns
    mapped = mapping.target_anchor_ns + round_half_even_ratio(delta * mapping.numerator, mapping.denominator)
    drift = (abs(delta) * mapping.drift_uncertainty_ppb + 999_999_999) // 1_000_000_000
    uncertainty = mapping.base_uncertainty_ns + drift
    return MappedTimestamp(source_timestamp_ns, host_receive_monotonic_ns, mapped, mapping.revision, uncertainty, True, "valid")


def compose_mappings(first: ClockMapping, second: ClockMapping, *, revision: int) -> ClockMapping:
    if first.target_domain is not second.source_domain:
        raise ValueError("mapping domains do not compose.")
    if (first.connection_epoch, first.reset_epoch) != (second.connection_epoch, second.reset_epoch):
        raise ValueError("mapping epochs do not compose.")
    first_anchor_in_second = second.target_anchor_ns + round_half_even_ratio(
        (first.target_anchor_ns - second.source_anchor_ns) * second.numerator,
        second.denominator,
    )
    return normalize_mapping(ClockMapping(
        source_domain=first.source_domain,
        target_domain=second.target_domain,
        source_anchor_ns=first.source_anchor_ns,
        target_anchor_ns=first_anchor_in_second,
        numerator=first.numerator * second.numerator,
        denominator=first.denominator * second.denominator,
        revision=revision,
        connection_epoch=first.connection_epoch,
        reset_epoch=first.reset_epoch,
        valid_from_ns=first.valid_from_ns,
        valid_until_ns=first.valid_until_ns,
        maximum_extrapolation_ns=min(first.maximum_extrapolation_ns, second.maximum_extrapolation_ns),
        base_uncertainty_ns=(
            (first.base_uncertainty_ns * second.numerator + second.denominator - 1)
            // second.denominator
            + second.base_uncertainty_ns
        ),
        drift_uncertainty_ppb=first.drift_uncertainty_ppb + second.drift_uncertainty_ppb,
        healthy=first.healthy and second.healthy,
        reason="valid" if first.healthy and second.healthy else "component_unhealthy",
    ))


__all__ = ["ClockDomain", "ClockMapping", "MappedTimestamp", "compose_mappings", "map_timestamp", "normalize_mapping", "round_half_even_ratio"]
