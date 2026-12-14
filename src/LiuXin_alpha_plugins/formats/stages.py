"""
Helpers for conversion stages.
"""

from __future__ import annotations

__stability__ = "experimental"

from LiuXin_alpha_plugins.api.formats.stages import (
    HTMLStage,
    OEBStage,
)


def stage_position(stage: OEBStage | HTMLStage) -> int:
    """
    Give a stage's place in the run order of its own intermediate.

    Example:
        >>> stage_position(OEBStage.NORMALISE), stage_position(OEBStage.PACKAGE)
        (0, 5)


    :param stage: A stage of either intermediate.
    :return: Zero for the first stage to run, counting up in definition order.
    """
    return list(type(stage)).index(stage)


__all__ = [
    "stage_position",
]
