"""Service de rafraîchissement à la demande piloté par la carte Lovelace.

Ce module fournit :
- `RefreshDebouncer`, une classe pure (aucune dépendance Home Assistant)
  qui décide si un appel au service `refresh` doit réellement déclencher
  un rafraîchissement PRIM. Elle tolère 5% d'avance sur l'intervalle
  minimum de 60 secondes : un signal reçu 58 secondes après le précédent
  (>= 57s) n'est donc pas ignoré.
- `entities_pending_refresh`, une fonction pure qui filtre les entités à
  rafraîchir : seules celles des config entries ayant désactivé le
  polling en arrière-plan (`CONF_BACKGROUND_POLLING = False`) sont
  concernées — les autres sont déjà tenues à jour par leur propre
  intervalle (voir `sensor.py`).
- `async_register_refresh_service`, l'enregistrement (idempotent) du
  service Home Assistant `idf_mobilite_assistant.refresh` qui relie les
  deux éléments ci-dessus.

Le polling classique reste géré par `sensor.py` pour les entries qui n'ont
pas désactivé le polling en arrière-plan (comportement historique, activé
par défaut pour rester rétrocompatible avec les installations existantes).
"""

from __future__ import annotations

import asyncio
import logging
import time
from typing import TYPE_CHECKING

from .const import (
    CONF_BACKGROUND_POLLING,
    DOMAIN,
    REFRESH_INTERVAL_TOLERANCE,
    REFRESH_MIN_INTERVAL_SECONDS,
    SERVICE_REFRESH,
)

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant, ServiceCall

_LOGGER = logging.getLogger(__name__)


class RefreshDebouncer:
    """Décide si un signal de rafraîchissement doit être traité ou ignoré.

    Un signal est ignoré uniquement s'il arrive avant la fin de la fenêtre
    de tolérance ; un signal ignoré ne repousse pas cette fenêtre.
    """

    def __init__(
        self,
        min_interval_seconds: float = REFRESH_MIN_INTERVAL_SECONDS,
        tolerance: float = REFRESH_INTERVAL_TOLERANCE,
    ) -> None:
        """Initialiser le debounce avec l'intervalle minimum et sa tolérance."""
        self._effective_interval = min_interval_seconds * (1 - tolerance)
        self._last_refresh: float | None = None

    def should_refresh(self, now: float) -> bool:
        """Retourner True si un rafraîchissement doit être déclenché à l'instant `now`."""
        if self._last_refresh is None or (now - self._last_refresh) >= self._effective_interval:
            self._last_refresh = now
            return True
        return False


def entities_pending_refresh(entities_by_entry: dict, background_polling_by_entry: dict) -> list:
    """Retourner les entités des config entries ayant désactivé le polling en arrière-plan.

    `entities_by_entry` associe un `entry_id` à sa liste d'entités.
    `background_polling_by_entry` associe un `entry_id` à son état de
    `CONF_BACKGROUND_POLLING` (True = polling classique déjà actif pour
    cette entrée, donc exclue de ce rafraîchissement à la demande).
    """
    result = []
    for entry_id, entities in entities_by_entry.items():
        if background_polling_by_entry.get(entry_id, True):
            continue
        result.extend(entities)
    return result


# Instance partagée pour toute la durée de vie du process Home Assistant :
# la fenêtre de dédup doit survivre aux rechargements d'entrées.
_debouncer = RefreshDebouncer()


async def _async_handle_refresh(hass: HomeAssistant, call: ServiceCall) -> None:
    """Traiter un appel au service `refresh` (débounce puis rafraîchissement ciblé)."""
    if not _debouncer.should_refresh(time.monotonic()):
        _LOGGER.debug(
            "Refresh signal ignored (received less than ~%.0fs after the previous one)",
            REFRESH_MIN_INTERVAL_SECONDS,
        )
        return

    entities_by_entry = hass.data.get(DOMAIN, {}).get("entities_by_entry", {})
    background_polling_by_entry = {}
    for entry_id in entities_by_entry:
        config_entry = hass.config_entries.async_get_entry(entry_id)
        if config_entry is not None:
            background_polling_by_entry[entry_id] = config_entry.data.get(CONF_BACKGROUND_POLLING, True)

    entities = entities_pending_refresh(entities_by_entry, background_polling_by_entry)
    if not entities:
        return

    await asyncio.gather(
        *(entity.async_update_ha_state(force_refresh=True) for entity in entities),
        return_exceptions=True,
    )


def async_register_refresh_service(hass: HomeAssistant) -> None:
    """Enregistrer le service `idf_mobilite_assistant.refresh` (idempotent)."""
    if hass.services.has_service(DOMAIN, SERVICE_REFRESH):
        return

    async def _handler(call: ServiceCall) -> None:
        await _async_handle_refresh(hass, call)

    hass.services.async_register(DOMAIN, SERVICE_REFRESH, _handler)
