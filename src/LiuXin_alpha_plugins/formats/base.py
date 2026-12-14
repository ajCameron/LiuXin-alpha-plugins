"""
Default behaviour and helpers for format providers.

:class:`ProviderBase` implements ``Provider.validate_declaration`` and
``Provider.availability``; the functions here read and check provider declarations.
"""

from __future__ import annotations

__stability__ = "stable"

import inspect
import re
from typing import Self, cast

from LiuXin_alpha_plugins.api.formats.base import (
    PROVIDER_ID_PATTERN,
    Provider,
    ProviderAvailability,
    ProviderDefinitionError,
)
from LiuXin_alpha_plugins.api.formats.base import (
    _is_format_name as is_format_name,
)
from LiuXin_alpha_plugins.api.formats.base import (
    _normalize_format_name as normalize_format_name,
)

_UNSET = object()


# Todo: Shouuulldd there be some way of enforcing/checking this correspondance?
def provider_id_from_name(name: str, prefix: str) -> str:
    """
    Make a provider id from a human-readable name.

    Example:
        >>> provider_id_from_name("Read EPUB metadata", "calibre")
        'calibre.read-epub-metadata'


    :param name: The name, for example a plugin's.
    :param prefix: The first segment of the id.
    :return: ``prefix``, a dot, and the name in lower case with each run of
        other characters replaced by one hyphen.
    :raises ProviderDefinitionError: If the name has no letters or digits.
    """
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    if not slug:
        raise ProviderDefinitionError(
            f"{name!r} has no letters or digits to make a provider id from"
        )
    return f"{prefix}.{slug}"


def declared(provider: type[Provider], name: str) -> object:
    """
    Read a record attribute from a provider class, insisting that it is set.

    Example:
        >>> class Demo(ProviderBase):
        ...     version = "2"
        >>> declared(Demo, "version")
        '2'


    :param provider: The provider class being checked.
    :param name: The attribute to read.
    :return: The attribute's value, with no assumption about its type.
    :raises ProviderDefinitionError: If the class does not set the attribute.
    """
    value: object = getattr(provider, name, _UNSET)
    if value is _UNSET:
        raise ProviderDefinitionError(f"{provider.__name__}.{name} must be set")
    return value


def declared_text(provider: type[Provider], name: str) -> str:
    """
    Read a record attribute that must be a non-blank string.

    Example:
        >>> class Demo(ProviderBase):
        ...     licence = "GPL-3.0-only"
        >>> declared_text(Demo, "licence")
        'GPL-3.0-only'


    :param provider: The provider class being checked.
    :param name: The attribute to read.
    :return: The attribute's value.
    :raises ProviderDefinitionError: If it is unset, not a string, or blank.
    """
    value = declared(provider, name)
    if not isinstance(value, str) or not value.strip():
        raise ProviderDefinitionError(
            f"{provider.__name__}.{name} must be a non-empty string, got {value!r}"
        )
    return value


# Todo: Shouldn't this be a function of the Provider class?
def declared_formats(provider: type[Provider], name: str) -> frozenset[str]:
    """
    Read a record attribute that must be a non-empty frozen set of format names.

    Example:
        >>> class Demo(ProviderBase):
        ...     oeb_source_formats = frozenset({"epub", "kepub"})
        >>> sorted(declared_formats(Demo, "oeb_source_formats"))
        ['epub', 'kepub']


    :param provider: The provider class being checked.
    :param name: The attribute to read.
    :return: The declared format names.
    :raises ProviderDefinitionError: If it is unset, not a frozen set, empty,
        or holds a name that is not in normal form.
    """
    value = declared(provider, name)
    if not isinstance(value, frozenset) or not value:
        raise ProviderDefinitionError(
            f"{provider.__name__}.{name} must be a non-empty frozenset of "
            f"format names, got {value!r}"
        )
    formats: set[str] = set()
    for item in cast("frozenset[object]", value):
        if not isinstance(item, str) or not is_format_name(item):
            raise ProviderDefinitionError(
                f"{provider.__name__}.{name} must hold lower-case format names "
                f"with no leading dot, got {item!r}"
            )
        formats.add(item)
    return frozenset(formats)


# Todo: Again, this should be possible to type pretty narrowly (it should be a Provider or subclass thereof)
def validate_provider_class(provider: object) -> type[Provider]:
    """
    Check that an object is a complete, well-declared provider class.

    A complete provider implements every abstract method of the capabilities
    it subclasses, and its declared record passes
    :meth:`Provider.validate_declaration` for each of them. Nothing is created
    or registered. The argument may be anything, because this is the check
    made on what a plugin hands in.

    Example:
        >>> class Demo(ProviderBase):
        ...     provider_id = "demo.example"
        ...     version = "1"
        ...     licence = "GPL-3.0-only"
        >>> validate_provider_class(Demo) is Demo
        True
        >>> try:
        ...     validate_provider_class("demo.example")
        ... except ProviderDefinitionError as error:
        ...     print(error)
        'demo.example' is not a Provider subclass


    :param provider: The candidate.
    :return: The candidate, known to be a provider class.
    :raises ProviderDefinitionError: If it is not a provider class, still has
        abstract methods, or declares a malformed record.
    """
    if not isinstance(provider, type) or not issubclass(provider, Provider):
        raise ProviderDefinitionError(f"{provider!r} is not a Provider subclass")
    if inspect.isabstract(provider):
        missing = ", ".join(sorted(provider.__abstractmethods__))
        raise ProviderDefinitionError(
            f"{provider.__name__} does not implement: {missing}"
        )
    provider.validate_declaration()
    return provider


class ProviderBase(Provider):
    """
    Implement provider declaration checks and report the provider as ready.

    Subclass one of the family bases (``OEBImporterBase``, ``ConverterBase`` and so on)
    rather than this class directly.
    """

    @classmethod
    def availability(cls: type[Self]) -> ProviderAvailability:
        """
        Report whether this provider can run in the current environment.

        The default says it can. A provider that depends on something optional
        overrides this to look for it and to name what is missing. The check
        should be cheap and must not raise for an ordinary absence.

        Example:
            >>> class Demo(ProviderBase):
            ...     provider_id = "demo.example"
            ...     version = "1"
            ...     licence = "GPL-3.0-only"
            >>> Demo.availability()
            ProviderAvailability(available=True, reason=None)


        :return: Whether the provider is usable, with a reason when it is not.
        """
        return ProviderAvailability.ready()

    @classmethod
    def validate_declaration(cls: type[Self]) -> None:
        """
        Check the attributes this class declares for the shared record.

        Capability base classes override this, call ``super()`` first, and
        then check their own attributes. A provider offering several
        capabilities is therefore checked for every one of them.

        Example:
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
        provider_id = declared_text(cls, "provider_id")
        if PROVIDER_ID_PATTERN.fullmatch(provider_id) is None:
            raise ProviderDefinitionError(
                f"{cls.__name__}.provider_id must be a lower-case dotted name, "
                f"got {provider_id!r}"
            )
        declared_text(cls, "version")
        declared_text(cls, "licence")
        priority = declared(cls, "priority")
        if isinstance(priority, bool) or not isinstance(priority, int):
            raise ProviderDefinitionError(
                f"{cls.__name__}.priority must be an integer, got {priority!r}"
            )
        requires = declared(cls, "requires")
        if not isinstance(requires, tuple) or not all(
            isinstance(item, str) and item.strip()
            for item in cast("tuple[object, ...]", requires)
        ):
            raise ProviderDefinitionError(
                f"{cls.__name__}.requires must be a tuple of non-empty strings, "
                f"got {requires!r}"
            )


__all__ = [
    "ProviderBase",
    "declared",
    "declared_formats",
    "declared_text",
    "is_format_name",
    "normalize_format_name",
    "provider_id_from_name",
    "validate_provider_class",
]
