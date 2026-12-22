"""Configuration de l'application, lue à un seul endroit.

Tout vient de variables d'environnement préfixées ``BUDGET_`` ; aucune valeur n'est codée en dur
dans le reste du code. Les valeurs par défaut suivent les conventions Linux (XDG) et placent les
données **hors du dépôt**.

L'application n'écoute que sur l'adresse locale : l'hôte n'est volontairement pas configurable.
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

NOM_APPLICATION = "budget-travaux"
HOTE = "127.0.0.1"
PORT_DEFAUT = 8501
NOMBRE_SAUVEGARDES_DEFAUT = 30


class ErreurConfiguration(ValueError):
    """Une variable d'environnement a une valeur inutilisable."""


def _entier(env: Mapping[str, str], nom: str, defaut: int, minimum: int, maximum: int) -> int:
    brut = env.get(nom)
    if brut is None or brut.strip() == "":
        return defaut
    try:
        valeur = int(brut)
    except ValueError as erreur:
        raise ErreurConfiguration(f"{nom} doit être un entier, reçu {brut!r}") from erreur
    if not minimum <= valeur <= maximum:
        raise ErreurConfiguration(
            f"{nom} doit être compris entre {minimum} et {maximum}, reçu {valeur}"
        )
    return valeur


def _dossier(env: Mapping[str, str], nom: str, defaut: Path) -> Path:
    brut = env.get(nom)
    if brut is None or brut.strip() == "":
        return defaut
    return Path(brut).expanduser()


@dataclass(frozen=True)
class Configuration:
    dossier_donnees: Path
    dossier_etat: Path
    dossier_sauvegardes: Path
    url_base: str
    port: int
    nombre_sauvegardes: int
    hote: str = HOTE

    @classmethod
    def depuis_environnement(
        cls, env: Mapping[str, str] | None = None, accueil: Path | None = None
    ) -> Configuration:
        env = os.environ if env is None else env
        accueil = Path.home() if accueil is None else accueil

        base_donnees = _dossier(env, "XDG_DATA_HOME", accueil / ".local" / "share")
        base_etat = _dossier(env, "XDG_STATE_HOME", accueil / ".local" / "state")

        dossier_donnees = _dossier(env, "BUDGET_DOSSIER_DONNEES", base_donnees / NOM_APPLICATION)
        dossier_etat = _dossier(env, "BUDGET_DOSSIER_ETAT", base_etat / NOM_APPLICATION)
        dossier_sauvegardes = _dossier(
            env, "BUDGET_DOSSIER_SAUVEGARDES", dossier_donnees / "sauvegardes"
        )

        url_base = env.get("BUDGET_URL_BASE", "").strip()
        if not url_base:
            url_base = f"sqlite:///{dossier_donnees / 'budget.db'}"

        return cls(
            dossier_donnees=dossier_donnees,
            dossier_etat=dossier_etat,
            dossier_sauvegardes=dossier_sauvegardes,
            url_base=url_base,
            port=_entier(env, "BUDGET_PORT", PORT_DEFAUT, 1, 65535),
            nombre_sauvegardes=_entier(
                env, "BUDGET_NOMBRE_SAUVEGARDES", NOMBRE_SAUVEGARDES_DEFAUT, 1, 10_000
            ),
        )
