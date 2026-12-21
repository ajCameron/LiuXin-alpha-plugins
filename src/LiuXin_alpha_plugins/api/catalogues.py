"""Experimental catalogue entry point; the host's exporter implementations are absent."""

__stability__ = "experimental"
from collections.abc import Iterable
from pathlib import Path
from typing import NamedTuple, Protocol


class ExportNotification(Protocol):
    """
    Describe a borrowed export progress callback with a fractional completion value.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough catalog-exporters``
        for a standalone demonstration; see docs/contracts/catalogues.md.
    """

    def __call__(self, fraction: float, message: str = "") -> None:
        """
        Report completion fraction and an optional message to the export host.

        Use fractions from 0.0 to 1.0. The host defines callback threading and failure
        policy; a progress notification is not a durable commit acknowledgment.


        :param fraction: Completion fraction between zero and one.
        :param message: Progress message; an empty string means no message is supplied.
        :return: ``None``.
        """
        ...


class CatalogueExporter[OptionsT, DatabaseT](Protocol):
    """
    Retained CatalogPlugin.run shape, not a working export service.

    IDs retain the historical Iterable[str] annotation. The future host must
    define selection IDs, output atomicity, cancellation and progress policy.
    The database is borrowed and must not be closed by the exporter.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough catalog-exporters``
        for a standalone demonstration; see docs/contracts/catalogues.md.
    """

    def run(
        self,
        path_to_output: str | Path,
        opts: OptionsT,
        db: DatabaseT,
        ids: Iterable[str],
        notification: ExportNotification | None = None,
    ) -> None:
        """
        Export selected string ids from borrowed db to path_to_output using opts.

        Call notification when supplied. Document encoding, selection ordering and
        partial-output behavior; never close the borrowed database. No exporter host
        or automatic installation is provided by this draft.


        :param path_to_output: Caller-owned output path; the host defines overwrite
            policy.
        :param opts: Borrowed host-specific export options.
        :param db: Borrowed database from which the selected records are read.
        :param ids: String record identifiers selected for export.
        :param notification: Borrowed progress callback; ``None`` disables
            notifications.
        :return: ``None``.
        """
        ...


class CatalogCLIOption(NamedTuple):
    """
    Describe one command-line option of a catalogue plugin.

    Calibre passes these values to ``optparse``.

    Example:
        >>> option = CatalogCLIOption("--fields", "all", "fields", "Fields to include.")
        >>> option.dest
        'fields'


    :ivar option: The option as typed, such as ``"--fields"``.
    :ivar default: Value used when the option is not given.
    :ivar dest: Attribute of the options object that receives the value.
    :ivar help: Help text.
    """

    option: str
    default: str
    dest: str
    help: str
