# Changelog
Toutes les modifications notables de ce projet seront documentées dans ce fichier.

Le format est basé sur [Keep a Changelog](https://keepachangelog.com/fr/1.0.0/),
et ce projet adhère au principe de versionnage sémantique (SemVer).

---

## [0.1.0] - 2026-06-18
### Ajouté
- Première version publique de l’intégration **IDF Mobilité Assistant**.
- Support complet des capteurs d’horaires (lignes) basés sur l’API PRIM / Navitia.
- Support complet des capteurs de messages (perturbations) par ligne.
- Interface de configuration 100% UI (aucun YAML requis).
- Recherche d’arrêt et de ligne directement dans le flux de configuration.
- Gestion propre des entités : création, suppression définitive, regroupement par type.
- Icônes dynamiques selon le mode de transport (Bus, Métro, Tram, RER, Transilien…).
- Icône dédiée pour les capteurs de messages.
- Compatibilité totale avec la Lovelace Card :
  **Ile de France Mobilité Card** (https://github.com/yyrkoon94/lovelace-idf-mobilite)
- Ajout du fichier `hacs.json` pour compatibilité HACS.
- Ajout des métadonnées nécessaires dans `manifest.json` (version, documentation, issue tracker).
- Première release GitHub.

---

## [Unreleased]
### Ajouté
- Nouvelle option **« Polling en arrière-plan »**, réglable dès la configuration initiale et à tout moment via le menu principal (`Polling en arrière-plan`). Activée par défaut (comportement historique inchangé) : si l'utilisateur la désactive, les capteurs de cette entrée ne se rafraîchissent plus que sur demande, via le nouveau service `idf_mobilite_assistant.refresh`.
- Nouveau service `idf_mobilite_assistant.refresh`, destiné à être appelé (~toutes les 60s) par la carte Lovelace **Ile de France Mobilité Card** tant qu'elle est affichée. Les signaux reçus moins d'une minute après le précédent sont ignorés, avec une tolérance de 5% (un signal reçu à 58s n'est donc pas ignoré). Voir `services.yaml` / `refresh.py`.

### Corrigé
- **Double polling** : les capteurs PRIM ne définissaient pas `should_poll = False`, ce qui faisait que Home Assistant les rafraîchissait automatiquement (polling implicite par défaut, ~toutes les 30s) *en plus* de l'intervalle explicite de 60s déjà mis en place. Ce doublon d'appels à l'API PRIM est supprimé.
- Le rafraîchissement périodique des capteurs n'écrivait pas systématiquement l'état à jour dans Home Assistant (`entity.async_update()` seul, sans `async_write_ha_state()`). Remplacé par `async_update_ha_state(force_refresh=True)`.
