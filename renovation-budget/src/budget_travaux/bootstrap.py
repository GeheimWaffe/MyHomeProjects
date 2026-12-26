"""Assemblage unique : configuration, adaptateurs, services.

Seul endroit qui connaît à la fois les adaptateurs et les services.
"""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.orm import sessionmaker

from budget_travaux.adapters.persistence.sqlalchemy.migrations import appliquer_migrations
from budget_travaux.adapters.persistence.sqlalchemy.moteur import creer_moteur
from budget_travaux.adapters.persistence.sqlalchemy.transaction import SqlAlchemyUnitOfWork
from budget_travaux.adapters.systeme.horloge import HorlogeSysteme
from budget_travaux.adapters.systeme.identifiants import GenerateurUuid
from budget_travaux.config import Configuration
from budget_travaux.services.contexte import Contexte
from budget_travaux.services.projets import ServiceProjets
from budget_travaux.services.utilisateurs import ServiceUtilisateurs


@dataclass(frozen=True)
class Application:
    configuration: Configuration
    contexte: Contexte
    utilisateurs: ServiceUtilisateurs
    projets: ServiceProjets


def construire_application(configuration: Configuration | None = None) -> Application:
    """Prépare les dossiers, met le schéma à jour et assemble les services."""
    configuration = configuration or Configuration.depuis_environnement()
    configuration.dossier_donnees.mkdir(parents=True, exist_ok=True)
    configuration.dossier_etat.mkdir(parents=True, exist_ok=True)

    appliquer_migrations(configuration.url_base)
    moteur = creer_moteur(configuration.url_base)
    fabrique_session = sessionmaker(moteur, expire_on_commit=False)

    def fabrique_uow() -> SqlAlchemyUnitOfWork:
        return SqlAlchemyUnitOfWork(fabrique_session)

    horloge = HorlogeSysteme()
    identifiants = GenerateurUuid()
    utilisateurs = ServiceUtilisateurs(fabrique_uow, identifiants)
    projets = ServiceProjets(fabrique_uow, horloge, identifiants)
    return Application(
        configuration=configuration,
        contexte=utilisateurs.assurer_utilisateur_local(),
        utilisateurs=utilisateurs,
        projets=projets,
    )
