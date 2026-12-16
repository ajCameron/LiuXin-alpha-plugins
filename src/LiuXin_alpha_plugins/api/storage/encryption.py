"""Injected active and historical encryption-key resolution."""

from __future__ import annotations

__stability__ = "stable"
from typing import Protocol, runtime_checkable


@runtime_checkable
class EncryptionKeyProviderAPI(Protocol):
    """
    Resolve active and historical AES-256 key bytes without persisting them in Store configuration.

    Implementations supply a stable identifier with each active key and resolve identifiers read
    from object headers. Runtime protocol membership checks method presence; it does not validate
    the returned key material or retention policy.

    Example:
        >>> isinstance(provider, EncryptionKeyProviderAPI)  # doctest: +SKIP
        True
    """

    def active_key(self) -> tuple[str, bytes]:
        """
        Return the identifier and key selected for a new encrypted object.

        Known-size sessions resolve this at construction; unknown-size sessions resolve it when
        encrypting at commit. Store construction also checks the active key.

        Example:
            >>> key_id, key = provider.active_key()  # doctest: +SKIP


        :return: A header-compatible identifier and exactly 32 key bytes supplied at runtime.
        """
        ...

    def key_for_id(self, key_id: str) -> bytes:
        """
        Resolve the historical key required by an object header.

        Providers must retain keys needed by existing objects or report that resolution failed.
        Header parsing alone does not call this method; nonempty reads do.

        Example:
            >>> key = provider.key_for_id("archive-key-v1")  # doctest: +SKIP


        :param key_id: Identifier decoded from the encrypted object header.
        :return: The corresponding 32-byte key, or an implementation-specific resolution error.
        """
        ...
