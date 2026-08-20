"""Étape de bascule du polling en arrière-plan dans le flux de configuration.

Cette étape permet à l’utilisateur d’activer ou de désactiver le polling
périodique en arrière-plan (comportement historique, actif par défaut).
Lorsqu’il est désactivé, les entités de cette entrée ne se rafraîchissent
plus que via le service `idf_mobilite_assistant.refresh`, destiné à être
appelé par la carte Lovelace tant qu’elle est affichée.
"""

import voluptuous as vol

from ..const import CONF_BACKGROUND_POLLING  # noqa: TID252


class StepUpdatePolling:
    """Étape du flux permettant d’activer/désactiver le polling en arrière-plan."""

    async def async_step_update_polling(self, user_input=None):
        """Afficher le formulaire de bascule et traiter la mise à jour.

        - Si `user_input` est fourni : mise à jour de la config_entry, puis
          rechargement de l’intégration, puis retour au menu principal.
        - Sinon : affichage du formulaire avec la valeur actuelle.
        """
        current = self.entry.data.get(CONF_BACKGROUND_POLLING, True)

        if user_input is not None:
            new_data = {
                **self.entry.data,
                CONF_BACKGROUND_POLLING: user_input[CONF_BACKGROUND_POLLING],
            }

            self.hass.config_entries.async_update_entry(self.entry, data=new_data)
            await self.hass.config_entries.async_reload(self.entry.entry_id)

            return await self.async_step_main_menu()

        schema = vol.Schema({vol.Required(CONF_BACKGROUND_POLLING, default=current): bool})

        return self.async_show_form(
            step_id="update_polling",
            data_schema=schema,
            errors={},
            description_placeholders={},
        )
