"""
Shared record, availability and call context for file-format providers.

Every capability base class derives from :class:`Provider`. The record a
provider declares is a set of class attributes, so it can be read without
creating an instance. Declaring a provider has no side effects; a declaration
is checked when the class is registered, by
:func:`LiuXin_alpha_plugins.formats.base.validate_provider_class`.
"""

from __future__ import annotations

__stability__ = "stable"

import abc
import logging
import re
from abc import ABC
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, ClassVar, Self

if TYPE_CHECKING:
    from LiuXin_alpha_plugins.api.formats.report import ConversionReport


def _normalize_format_name(format_name: str) -> str:
    """
    Return the canonical spelling of a format name: trimmed, lower case, no leading dot.

    Format registries, conversion edges and provider declarations compare names in
    this form.

    Example:
        >>> _normalize_format_name(" .EPUB ")
        'epub'

    :param format_name: A format name or file extension, with or without a dot.
    :return: The normalized name.
    """
    return str(format_name).strip().lower().removeprefix(".")


PROVIDER_ID_PATTERN = re.compile(r"[a-z0-9]+(?:[._-][a-z0-9]+)*")
"""A lower-case dotted name: letters and digits joined by ``.``, ``_`` or ``-``."""


# Todo: What is a Provider class? This is not inherently obvious. Providing what? If it is a more generic class it shouldn't be here
class ProviderDefinitionError(TypeError):
    """
    Report a provider class whose declared record is missing or malformed.

    The message names the class and the attribute at fault. It is a
    :class:`TypeError` because the mistake is in how the class was written,
    not in a value passed at run time.

    Example:
        >>> try:
        ...     raise ProviderDefinitionError("Demo.provider_id must be set")
        ... except TypeError as error:
        ...     print(error)
        Demo.provider_id must be set
    """


@dataclass(frozen=True, slots=True)
class ProviderAvailability:
    """
    Say whether a provider can run here, and if not, why.

    A provider that needs an optional package or an external tool reports its
    absence through this value, so that an unusable provider can explain
    itself and is never mistaken for one that ran and produced nothing.

    Example:
        >>> ProviderAvailability.ready().available
        True
        >>> ProviderAvailability.missing("pdftohtml is not installed").reason
        'pdftohtml is not installed'


    :param available: ``True`` when the provider can be used.
    :param reason: Why it cannot be used; required when unavailable and
        absent when available.
    """

    available: bool
    reason: str | None = None

    def __post_init__(self: Self) -> None:
        """
        Reject a reason on an available provider and silence on an unavailable one.

        Example:
            >>> ProviderAvailability(False)
            Traceback (most recent call last):
            ...
            ValueError: an unavailable provider must give a reason


        :return: ``None``.
        :raises ValueError: If the two fields contradict each other.
        """
        if self.available and self.reason is not None:
            raise ValueError("an available provider has no reason to report")
        if not self.available and not (self.reason and self.reason.strip()):
            raise ValueError("an unavailable provider must give a reason")

    @classmethod
    def ready(cls: type[Self]) -> ProviderAvailability:
        """
        Build the value for a provider that can be used.

        Example:
            >>> ProviderAvailability.ready()
            ProviderAvailability(available=True, reason=None)


        :return: An available result with no reason.
        """
        return cls(True)

    @classmethod
    def missing(cls: type[Self], reason: str) -> ProviderAvailability:
        """
        Build the value for a provider that cannot be used.

        Example:
            >>> ProviderAvailability.missing("needs the conversion extra").available
            False


        :param reason: What is absent, in words a person can act on.
        :return: An unavailable result carrying ``reason``.
        """
        return cls(False, reason)


@dataclass(frozen=True, slots=True)
class ProviderContext:
    """
    Carry what a provider needs for one call.

    A provider reads its options, logs and reports losses through this value.
    It may create files only under ``work_dir`` and at any target path it is
    given, and it must not depend on or change the process working directory:
    two calls with different work folders must not be able to disturb each
    other.

    Example:
        >>> import logging, pathlib
        >>> from LiuXin_alpha_plugins.api.formats.report import ConversionReport
        >>> context = ProviderContext(
        ...     work_dir=pathlib.Path.cwd(),
        ...     options={"max_levels": 5},
        ...     log=logging.getLogger("example"),
        ...     report=ConversionReport(),
        ... )
        >>> context.options["max_levels"]
        5


    :param work_dir: A folder owned by this call for scratch files.
    :param options: Settings for this call, by name.
    :param log: Where the provider writes messages for a person.
    :param report: Where the provider records warnings and losses.
    """

    work_dir: Path
    options: Mapping[str, object]
    log: logging.Logger
    report: ConversionReport


class Provider(ABC):
    """
    Declare the record every file-format provider carries.

    The record is class attributes, so a registry can list, order and describe
    providers without creating them. A subclass sets ``provider_id``,
    ``version`` and ``licence``, and may set ``priority`` and ``requires``.
    Capability base classes add the attributes their kind of work needs.

    A provider with a higher ``priority`` is preferred. ``requires`` names the
    optional packages or external tools the provider cannot work without; it
    is descriptive, and :meth:`availability` is what decides.

    Example:
        >>> from LiuXin_alpha_plugins.formats.base import ProviderBase
        >>> class Demo(ProviderBase):
        ...     provider_id = "demo.example"
        ...     version = "1"
        ...     licence = "GPL-3.0-only"
        >>> Demo.priority, Demo.availability().available
        (0, True)
    """

    provider_id: ClassVar[str]
    version: ClassVar[str]
    licence: ClassVar[str]
    priority: ClassVar[int] = 0
    requires: ClassVar[tuple[str, ...]] = ()

    @classmethod
    @abc.abstractmethod
    def availability(cls: type[Self]) -> ProviderAvailability:
        """
        Report whether this provider can run on this computer.

        A provider that needs an optional library or program looks for it here, and
        names what is missing. The check should be quick and should not raise just
        because something is not installed. ``ProviderBase`` always answers that the
        provider can run.

        Example:
            >>> from LiuXin_alpha_plugins.formats.base import ProviderBase
            >>> class Demo(ProviderBase):
            ...     provider_id = "demo.example"
            ...     version = "1"
            ...     licence = "GPL-3.0-only"
            >>> Demo.availability()
            ProviderAvailability(available=True, reason=None)


        :return: Whether the provider can be used, with the reason if it cannot.
        """
        ...

    @classmethod
    @abc.abstractmethod
    def validate_declaration(cls: type[Self]) -> None:
        """
        Check the attributes this class declares for the shared record.

        Capability base classes override this, call ``super()`` first, and
        then check their own attributes. A provider offering several
        capabilities is therefore checked for every one of them.

        Example:
            >>> from LiuXin_alpha_plugins.formats.base import ProviderBase
            >>> class Demo(ProviderBase):
            ...     provider_id = "Demo Provider"
            ...     version = "1"
            ...     licence = "GPL-3.0-only"
            >>> try:
            ...     Demo.validate_declaration()
            ... except ProviderDefinitionError as error:
            ...     print(error)
            Demo.provider_id must be a lower-case dotted name, got 'Demo Provider'


        :return: ``None`` when the shared record is well formed.
        :raises ProviderDefinitionError: If an attribute is missing or malformed.
        """
        ...


# Todo: Typing is a bit general here - we can guess what will probably be fed into this function
def _is_format_name(value: object) -> bool:
    """
    Say whether a value is a format name in its normal form.

    The normal form is the one :func:`_normalize_format_name` produces: lower
    case with no leading dot. Declarations must already be in that form, so a
    record reads the same everywhere it is shown.

    Example:
        >>> _is_format_name("epub"), _is_format_name(".EPUB"), _is_format_name("")
        (True, False, False)


    :param value: The candidate, of any type.
    :return: ``True`` for a non-empty string that normalising leaves unchanged.
    """
    return (
        isinstance(value, str)
        and bool(value)
        and _normalize_format_name(value) == value
    )
