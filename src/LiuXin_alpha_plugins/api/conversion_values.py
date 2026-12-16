"""Mutable inherited conversion options, distinct from passive option descriptions."""

from __future__ import annotations

__stability__ = "experimental"
import re
import typing as _typing

six_unicode = unicode = str


class LegacyConversionOption:
    """
    Class representing a conversion option.

    Example:
        Exercise ConversionOption through a consuming regression::

            python -m pytest -q tests/plugins/test_plugin_base.py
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
        Set parameters for the conversion option.

        Example:
            Exercise ConversionOption.  init   through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param name: Field, file, function or resource name addressed by the operation.
        :param option_help: Value supplied for option help under the utility contract.
        :param long_switch: Value supplied for long switch under the utility contract.
        :param short_switch: Value supplied for short switch under the utility contract.
        :param choices: Value supplied for choices under the utility contract.
        :return: None; validated state is stored on the receiving object.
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
        Validate the parameters passed to :meth:`__init__`.

        Example:
            Exercise ConversionOption.validate parameters through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        if re.match("[a-zA-Z_]([a-zA-Z0-9_])*", self.name) is None:
            raise ValueError(self.name + " is not a valid Python identifier")
        if not self.option_help:
            raise ValueError("You must set the help text")

    def __hash__(self: _typing.Self) -> _typing.Any:
        """
        hash of the name of the conversion option.

        Example:
            Exercise ConversionOption.  hash   through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        return hash(self.name)

    def __eq__(self: _typing.Self, other: _typing.Any) -> bool:
        """
        Hash check that the other option is the same as this one.

        Example:
            Exercise ConversionOption.  eq   through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param other: Value supplied for other under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        return hash(self) == hash(other)

    def clone(self: _typing.Self) -> _typing.Any:
        """
        Returns a clone of this option.

        Example:
            Exercise ConversionOption.clone through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :return: The normalized value, metadata record, path, stream result or collection
            described above.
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
    Provide a recommended value for an option.

    Example:
        Exercise OptionRecommendation through a consuming regression::

            python -m pytest -q tests/plugins/test_plugin_base.py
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
        Includes the recommended value of the options and the strength of the recommendation (low, medium, high).

        Example:
            Exercise OptionRecommendation.  init   through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param recommended_value: Value supplied for recommended value under the utility
            contract.
        :param level: Value supplied for level under the utility contract.
        :param kwargs: Keyword values forwarded to the compatibility implementation.
        :return: None; validated state is stored on the receiving object.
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
        Returns help for the option this is a recommendation for.

        Example:
            Exercise OptionRecommendation.option help through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        return self.option.option_help

    def clone(self: _typing.Self) -> _typing.Any:
        """
        Returns a duplicate of this recommendation.

        Example:
            Exercise OptionRecommendation.clone through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        return OptionRecommendation(
            recommended_value=self.recommended_value,
            level=self.level,
            option=self.option.clone(),
        )

    def validate_parameters(self: _typing.Self) -> None:
        """
        Check the parameters provided to this class are semantically correct.

        Example:
            Exercise OptionRecommendation.validate parameters through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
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
