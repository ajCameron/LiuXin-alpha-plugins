"""
Attach a shared conversion report to the object doing the converting.
"""

from __future__ import annotations

__stability__ = "stable"

from LiuXin_alpha_plugins.api.formats.report import (
    ConversionReport,
)


def ensure_conversion_report(
    holder: object | None,
    *,
    source_format: str | None = None,
    target_format: str | None = None,
    edge_name: str | None = None,
) -> ConversionReport:
    """
    Return the holder's conversion report, creating one if it has none.

    Plugins that take part in one conversion can call this with the same options object
    and add to the same report. A new report is stored as ``holder.conversion_report``.
    If the holder refuses the attribute, the report is still returned, but the next call
    creates another.


    :param holder: Object that carries the report, such as conversion options, or None
        for a report nobody else shares.
    :param source_format: Source format, used if the report has none.
    :param target_format: Target format, used if the report has none.
    :param edge_name: Conversion edge name, used if the report has none.
    :return: The existing or newly created report.
    """
    report = getattr(holder, "conversion_report", None)
    if isinstance(report, ConversionReport):
        report.apply_context_defaults(
            source_format=source_format,
            target_format=target_format,
            edge_name=edge_name,
        )
        return report

    report = ConversionReport(
        source_format=source_format,
        target_format=target_format,
        edge_name=edge_name,
    )
    if holder is not None:
        try:
            setattr(holder, "conversion_report", report)
        except Exception:
            pass
    return report


__all__ = [
    "ensure_conversion_report",
]
