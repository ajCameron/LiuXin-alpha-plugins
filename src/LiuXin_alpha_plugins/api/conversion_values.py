"""
Hold the mutable option classes used by calibre-style conversion plugins.

A conversion plugin declares its settings as :class:`OptionRecommendation` objects: an
option plus the value the plugin suggests for it. These are not the passive option
descriptions in ``LiuXin_alpha_plugins.api.conversion``, which are separate types.
"""

from __future__ import annotations

__stability__ = "experimental"
import re
import typing as _typing

six_unicode = unicode = str


class LegacyConversionOption:
    """
    Describe one conversion setting: its name, help text and allowed values.

    Options are identified by name alone. Two options with the same name are equal and
    hash alike, whatever their help or choices, so a set or dictionary keeps only one of
    them.

    Example:
        >>> option = LegacyConversionOption("base_font_size", "Base font size in pts.")
        >>> option.long_switch
        'base-font-size'
    """

    def __init__(
        self: _typing.Self,
        name: str | None = None,
        option_help: str | None = None,
        long_switch: _typing.Any = None,
        short_switch: _typing.Any = None,
        choices: _typing.Any = None,
    ) -> None:
        """
        Create an option and check it.


        :param name: Name of the setting, written as a Python identifier. Although the
            signature allows None, a name is required.
        :param option_help: Help text shown to users. This is also required.
        :param long_switch: Command-line switch without dashes; defaults to ``name``
            with underscores turned into hyphens.
        :param short_switch: One-letter command-line switch, or None.
        :param choices: Allowed values, or None when any value is accepted.
        :return: None.
        :raises ValueError: If the name does not begin like an identifier or the help
            text is empty.
        :raises AttributeError: If both ``name`` and ``long_switch`` are None.
        """
        self.name = _typing.cast(str, name)
        self.option_help = option_help
        self.long_switch = long_switch
        self.short_switch = short_switch
        self.choices = choices
        if self.long_switch is None:
            self.long_switch = self.name.replace("_", "-")
        self.validate_parameters()

    def validate_parameters(self: _typing.Self) -> None:
        """
        Check that the option has a usable name and some help text.

        Only the start of the name is checked, so ``"font-size"`` is accepted.


        :return: None.
        :raises ValueError: If the name does not begin like an identifier or the help
            text is empty.
        """
        if re.match("[a-zA-Z_]([a-zA-Z0-9_])*", self.name) is None:
            raise ValueError(self.name + " is not a valid Python identifier")
        if not self.option_help:
            raise ValueError("You must set the help text")

    def __hash__(self: _typing.Self) -> _typing.Any:
        """
        Hash the option by its name.


        :return: Hash of ``name``.
        """
        return hash(self.name)

    def __eq__(self: _typing.Self, other: _typing.Any) -> bool:
        """
        Compare by hash, which means by name.

        Because only hashes are compared, an option also equals the plain string of its
        own name.


        :param other: Option, or any other hashable value.
        :return: True when both hashes are the same.
        :raises TypeError: If ``other`` is not hashable.
        """
        return hash(self) == hash(other)

    def clone(self: _typing.Self) -> _typing.Any:
        """
        Copy the option.


        :return: A new option with the same values. The ``choices`` object itself is
            shared.
        """
        return LegacyConversionOption(
            name=self.name,
            option_help=self.option_help,
            long_switch=self.long_switch,
            short_switch=self.short_switch,
            choices=self.choices,
        )


class OptionRecommendation:
    """
    Pair a conversion option with a suggested value and how strongly it is suggested.

    Input plugins, output plugins and users can all suggest a value for the same
    setting. The conversion host uses ``level`` (``LOW``, ``MED`` or ``HIGH``) to decide
    which suggestion wins.

    Example:
        >>> recommendation = OptionRecommendation(
        ...     name="margin", option_help="Page margin in pts.", recommended_value=5.0
        ... )
        >>> recommendation.option.name, recommendation.level == OptionRecommendation.LOW
        ('margin', True)
    """

    LOW = 1
    MED = 2
    HIGH = 3

    def __init__(
        self: _typing.Self,
        recommended_value: _typing.Any = None,
        level: _typing.Any = LOW,
        **kwargs: _typing.Any,
    ) -> None:
        """
        Create a recommendation for an existing option or a new one.


        :param recommended_value: Suggested value: a string, a number or None.
        :param level: Strength of the suggestion: ``LOW``, ``MED`` or ``HIGH``.
        :param kwargs: Either ``option``, an existing :class:`LegacyConversionOption`,
            or the arguments to build one. When ``option`` is given, any others are
            ignored.
        :return: None.
        :raises ValueError: If the value has another type or is not among the option's
            choices, or if a new option is invalid.
        """
        self.level = level
        self.recommended_value = recommended_value
        self.option = kwargs.pop("option", None)
        if self.option is None:
            self.option = LegacyConversionOption(**kwargs)
        self.validate_parameters()

    @property
    def option_help(self: _typing.Self) -> _typing.Any:
        """
        Return the help text of the option being recommended.


        :return: The option's help text.
        """
        return self.option.option_help

    def clone(self: _typing.Self) -> _typing.Any:
        """
        Copy the recommendation together with its option.


        :return: A new recommendation whose option can be changed separately.
        """
        return OptionRecommendation(
            recommended_value=self.recommended_value,
            level=self.level,
            option=self.option.clone(),
        )

    def validate_parameters(self: _typing.Self) -> None:
        """
        Check that the recommended value is one the option can take.


        :return: None.
        :raises ValueError: If the option has choices and the value is not one of them,
            or if the value is not a string, a number or None.
        """
        if self.option.choices and self.recommended_value not in self.option.choices:
            raise ValueError(
                f"OpRec: {self.option.name}: Recommended value not in choices"
            )
        if not (
            isinstance(self.recommended_value, (int, float, str, unicode))
            or self.recommended_value is None
        ):
            raise ValueError(
                f"OpRec: {self.option.name}:{self.recommended_value!r} is not a string or a number"
            )
