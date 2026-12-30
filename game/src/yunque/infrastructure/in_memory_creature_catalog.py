"""Creature catalog kept in memory."""

import logging
from collections.abc import Sequence

from yunque.application.creature_catalog import (
    CatalogEntry,
    CatalogUnavailableError,
    InvalidCatalogError,
)

_logger = logging.getLogger(__name__)


class InMemoryCreatureCatalog:
    """CreatureCatalogSource that serves the entries it is built with."""

    def __init__(self, entries: Sequence[CatalogEntry]) -> None:
        """Keep an immutable copy of ``entries``, in their order.

        Raises:
            InvalidCatalogError: If two entries have the same creature identifier.
                The message names the field of the repeated one, never its value.
        """
        _check_unique_identifiers(entries)
        self._entries = tuple(entries)

    def load(self) -> Sequence[CatalogEntry]:
        """Return the catalog entries in their order.

        Raises:
            CatalogUnavailableError: If there are no entries. A warning is logged.
        """
        if not self._entries:
            reason = "the creature catalog has no entries"
            _logger.warning("Creature catalog discarded: %s", reason)
            raise CatalogUnavailableError(reason)
        return self._entries


def _check_unique_identifiers(entries: Sequence[CatalogEntry]) -> None:
    seen: set[str] = set()
    for index, entry in enumerate(entries):
        identifier = entry.creature.creature_id
        if identifier in seen:
            raise InvalidCatalogError(f"entries[{index}].creature_id is repeated")
        seen.add(identifier)
