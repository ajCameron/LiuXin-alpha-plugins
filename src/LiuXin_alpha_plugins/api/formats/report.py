"""
Record what a conversion lost, dropped or warned about.

A :class:`ConversionReport` travels with one conversion. Code that cannot carry
something across adds a :class:`ConversionLossEvent`, so the loss can be shown or stored
instead of disappearing into a log.
"""

from __future__ import annotations

__stability__ = "stable"

import typing as _typing
from dataclasses import dataclass, field
from typing import Any, Iterable, Mapping


@dataclass(frozen=True, slots=True)
class ConversionLossSample:
    """
    Show one piece of text affected by a loss, with its Unicode code points.

    The code points identify characters that a terminal, log or target encoding may not
    be able to display.

    Example:
        >>> ConversionLossSample.from_text("é").codepoints
        ('U+00E9',)


    :ivar text: The affected text.
    :ivar codepoints: Each character of ``text`` in ``U+XXXX`` form.
    """

    text: str
    codepoints: tuple[str, ...]

    @classmethod
    def from_text(cls: type[_typing.Self], text: str) -> "ConversionLossSample":
        """
        Make a sample from text, working out its code points.


        :param text: The affected text. It is kept whole, so pass an excerpt.
        :return: A sample with one code point per character.
        """
        return cls(
            text=text,
            codepoints=tuple("U+%04X" % ord(char) for char in text),
        )

    def to_mapping(self: _typing.Self) -> dict[str, object]:
        """
        Return the sample as a dictionary of JSON-compatible values.


        :return: A dictionary with ``text`` and ``codepoints``.
        """
        return {
            "text": self.text,
            "codepoints": list(self.codepoints),
        }


@dataclass(frozen=True, slots=True)
class ConversionLossEvent:
    """
    Describe one kind of content loss found during a conversion.

    Repeated losses of the same kind are one event with a ``count``, not many events.


    :ivar phase: Stage of the conversion that noticed the loss.
    :ivar code: Short stable identifier for the kind of loss, for programs to match on.
    :ivar message: Explanation for people.
    :ivar count: How many times the loss occurred.
    :ivar recoverable: Whether the converter carried on with usable output.
    :ivar source_format: Format converted from, when known.
    :ivar target_format: Format converted to, when known.
    :ivar edge_name: Name of the conversion edge in use, when known.
    :ivar samples: Examples of the affected text; not necessarily every occurrence.
    :ivar details: Extra structured facts about the loss.
    """

    phase: str
    code: str
    message: str
    count: int = 1
    recoverable: bool = True
    source_format: str | None = None
    target_format: str | None = None
    edge_name: str | None = None
    samples: tuple[ConversionLossSample, ...] = ()
    details: Mapping[str, Any] = field(default_factory=dict)

    def to_mapping(self: _typing.Self) -> dict[str, object]:
        """
        Return the event as a dictionary, including its samples.

        ``details`` is copied as it stands, so the result is JSON-compatible only if the
        details are.


        :return: A new dictionary keyed by attribute name.
        """
        return {
            "phase": self.phase,
            "code": self.code,
            "message": self.message,
            "count": self.count,
            "recoverable": self.recoverable,
            "source_format": self.source_format,
            "target_format": self.target_format,
            "edge_name": self.edge_name,
            "samples": [sample.to_mapping() for sample in self.samples],
            "details": dict(self.details),
        }


@dataclass(slots=True)
class ConversionReport:
    """
    Collect the warnings and losses from one conversion.

    Example:
        >>> report = ConversionReport(source_format="epub", target_format="txt")
        >>> event = report.add_loss_event(
        ...     phase="output", code="images-dropped", message="No images in TXT", count=3
        ... )
        >>> event.target_format, report.to_mapping()["loss_event_count"]
        ('txt', 1)


    :ivar source_format: Format converted from, when known.
    :ivar target_format: Format converted to, when known.
    :ivar edge_name: Name of the conversion edge in use, when known.
    :ivar loss_events: Losses in the order they were reported.
    :ivar warnings: Plain-text warnings in the order they were reported.
    """

    source_format: str | None = None
    target_format: str | None = None
    edge_name: str | None = None
    loss_events: list[ConversionLossEvent] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def apply_context_defaults(
        self: _typing.Self,
        *,
        source_format: str | None = None,
        target_format: str | None = None,
        edge_name: str | None = None,
    ) -> None:
        """
        Fill in the formats and edge name where the report has none.

        Values already set are kept. Events recorded earlier are not updated.


        :param source_format: Source format to use if none is set.
        :param target_format: Target format to use if none is set.
        :param edge_name: Edge name to use if none is set.
        :return: None.
        """
        if self.source_format is None:
            self.source_format = source_format
        if self.target_format is None:
            self.target_format = target_format
        if self.edge_name is None:
            self.edge_name = edge_name

    def add_warning(self: _typing.Self, message: str) -> None:
        """
        Add a warning that is not about lost content.


        :param message: Text to show to people.
        :return: None.
        """
        self.warnings.append(message)

    def add_loss_event(
        self: _typing.Self,
        *,
        phase: str,
        code: str,
        message: str,
        count: int = 1,
        recoverable: bool = True,
        source_format: str | None = None,
        target_format: str | None = None,
        edge_name: str | None = None,
        samples: Iterable[ConversionLossSample] = (),
        details: Mapping[str, Any] | None = None,
    ) -> ConversionLossEvent:
        """
        Record a loss, taking missing context from the report.


        :param phase: Stage of the conversion that noticed the loss.
        :param code: Short stable identifier for the kind of loss.
        :param message: Explanation for people.
        :param count: How many times the loss occurred.
        :param recoverable: Whether the converter carried on with usable output.
        :param source_format: Source format; None uses the report's.
        :param target_format: Target format; None uses the report's.
        :param edge_name: Conversion edge; None uses the report's.
        :param samples: Examples of the affected text.
        :param details: Extra structured facts, copied into the event.
        :return: The event that was added.
        """
        event = ConversionLossEvent(
            phase=phase,
            code=code,
            message=message,
            count=count,
            recoverable=recoverable,
            source_format=source_format
            if source_format is not None
            else self.source_format,
            target_format=target_format
            if target_format is not None
            else self.target_format,
            edge_name=edge_name if edge_name is not None else self.edge_name,
            samples=tuple(samples),
            details=dict(details or {}),
        )
        self.loss_events.append(event)
        return event

    def to_mapping(self: _typing.Self) -> dict[str, object]:
        """
        Return the report as a dictionary, with totals for the loss events.

        ``loss_event_count`` and ``recoverable_loss_event_count`` count events, not the
        occurrences in each event's ``count``.


        :return: A new dictionary with the context, warnings, totals and events.
        """
        return {
            "source_format": self.source_format,
            "target_format": self.target_format,
            "edge_name": self.edge_name,
            "warnings": list(self.warnings),
            "loss_event_count": len(self.loss_events),
            "recoverable_loss_event_count": sum(
                1 for event in self.loss_events if event.recoverable
            ),
            "loss_events": [event.to_mapping() for event in self.loss_events],
        }
