"""Use case that chooses the creature of the loading screen."""

import logging

from yunque.application.creature_catalog import (
    CatalogEntry,
    CatalogUnavailableError,
    CreatureCatalogSource,
)
from yunque.application.shared.random_source import RandomSource
from yunque_core.shared.random_choice import choose

_logger = logging.getLogger(__name__)


class ChooseLoadingCreature:
    """Choose the creature shown on the loading screen."""

    def __init__(
        self,
        source: CreatureCatalogSource,
        random_source: RandomSource,
        fallback: CatalogEntry,
    ) -> None:
        """Keep the catalog source, the random source and the fallback entry."""
        self._source = source
        self._random_source = random_source
        self._fallback = fallback

    def execute(self) -> CatalogEntry:
        """Return a random catalog entry, or the fallback if the catalog is unavailable."""
        entry = self._choose_entry()
        _logger.info("Loading screen creature: %s", entry.creature.creature_id)
        return entry

    def _choose_entry(self) -> CatalogEntry:
        try:
            entries = self._source.load()
        except CatalogUnavailableError:
            # The adapter already logged why the catalog was discarded.
            return self._fallback
        return choose(entries, self._random_source.randrange)
