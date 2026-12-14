"""
Helpers for conversion reports.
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
    Perform the ensure conversion report operation under explicit file-format and conversion rules.

    Example:
        Exercise ensure conversion report through a regression in the LiuXin-alpha repository::

            python -m pytest -q tests/file_formats/conversion/test_conversion_top_level_smoke.py


    :param holder: Value supplied for holder under the utility contract.
    :param source_format: Value supplied for source format under the utility contract.
    :param target_format: Value supplied for target format under the utility contract.
    :param edge_name: Value supplied for edge name under the utility contract.
    :return: The normalized value, metadata record, path, stream result or collection
        described above.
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
